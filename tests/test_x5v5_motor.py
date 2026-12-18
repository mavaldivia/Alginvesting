"""
[X5V5-A2] El motor de X5 v5 (scripts/X5V5_motor.py): el simulador de X4 con la hipótesis como política.

Pruebas, en orden: una política que no cambia nada da lo mismo que `Simulador.correr`; la política ve solo datos hasta
la vela anterior; cada cambio (niveles, A, factor_B, pérdida máxima) rige desde la hora siguiente y también para las
OA ya abiertas; una cuenta quemada se cierra; y con niveles que cambian el motor envía y ejecuta lo mismo que el loop
real de X1 sobre un MetaTrader5 simulado.

    conda run -n revenAI python -m pytest tests -q
"""

import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import config as gc  # noqa: E402
import test_reglas_ordenes as t1  # noqa: E402
import X4_v4_recolector as r  # noqa: E402
import X5V5_motor as m  # noqa: E402
from test_x4_v4_contra_x1 import CAPITAL, BrokerDelSimulador, SimuladorConRegistro  # noqa: E402
from test_x4_v4_recolector import TS, horas_con_minutos  # noqa: E402

PARAMS = dict(a=3.0, b=1.5, perdida_max=200.0)  # en precio: OE 300 sobre el soporte, stop 150 bajo el máximo


def params(tope=None, capital=3000.0):
    return r.Params('BTCUSD', PARAMS['a'], PARAMS['b'], PARAMS['perdida_max'], tope, 0.01, 0.01, 1, 400, capital)


def motor(soportes, politica=None, tope=None, capital=3000.0, minutos=None, mercado=None):
    return m.Motor(soportes, params(tope, capital), minutos, politica, mercado)


def hora(sim, n, apertura, maximo, minimo, cierre):
    sim.vela(TS + pd.Timedelta(hours=n), apertura, maximo, minimo, cierre, usar_minutos=False)


def parecidos(a: dict, b: dict):
    for clave in ('resultado_usd', 'cerrado_usd', 'abierto_usd', 'max_oa', 'tope_activado', 'ts_quemado',
                  'compras_en_salto_multiple', 'velas_con_minutos', 'velas_sin_m1'):
        assert a[clave] == b[clave], clave
    for tabla in ('curva', 'soportes', 'operaciones'):
        pd.testing.assert_frame_equal(a[tabla], b[tabla])


# ─── Una política que no cambia nada ─────────────────────────────────────────────────────────────

SOPORTES = [58000.0 + 170 * i for i in range(25)]
IGUALES = {
    'none': lambda e: None,
    'mismos_valores': lambda e: m.Ajuste(niveles=SOPORTES, a=3.0, factor_b=0.5, perdida_max=200.0),
    'mismos_con_decimales_de_mas': lambda e: m.Ajuste(niveles=[s + 0.001 for s in SOPORTES], a=e.a, factor_b=e.factor_b,
                                                      perdida_max=e.perdida_max),
}


@pytest.mark.parametrize('tope', [None, 0.3])
@pytest.mark.parametrize('politica', IGUALES.values(), ids=IGUALES.keys())
def test_una_politica_que_no_cambia_nada_da_lo_mismo_que_el_simulador(politica, tope):
    for semilla in range(6):
        velas, m1 = horas_con_minutos(semilla)
        base = r.Simulador(SOPORTES, params(tope), m1).correr(velas)
        con_politica = motor(SOPORTES, politica, tope, minutos=m1).correr(velas)
        assert base['velas_con_minutos'] > 0 and not base['operaciones'].empty
        parecidos(base, con_politica)


def test_una_politica_con_factor_b_que_no_se_recupera_exacto_no_cuenta_como_cambio():
    # b / a no devuelve 0,1 exacto con A = 3,1: sin tolerancia sería un cambio y el motor decidiría de más.
    a, factor_b = 3.1, 0.1
    sim = m.Motor(SOPORTES, r.Params('BTCUSD', a, factor_b * a, 200.0, None, 0.01, 0.01, 1, 400),
                  None, lambda e: m.Ajuste(a=a, factor_b=factor_b))
    assert sim.factor_b != factor_b
    hora(sim, 0, 60000, 60100, 59900, 60000)
    assert sim.cambios == []


# ─── Lo que ve la política ───────────────────────────────────────────────────────────────────────

def test_el_estado_trae_la_cuenta_y_los_precios_de_la_vela_anterior():
    vistos = []
    sim = motor([10000.0], lambda e: vistos.append(e))
    hora(sim, 0, 10400, 10420, 10390, 10400)   # O0 → OE
    hora(sim, 1, 10100, 10120, 9990, 10050)    # OE → OA a 10000
    hora(sim, 2, 10050, 10060, 9000, 9000)     # abierto −10 USD
    hora(sim, 3, 9000, 9100, 8900, 9050)
    primero, _, _, cuarto = vistos
    assert (primero.precio, primero.minimo, primero.maximo, primero.valor, primero.drawdown) == (None,) * 3 + (3000.0, 0)
    assert (primero.n_oa, primero.n_oe, primero.niveles) == (0, 0, (10000.0,))
    assert (vistos[1].n_oe, vistos[1].precio) == (1, 10400)
    assert (vistos[2].n_oa, vistos[2].precio) == (1, 10050)
    assert cuarto.precio == 9000 and cuarto.minimo == 9000 and cuarto.maximo == 10420
    assert cuarto.valor == pytest.approx(2990) and cuarto.balance == 3000
    assert cuarto.valor_maximo == pytest.approx(3000.5)   # el máximo incluye el valor en el cierre de la hora 1
    assert cuarto.drawdown == pytest.approx(1 - 2990 / 3000.5)
    assert (cuarto.a, cuarto.factor_b, cuarto.perdida_max) == (3.0, 0.5, 200.0)


def test_la_politica_no_ve_precios_posteriores():
    velas, m1 = horas_con_minutos(0, n=120)
    otras = velas.copy()
    otras.iloc[60:] = otras.iloc[60:] * 1.2   # cambia solo lo que viene después de la hora 60
    vistos = {}

    def politica(nombre):
        return lambda e: vistos.setdefault(nombre, []).append(e)

    motor(SOPORTES, politica('a')).correr(velas)
    motor(SOPORTES, politica('b')).correr(otras)
    assert vistos['a'][:61] == vistos['b'][:61]
    assert vistos['a'][61] != vistos['b'][61]


def test_el_estado_trae_la_fila_de_mercado_de_la_vela_anterior():
    mercado = pd.DataFrame({'rsi': [30.0, 55.0]}, index=[TS, TS + pd.Timedelta(hours=1)])
    vistos = []
    sim = motor([10000.0], lambda e: vistos.append(e.mercado), mercado=mercado)
    hora(sim, 0, 10400, 10420, 10390, 10400)
    hora(sim, 1, 10400, 10420, 10390, 10400)
    hora(sim, 2, 10400, 10420, 10390, 10400)
    assert vistos == [None, {'rsi': 30.0}, {'rsi': 55.0}]


def test_sin_fila_en_la_hora_anterior_toma_la_ultima_que_haya():
    mercado = pd.DataFrame({'rsi': [30.0, 55.0]}, index=[TS, TS + pd.Timedelta(hours=3)])
    vistos = []
    sim = motor([10000.0], lambda e: vistos.append(e.mercado), mercado=mercado)
    for n in range(5):
        hora(sim, n, 10400, 10420, 10390, 10400)
    assert vistos == [None, {'rsi': 30.0}, {'rsi': 30.0}, {'rsi': 30.0}, {'rsi': 55.0}]


# ─── Lo que cambia ───────────────────────────────────────────────────────────────────────────────

def test_factor_b_nuevo_rige_para_la_oa_que_ya_existe():
    cambiar = lambda e: m.Ajuste(factor_b=1.0) if e.ts == TS + pd.Timedelta(hours=2) else None
    for politica, stop in ((None, 10450), (cambiar, 10300)):
        sim = motor([10000.0], politica)
        hora(sim, 0, 10300, 10320, 10290, 10300)   # O0 → OE
        hora(sim, 1, 10100, 10120, 9990, 10050)    # OE → OA
        hora(sim, 2, 10500, 10600, 10460, 10580)
        assert sim.oa[10000.0].stop == stop
    assert sim.cambios == [{'ts': TS + pd.Timedelta(hours=2), 'a': 3.0, 'factor_b': 1.0, 'perdida_max': 200.0}]


def test_a_nuevo_cambia_cuando_una_oe_nueva_pasa_a_oe():
    sim = motor([10000.0], lambda e: m.Ajuste(a=6.0) if e.ts == TS + pd.Timedelta(hours=1) else None)
    hora(sim, 0, 10100, 10250, 10100, 10250)   # con A = 3 el precio llegó a 10300 − 50: aún no hay OE
    assert sim.oe == set()
    hora(sim, 1, 10250, 10350, 10250, 10350)   # A = 6 pide 600 de distancia: 10350 no alcanza
    assert sim.oe == set() and sim.p.a == 6.0 and sim.p.b == 3.0
    hora(sim, 2, 10350, 10600, 10350, 10600)
    assert sim.oe == {10000.0}


def test_perdida_max_nueva_rige_para_la_oa_que_ya_existe():
    for perdida_max, abierta in ((200.0, True), (5.0, False)):
        sim = motor([10000.0], lambda e, pm=perdida_max: m.Ajuste(perdida_max=pm) if e.ts == TS + pd.Timedelta(hours=2)
                    else None)
        hora(sim, 0, 10300, 10320, 10290, 10300)
        hora(sim, 1, 10100, 10120, 9990, 10050)
        hora(sim, 2, 10050, 10060, 9400, 9400)   # −600 en precio = 6 USD: sobre una pérdida máxima de 5, bajo 200
        assert (10000.0 in sim.oa) == abierta


def test_niveles_nuevos_reemplazan_las_oe_en_la_misma_hora():
    sim = motor([10000.0], lambda e: m.Ajuste(niveles=[10100.0]) if e.ts == TS + pd.Timedelta(hours=1) else None)
    hora(sim, 0, 10400, 10420, 10390, 10400)
    assert sim.oe == {10000.0}
    hora(sim, 1, 10400, 10420, 10390, 10400)
    assert sim.oe == {10100.0} and sim.soportes == [10100.0]
    assert sim.cambios == [{'ts': TS + pd.Timedelta(hours=1), 'niveles': 1}]


def test_una_oe_que_el_precio_ya_cruzo_se_compra_antes_de_reemplazarla():
    sim = motor([10000.0], lambda e: m.Ajuste(niveles=[9000.0]) if e.ts == TS + pd.Timedelta(hours=1) else None)
    hora(sim, 0, 10400, 10420, 10390, 10400)
    hora(sim, 1, 9950, 9960, 9940, 9950)   # abre bajo la OE: el bróker ya la compró (a la apertura, al precio de la OE)
    assert 10000.0 in sim.oa and sim.oa[10000.0].precio == 10000.0


def test_la_oa_de_un_nivel_que_sale_de_la_lista_sigue_hasta_cerrar_y_no_vuelve():
    sim = motor([10000.0], lambda e: m.Ajuste(niveles=[20000.0]) if e.ts == TS + pd.Timedelta(hours=2) else None)
    hora(sim, 0, 10300, 10320, 10290, 10300)
    hora(sim, 1, 10100, 10120, 9990, 10050)
    hora(sim, 2, 10500, 10600, 10460, 10580)   # stop en 10450
    assert 10000.0 in sim.oa and sim.soportes == [20000.0]
    hora(sim, 3, 10580, 10590, 10400, 10420)   # OA → OC
    assert sim.oa == {} and sim.oe == set() and sim.por_soporte[10000.0]['compras'] == 1
    assert sim.balance == pytest.approx(3004.5)


def test_el_resultado_trae_los_niveles_que_pasaron_por_la_corrida():
    sim = motor([10000.0], lambda e: m.Ajuste(niveles=[9000.0]) if e.ts == TS + pd.Timedelta(hours=1) else None)
    hora(sim, 0, 10400, 10420, 10390, 10400)
    hora(sim, 1, 10400, 10420, 10390, 10400)
    assert sorted(sim.resultado(10400)['soportes']['soporte']) == [9000.0, 10000.0]


# ─── Cuenta quemada ──────────────────────────────────────────────────────────────────────────────

def test_una_cuenta_quemada_se_cierra_y_la_corrida_termina():
    sim = motor([60000.0], capital=100.0)
    hora(sim, 0, 60400, 60420, 60390, 60400)
    hora(sim, 1, 60000, 60000, 45000, 45000)   # abierto −150 USD: valor −50
    assert sim.terminado and sim.ts_quemado == TS + pd.Timedelta(hours=1)
    assert sim.oa == {} and sim.oe == set() and sim.balance == pytest.approx(-50)
    assert sim.operaciones[-1][5] == 'cuenta_quemada'
    assert sim.curva[-1] == (TS + pd.Timedelta(hours=1), pytest.approx(-50), pytest.approx(-50), 0, 0)
    hora(sim, 2, 45000, 61000, 45000, 61000)   # ya no opera
    assert len(sim.curva) == 2 and sim.balance == pytest.approx(-50)


def test_correr_se_detiene_al_quemarse():
    velas = pd.DataFrame({'Open': [60400, 60000, 45000, 61000], 'High': [60420, 60000, 61000, 61000],
                          'Low': [60390, 45000, 45000, 61000], 'Close': [60400, 45000, 61000, 61000]},
                         index=pd.date_range(TS, periods=4, freq='h'), dtype=float)
    res = motor([60000.0], capital=100.0).correr(velas)
    assert len(res['curva']) == 2 and res['resultado_usd'] == pytest.approx(-150)


# ─── El motor contra el loop real de X1, con niveles que cambian ─────────────────────────────────

SEMILLAS = range(0, 80, 2)   # las pares son de un solo activo: la pausa de X1 pasa de un activo al siguiente
CICLOS_POR_HORA = 3          # X1 repite sus ciclos cada pocos segundos: en una hora llega a su punto fijo


class MotorConRegistro(SimuladorConRegistro, m.Motor):
    """Anota lo mismo que el bróker simulado, y cuenta los casos que la comparación debe haber visto."""
    cobertura = Counter()

    def _decidir(self, precio, precio_cuenta):
        if set(self.oe) - set(self.soportes):
            self.cobertura['reemplazo con pausa' if self._pausa(precio) else 'reemplazo'] += 1
        super()._decidir(precio, precio_cuenta)


def crear_escenario(semilla: int) -> dict:
    """Los precios de las pruebas de la receta, con soportes que cambian cada tanto y exactamente N por ciclo (en X5 v5
    la lista trae N niveles: no hay poda)."""
    esc = t1.crear_escenario(semilla)
    for v in esc['valores']:
        n = esc['params'][v]['N']
        esc['ciclos'][v] = [(precio, lista[:n]) for precio, lista in esc['ciclos'][v]]
    return esc


def por_hora(registro: list) -> list:
    """Los ciclos de X1 pasados a la hora a la que pertenecen. X1 vuelve a enviar el mismo stop en cada ciclo (el stop
    guardado va redondeado a 2 decimales y el nuevo no): dentro de una hora los iguales cuentan una vez."""
    eventos = [(c // CICLOS_POR_HORA, *resto) for c, *resto in registro]
    return sorted([e for e in eventos if e[1] != 'stop'] + list({e for e in eventos if e[1] == 'stop'}))


def correr_motor(esc: dict) -> list:
    registro, v = [], esc['valores'][0]
    p = esc['params'][v]
    ciclos = esc['ciclos'][v]
    niveles = {pd.Timestamp('2025-01-01') + pd.Timedelta(hours=i): lista for i, (_, lista) in enumerate(ciclos)}
    sim = MotorConRegistro(ciclos[0][1], r.Params(v, p['A'], p['B'], p['PM'], None, p['LOTE'], p['MIN'], p['UNITS'], 400,
                                                  CAPITAL), registro)
    sim.politica = lambda e: m.Ajuste(niveles=niveles[e.ts])
    for i, (precio, _) in enumerate(ciclos):
        sim.precio(i, precio)
    assert not sim.terminado
    return registro


def test_el_motor_envia_y_ejecuta_lo_mismo_que_x1_con_niveles_que_cambian(tmp_path, monkeypatch):
    MotorConRegistro.cobertura = cobertura = Counter()
    for semilla in SEMILLAS:
        esc = crear_escenario(semilla)
        v = esc['valores'][0]
        repetido = {**esc, 'ciclos': {v: [c for c in esc['ciclos'][v] for _ in range(CICLOS_POR_HORA)]}}
        carpeta = tmp_path / str(semilla)
        carpeta.mkdir()
        with monkeypatch.context() as mc:
            mc.setattr(t1, 'MT5Simulado', BrokerDelSimulador)
            mc.setattr(t1, 'CICLOS', len(repetido['ciclos'][v]))
            x1 = t1.correr_x1(repetido, carpeta, mc)
        en_x1 = por_hora(x1.registro)
        en_motor = sorted(correr_motor(esc))
        faltan = sorted((Counter(en_x1) - Counter(en_motor)).items())[:3]
        sobran = sorted((Counter(en_motor) - Counter(en_x1)).items())[:3]
        assert en_x1 == en_motor, f'semilla {semilla}: solo X1 {faltan} | solo motor {sobran}'
        cobertura.update(accion for _, accion, *_ in en_motor)

    print(len(SEMILLAS), 'escenarios', dict(cobertura))
    for caso in ('poner', 'cancelar', 'compra', 'stop', 'stop_tocado', 'cerrar', 'reemplazo', 'reemplazo con pausa'):
        assert cobertura[caso] > 0, f'ningún escenario pasó por: {caso}'


# ─── Todo el periodo de BTCUSD ───────────────────────────────────────────────────────────────────

@pytest.mark.skipif(not os.environ.get('X5V5_LENTO'), reason='lento (1,5 minutos): X5V5_LENTO=1 para correrlo')
@pytest.mark.skipif(not (Path(gc.CARPETA_DATA) / 'BTCUSD.parquet').exists(), reason='sin datos de BTCUSD')
def test_una_politica_que_no_cambia_nada_da_lo_mismo_en_todo_el_periodo_de_btcusd():
    """180 niveles parejos entre el mínimo y el máximo de toda la historia y los parámetros de la demo, con tope."""
    velas, minutos = r.cargar_datos('BTCUSD')
    prm = r.construir_params('BTCUSD', 3.0, 0.5, 250.0, 0.85)
    niveles = list(np.linspace(velas['Low'].min(), velas['High'].max(), 180))
    base = r.Simulador(niveles, prm, minutos).correr(velas)
    assert len(base['operaciones']) > 1000 and base['velas_con_minutos'] > 0
    parecidos(base, m.Motor(niveles, prm, minutos, lambda e: None).correr(velas))
