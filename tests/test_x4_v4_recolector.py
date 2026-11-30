"""
Escenarios del simulador de X5 v4 (scripts/X4_v4_recolector.py), con A=3, B=1,5, pérdida máxima 200 y lote 0,01:
en precio, la OE se pone 300 sobre el soporte, el stop queda 150 bajo el máximo y la pérdida máxima son 20.000.

    conda run -n revenAI python -m pytest tests -q
"""

import random
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X4_v4_recolector as r  # noqa: E402

TS = pd.Timestamp('2025-01-01')


def simulador(soportes, tope=None, capital=3000.0, datos_m1=None, semilla=1):
    params = r.Params('BTCUSD', 3.0, 1.5, 200.0, tope, 0.01, 0.01, 1, 400, capital)
    return r.Simulador(soportes, params, datos_m1, semilla)


def hora(sim, n, apertura, maximo, minimo, cierre):
    sim.vela(TS + pd.Timedelta(hours=n), apertura, maximo, minimo, cierre, usar_minutos=False)


def minutos_al_azar(semilla=0, n=3000):
    rng, precio, filas = random.Random(semilla), 60000.0, []
    for _ in range(n):
        apertura, precio = precio, precio + rng.uniform(-60, 60)
        filas.append((apertura, max(apertura, precio) + rng.uniform(0, 30), min(apertura, precio) - rng.uniform(0, 30),
                      precio))
    return pd.DataFrame(filas, columns=['Open', 'High', 'Low', 'Close'])


def horas_al_azar(semilla, n=150):
    rng, precio, filas = random.Random(semilla), 60000.0, []
    for _ in range(n):
        apertura, precio = precio, precio + rng.uniform(-500, 500)
        filas.append((apertura, max(apertura, precio) + rng.uniform(0, 300), min(apertura, precio) - rng.uniform(0, 300),
                      precio))
    return pd.DataFrame(filas, columns=['Open', 'High', 'Low', 'Close'],
                        index=pd.date_range(TS, periods=n, freq='h'))


def test_la_oe_se_pone_con_el_maximo_no_con_el_cierre():
    sim = simulador([60000.0])
    hora(sim, 0, 60100, 60299, 60050, 60100)
    assert sim.oe == set()
    hora(sim, 1, 60100, 60300, 60050, 60100)
    assert sim.oe == {60000.0}


def test_con_la_oa_abierta_no_hay_oe_y_no_se_pierde_la_posicion():
    sim = simulador([10000.0])
    hora(sim, 0, 10300, 10320, 10290, 10300)   # O0 → OE
    hora(sim, 1, 10100, 10120, 9990, 10050)    # OE → OA
    hora(sim, 2, 10500, 10600, 10460, 10580)   # trailing stop en 10450
    assert sim.oa[10000.0].stop == 10450 and sim.oe == set()
    hora(sim, 3, 10580, 10590, 10400, 10420)   # OA → OC en el stop; el soporte vuelve a OE
    assert sim.balance == pytest.approx(3004.5)
    assert sim.oa == {} and sim.oe == {10000.0}
    assert sim.por_soporte[10000.0]['compras'] == 1


def test_un_salto_compra_todas_al_precio_mas_bajo_como_oa_separadas():
    sim = simulador([59800.0, 59900.0, 60000.0])
    hora(sim, 0, 60400, 60420, 60390, 60400)
    hora(sim, 1, 59750, 59760, 59740, 59750)
    assert {s: pos.precio for s, pos in sim.oa.items()} == {59800.0: 59800.0, 59900.0: 59800.0, 60000.0: 59800.0}
    assert sim.compras_en_salto_multiple == 3


def test_ninguna_oe_queda_sobre_el_precio():
    sim = simulador([60000.0])
    hora(sim, 0, 60100, 60400, 59900, 59950)   # sube 300 sobre el soporte y cierra bajo él
    assert sim.oe == set() and sim.oa[60000.0].precio == 60000.0


def test_la_cuenta_sigue_en_negativo_y_anota_cuando_se_quemo():
    sim = simulador([60000.0], capital=100.0)
    hora(sim, 0, 60400, 60420, 60390, 60400)
    hora(sim, 1, 60000, 60000, 45000, 45000)   # abierto -150 USD, sin llegar a la pérdida máxima
    assert sim.valor_cuenta(45000) == pytest.approx(-50)
    assert sim.ts_quemado == TS + pd.Timedelta(hours=1)
    hora(sim, 2, 45000, 61000, 45000, 61000)
    assert sim.valor_cuenta(61000) > 100


def test_perdida_maxima_cierra_en_el_minimo():
    sim = simulador([60000.0])
    hora(sim, 0, 60400, 60420, 60390, 60400)
    hora(sim, 1, 60000, 60000, 39000, 39000)
    assert sim.oa == {} and sim.balance == pytest.approx(3000 - 210)
    assert sim.por_soporte[60000.0]['peor_flotante_usd'] == pytest.approx(-210)


def test_cuando_hacen_falta_los_minutos():
    sim = simulador([60000.0])
    assert sim.necesita_minutos(60300, 60000, 60200)       # sin posición: puede comprarse en la misma hora
    assert not sim.necesita_minutos(60299, 60000, 60200)
    assert not sim.necesita_minutos(60500, 60001, 60200)
    hora(sim, 0, 60400, 60420, 60390, 60400)
    hora(sim, 1, 60100, 60120, 59990, 60050)               # OA sin stop
    assert sim.necesita_minutos(60300, 60150, 60200)       # el stop nuevo (60150) puede tocarse
    assert not sim.necesita_minutos(60300, 60151, 60200)
    hora(sim, 2, 60500, 60500, 60460, 60480)               # stop en 60350
    assert sim.necesita_minutos(60400, 60350, 60299)       # toca, sube 300 y cierra bajo soporte + 300
    assert not sim.necesita_minutos(60400, 60350, 60300)
    assert sim.necesita_minutos(60400, 59990, 60400)       # toca y baja hasta el soporte: puede volver a comprar


@pytest.mark.parametrize('tope', [None, 0.3])
def test_atajo_igual_a_minutos_siempre_y_semilla_repetible(tope):
    m1 = minutos_al_azar()
    soportes = [58000.0 + 170 * i for i in range(25)]
    for semilla in range(12):
        velas = horas_al_azar(semilla)
        atajo = simulador(soportes, tope, datos_m1=m1, semilla=semilla).correr(velas)
        siempre = simulador(soportes, tope, datos_m1=m1, semilla=semilla).correr(velas, usar_minutos=True)
        repetida = simulador(soportes, tope, datos_m1=m1, semilla=semilla).correr(velas)
        assert 0 < atajo['velas_con_minutos'] <= len(velas)
        assert atajo['resultado_usd'] == repetida['resultado_usd']
        pd.testing.assert_frame_equal(atajo['curva'], siempre['curva'])
