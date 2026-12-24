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


def simulador(soportes, tope=None, capital=3000.0, minutos=None):
    params = r.Params('BTCUSD', 3.0, 1.5, 200.0, tope, 0.01, 0.01, 1, 400, capital)
    return r.Simulador(soportes, params, minutos)


def hora(sim, n, apertura, maximo, minimo, cierre):
    sim.vela(TS + pd.Timedelta(hours=n), apertura, maximo, minimo, cierre, usar_minutos=False)


def minutos_al_azar(semilla=0, n=3000, desde='2020-01-01'):
    rng, precio, filas = random.Random(semilla), 60000.0, []
    for _ in range(n):
        apertura, precio = precio, precio + rng.uniform(-60, 60)
        filas.append((apertura, max(apertura, precio) + rng.uniform(0, 30), min(apertura, precio) - rng.uniform(0, 30),
                      precio))
    m1 = pd.DataFrame(filas, columns=['Open', 'High', 'Low', 'Close'])
    return m1.assign(DateTime=pd.date_range(desde, periods=n, freq='min'))


def hora_de(m1) -> dict:
    return {'Open': m1.Open.iloc[0], 'High': m1.High.max(), 'Low': m1.Low.min(), 'Close': m1.Close.iloc[-1]}


def horas_con_minutos(semilla, n=150):
    """(velas H1, minutos) del mismo recorrido."""
    m1 = minutos_al_azar(semilla, n * 60, desde=TS)
    velas = m1.resample('h', on='DateTime').agg({'Open': 'first', 'High': 'max', 'Low': 'min', 'Close': 'last'})
    return velas, r.Minutos(m1)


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
def test_atajo_igual_a_minutos_siempre(tope):
    soportes = [58000.0 + 170 * i for i in range(25)]
    for semilla in range(12):
        velas, m1 = horas_con_minutos(semilla)
        atajo = simulador(soportes, tope, minutos=m1).correr(velas)
        siempre = simulador(soportes, tope, minutos=m1).correr(velas, usar_minutos=True)
        assert 0 < atajo['velas_con_minutos'] <= len(velas)
        assert siempre['velas_con_minutos'] == len(velas) and siempre['velas_sin_m1'] == 0
        pd.testing.assert_frame_equal(atajo['curva'], siempre['curva'])


def test_se_usan_los_minutos_de_esa_hora_tambien_con_la_vela_multiplicada():
    m1 = minutos_al_azar(n=600)
    segunda = m1.iloc[60:120].reset_index(drop=True)
    minutos, ts = r.Minutos(m1), segunda.DateTime.iloc[0]
    for factor in (1.0, 1.3):
        vela = {k: v * factor for k, v in hora_de(segunda).items()}
        pd.testing.assert_frame_equal(minutos.bloque(vela, ts), segunda[['Open', 'High', 'Low', 'Close']] * factor)


def test_una_hora_incompleta_usa_sus_minutos():
    m1 = minutos_al_azar(n=180).drop(range(60, 110))   # la segunda hora queda con 10 minutos
    resto = m1[m1.DateTime.dt.floor('h') == pd.Timestamp('2020-01-01 01:00')].reset_index(drop=True)
    bloque = r.Minutos(m1).bloque(hora_de(resto), pd.Timestamp('2020-01-01 01:00'))
    pd.testing.assert_frame_equal(bloque, resto[['Open', 'High', 'Low', 'Close']])


def test_una_hora_sin_minutos_se_procesa_como_vela_h1():
    sim = simulador([60000.0], minutos=r.Minutos(minutos_al_azar(n=60)))   # solo hay minutos de 2020
    hora(sim, 0, 60400, 60420, 60390, 60400)   # O0 → OE
    sim.vela(TS + pd.Timedelta(hours=1), 60100, 60120, 59990, 60050, usar_minutos=True)
    assert sim.velas_sin_m1 == 1 and sim.velas_con_minutos == 0
    assert sim.oa[60000.0].precio == 60000.0


@pytest.mark.parametrize('vela, cerrado, stops', [
    ((10400, 10500, 9800, 9900), 0.0, [0.0]),        # baja: el máximo va primero y la compra queda sin stop
    ((10100, 10500, 9800, 10450), 0.0, [10350.0]),   # sube: compra abajo y el máximo deja el stop bajo el cierre
    ((10100, 10500, 9800, 10300), 3.5, []),          # sube y devuelve: de camino al cierre toca el stop
], ids=['baja', 'sube', 'sube_y_devuelve'])
def test_cada_vela_se_recorre_segun_su_direccion(vela, cerrado, stops):
    sim = simulador([10000.0])
    hora(sim, 0, 10400, 10420, 10390, 10400)   # O0 → OE
    hora(sim, 1, *vela)
    assert sim.balance - 3000 == pytest.approx(cerrado)
    assert [pos.stop for pos in sim.oa.values()] == pytest.approx(stops)


# ─── Velas fuera de la sesión regular (`[X5V5-F2]`) ──────────────────────────────────────────────

def fuera(sim, *horas):
    sim.fuera_de_sesion = frozenset(TS + pd.Timedelta(hours=h) for h in horas)
    return sim


def test_fuera_de_la_sesion_no_se_llena_una_oe_aunque_el_precio_la_cruce():
    """Hora 1 sin sesión: el precio baja a 59.900 y cruza la OE de 60.000. Con sesión la compraría ahí; sin ella la OE
    sigue esperando y se llena al abrir la sesión, en la hora 2, que parte bajo ella."""
    velas = [(60100, 60300, 60050, 60100), (60100, 60120, 59900, 59950), (59950, 60000, 59900, 59990)]
    con = simulador([60000.0])
    for n, v in enumerate(velas):
        hora(con, n, *v)
    assert con.operaciones == [] and set(con.oa) == {60000.0} and con.oa[60000.0].ts == TS + pd.Timedelta(hours=1)

    sin = fuera(simulador([60000.0]), 1)
    hora(sin, 0, *velas[0])
    hora(sin, 1, *velas[1])
    assert sin.oa == {} and sin.oe == {60000.0}
    hora(sin, 2, *velas[2])
    assert set(sin.oa) == {60000.0} and sin.oa[60000.0].ts == TS + pd.Timedelta(hours=2)


def test_fuera_de_la_sesion_una_oe_sobre_el_cierre_no_se_compra_hasta_abrir():
    sim = fuera(simulador([60000.0]), 1)
    hora(sim, 0, 60100, 60300, 60050, 60100)
    hora(sim, 1, 60100, 60120, 59900, 59950)   # cierra bajo la OE: con sesión se compraría al cierre
    assert sim.oa == {}


def test_fuera_de_la_sesion_el_stop_sigue_cerrando_la_posicion():
    sim = fuera(simulador([60000.0]), 3)
    hora(sim, 0, 60100, 60300, 60050, 60100)
    hora(sim, 1, 60100, 60120, 59990, 60100)    # compra en 60.000
    hora(sim, 2, 60100, 60500, 60100, 60450)    # el stop sube a 150 bajo el máximo: 60.350
    assert set(sim.oa) == {60000.0} and sim.oa[60000.0].stop == 60350.0
    hora(sim, 3, 60450, 60460, 60300, 60310)    # sin sesión: el precio toca el stop
    assert sim.oa == {} and sim.operaciones[-1][4:6] == (60350.0, 'trailing_stop')


def test_fuera_de_la_sesion_no_se_ponen_oe_y_al_abrir_se_ponen_todas():
    sim = fuera(simulador([60000.0]), 1)
    hora(sim, 0, 60000, 60100, 59900, 60000)
    hora(sim, 1, 60000, 60400, 60000, 60400)    # el precio ya permite la OE (60.300), pero no hay sesión
    assert sim.oe == set()
    hora(sim, 2, 60400, 60410, 60390, 60400)
    assert sim.oe == {60000.0}


def test_sin_velas_fuera_de_la_sesion_el_simulador_es_el_de_siempre():
    velas, minutos = horas_con_minutos(3)
    a = r.Simulador([60000.0, 60500.0, 61000.0], r.Params('BTCUSD', 3.0, 1.5, 200.0, None, 0.01, 0.01, 1, 400, 3000.0), minutos)
    b = r.Simulador([60000.0, 60500.0, 61000.0], r.Params('BTCUSD', 3.0, 1.5, 200.0, None, 0.01, 0.01, 1, 400, 3000.0), minutos)
    b.fuera_de_sesion = frozenset({pd.Timestamp('1999-01-01')})   # una vela que no existe
    ra, rb = a.correr(velas), b.correr(velas)
    pd.testing.assert_frame_equal(ra['operaciones'], rb['operaciones'])
    assert ra['resultado_usd'] == rb['resultado_usd']


def test_el_limite_de_oe_nunca_se_pasa_y_quedan_las_mas_cercanas():
    """`[X5V5-F20]`: con 300 niveles y límite 250, solo se ponen las 250 más cercanas al precio (las de soporte más alto)."""
    soportes = [float(s) for s in range(50000, 50300)]
    con = r.Simulador(soportes, r.Params('BTCUSD', 3.0, 1.5, 200.0, None, 0.01, 0.01, 1, 400, 3000.0, limite_oe=250), None)
    sin = simulador(soportes)
    for sim in (con, sin):
        hora(sim, 0, 60000, 60000, 60000, 60000)
    assert len(sin.oe) == 300                                   # sin límite se ponen todas, como en X5 v4
    assert len(con.oe) == 250 and con.oe == set(soportes[50:])
    hora(con, 1, 60000, 60000, 60000, 60000)
    assert con.oe == set(soportes[50:])                         # y no cambia al repetirse la decisión


def test_con_el_limite_una_oe_nueva_mas_cercana_saca_a_la_mas_lejana():
    soportes = [50000.0 + k for k in range(250)]
    sim = r.Simulador(soportes, r.Params('BTCUSD', 3.0, 1.5, 200.0, None, 0.01, 0.01, 1, 400, 3000.0, limite_oe=250), None)
    hora(sim, 0, 60000, 60000, 60000, 60000)
    assert sim.oe == set(soportes)
    sim.soportes = sorted(set(soportes[1:]) | {50500.0})        # se regenera: sale 50000 y entra 50500 (más cercano)
    for _ in range(3):
        sim._decidir(60000.0, 60000.0)
    assert len(sim.oe) == 250 and 50500.0 in sim.oe and 50000.0 not in sim.oe
