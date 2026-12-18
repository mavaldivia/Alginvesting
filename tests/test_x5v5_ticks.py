"""
[X5V5-A3] El motor sobre ticks (scripts/X5V5_ticks.py), la referencia para decidir hasta qué `A` se le puede creer al motor.

Pruebas: con y sin el atajo que salta los ticks que no cambian nada el resultado es exactamente el mismo (niveles que
cambian, tope de OA, pérdida máxima y la pausa de X1); la política ve el mismo `Estado` que en el motor de minutos y solo
datos hasta la vela anterior; las hipótesis de prueba son deterministas; y el criterio del `A` mínimo detecta un orden
distinto entre minutos y ticks.

    conda run -n revenAI python -m pytest tests -q
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X4_v4_recolector as r  # noqa: E402
import X5V5_activos as activos  # noqa: E402
import X5V5_motor as m  # noqa: E402
import X5V5_ticks as t  # noqa: E402

INICIO = pd.Timestamp('2026-02-01')


def ticks_sinteticos(horas: int, semilla: int, seg: int = 5, volatilidad: float = 8.0, inicio: float = 60000.0):
    """Camino al azar con tendencias largas (sube y baja unos 2.000 USD varias veces): (velas H1, fechas, bid)."""
    rng = np.random.default_rng(semilla)
    n = horas * 3600 // seg
    fechas = INICIO.to_datetime64() + np.arange(n) * np.timedelta64(seg, 's')
    bid = np.round(inicio + np.cumsum(rng.normal(0, volatilidad, n)) + 1000 * np.sin(np.arange(n) / n * 2 * np.pi * 7), 2)
    tabla = pd.DataFrame({'DateTime': fechas, 'Bid': bid})
    por_hora = tabla.groupby(tabla['DateTime'].dt.floor('h'))['Bid'].agg(Open='first', High='max', Low='min', Close='last')
    return por_hora, fechas, bid


def params(a, perdida_max, tope):
    return r.Params('BTCUSD', a, 0.5 * a, perdida_max, tope, 0.01, 0.01, 1, 400, 3000.0)


def hipotesis(modo='cerca', n=40, delta_h=12, **kw):
    return t.Hipotesis('prueba', modo, n, delta_h, kw.pop('a', 3.0), 0.5, kw.pop('perdida_max', 200.0), frac=0.03, **kw)


def motor(clase, velas, h, tope, politica=None):
    sim = clase([], params(h.a, h.perdida_max, tope), None, politica or h.politica())
    previo = velas.iloc[0]
    sim.sembrar(float(previo['Open']), float(previo['Low']), float(previo['High']))
    return sim


def firma(sim, res):
    return (sim.operaciones, round(sim.balance, 6), sorted(sim.oe), sorted((s, p.precio, p.stop) for s, p in sim.oa.items()),
            round(res['resultado_usd'], 6), res['max_oa'], res['tope_activado'], sim.cambios)


# ─── Con y sin atajo ─────────────────────────────────────────────────────────────────────────────

CASOS = [  # (A, pérdida máxima, tope): sin tope, con tope que manda (cupo de 9 y de 4 OA) y pérdida máxima que sí corta
    (3.0, 200.0, None), (3.0, 200.0, 0.6), (1.0, 20.0, None), (1.0, 20.0, 0.03)]


@pytest.mark.parametrize('a, perdida_max, tope', CASOS)
@pytest.mark.parametrize('modo', ['cerca', 'azar'])
@pytest.mark.parametrize('semilla', [1, 2])
def test_con_y_sin_atajo_sale_lo_mismo_con_niveles_que_cambian(semilla, modo, a, perdida_max, tope):
    velas, fechas, bid = ticks_sinteticos(60, semilla)
    h = hipotesis(modo, a=a, perdida_max=perdida_max, semilla=semilla)
    con, sin = (motor(t.MotorSobreTicks, velas, h, tope) for _ in range(2))
    res = [con.correr_ticks(velas, fechas, bid, atajo=True), sin.correr_ticks(velas, fechas, bid, atajo=False)]
    assert len(sin.operaciones) > 5, 'la prueba no operó lo suficiente para decir algo'
    assert len(sin.cambios) > 3, 'los niveles no cambiaron'
    assert firma(con, res[0]) == firma(sin, res[1])
    pd.testing.assert_frame_equal(res[0]['curva'], res[1]['curva'])


def test_el_tope_manda_en_la_prueba_con_tope():
    velas, fechas, bid = ticks_sinteticos(60, 1)
    h = hipotesis(a=1.0, perdida_max=20.0)
    sim = motor(t.MotorSobreTicks, velas, h, 0.03)
    assert sim.correr_ticks(velas, fechas, bid)['tope_activado']


def test_la_perdida_maxima_corta_en_la_prueba_de_perdida_maxima():
    velas, fechas, bid = ticks_sinteticos(60, 1)
    h = hipotesis(a=1.0, perdida_max=20.0)
    sim = motor(t.MotorSobreTicks, velas, h, None)
    sim.correr_ticks(velas, fechas, bid, atajo=False)
    assert 'perdida_max' in {op[5] for op in sim.operaciones}


def test_el_atajo_salta_ticks():
    velas, fechas, bid = ticks_sinteticos(60, 1)
    h = hipotesis(a=3.0)
    llamadas = []

    class Contado(t.MotorSobreTicks):
        def _punto(self, ts, precio, mirar_perdida_max=True):
            llamadas.append(1)
            super()._punto(ts, precio, mirar_perdida_max)

    motor(Contado, velas, h, 0.3).correr_ticks(velas, fechas, bid)
    assert len(llamadas) < 0.8 * len(bid)


# ─── La política ve lo mismo que en minutos y nada del futuro ────────────────────────────────────

class Registro:
    def __init__(self, base):
        self.base, self.estados = base, []

    def __call__(self, e):
        self.estados.append(e)
        return self.base(e)


def test_la_politica_ve_el_mismo_estado_de_mercado_que_en_el_motor_de_minutos():
    velas, fechas, bid = ticks_sinteticos(48, 3)
    h = hipotesis(a=3.0)
    reg_t, reg_m = Registro(h.politica()), Registro(h.politica())
    motor(t.MotorSobreTicks, velas, h, 0.3, reg_t).correr_ticks(velas, fechas, bid)
    motor(m.Motor, velas, h, 0.3, reg_m).correr(velas)
    assert len(reg_t.estados) == len(reg_m.estados) == len(velas)
    for a, b in zip(reg_t.estados, reg_m.estados):
        assert (a.ts, a.precio, a.minimo, a.maximo) == (b.ts, b.precio, b.minimo, b.maximo)


def test_cambiar_los_ticks_posteriores_no_mueve_lo_que_vio_la_politica():
    velas, fechas, bid = ticks_sinteticos(48, 3)
    h = hipotesis(a=3.0)
    corte = 30
    otro = bid.copy()
    desde = int(np.searchsorted(fechas, velas.index[corte].to_datetime64()))
    otro[desde:] = otro[desde:] + np.random.default_rng(9).normal(0, 300, len(otro) - desde)
    velas2 = pd.DataFrame({'DateTime': fechas, 'Bid': otro})
    velas2 = velas2.groupby(velas2['DateTime'].dt.floor('h'))['Bid'].agg(Open='first', High='max', Low='min', Close='last')
    r1, r2 = Registro(h.politica()), Registro(h.politica())
    motor(t.MotorSobreTicks, velas, h, 0.3, r1).correr_ticks(velas, fechas, bid)
    motor(t.MotorSobreTicks, velas, h, 0.3, r2).correr_ticks(velas2, fechas, otro)
    for a, b in zip(r1.estados[:corte + 1], r2.estados[:corte + 1]):
        assert (a.ts, a.precio, a.minimo, a.maximo, a.valor, a.balance, a.n_oa, a.n_oe) == \
               (b.ts, b.precio, b.minimo, b.maximo, b.valor, b.balance, b.n_oa, b.n_oe)


# ─── Hipótesis de prueba ─────────────────────────────────────────────────────────────────────────

def estado(ts, niveles=(), precio=60000.0, minimo=50000.0, maximo=70000.0):
    return m.Estado(ts, precio, minimo, maximo, 3000.0, 3000.0, 3000.0, 0.0, 0, 0, tuple(niveles), 3.0, 0.5, 250.0)


@pytest.mark.parametrize('modo', ['grilla', 'azar', 'cerca'])
def test_la_politica_regenera_cada_delta_horas_y_siempre_igual(modo):
    h = t.Hipotesis('x', modo, 50, 24, 3.0, 0.5, 250.0, semilla=7)
    cero = t.ORIGEN + pd.Timedelta(days=100)
    a, b = h.politica()(estado(cero)), h.politica()(estado(cero))
    assert a is not None and a.niveles == b.niveles and len(a.niveles) == 50
    assert h.politica()(estado(cero + pd.Timedelta(hours=5), niveles=a.niveles)) is None
    assert h.politica()(estado(cero + pd.Timedelta(hours=24), niveles=a.niveles)) is not None


def test_la_grilla_va_del_minimo_al_maximo_y_cerca_queda_junto_al_precio():
    cero = t.ORIGEN + pd.Timedelta(days=100)
    g = t.Hipotesis('g', 'grilla', 11, 24, 3.0, 0.5, 250.0).politica()(estado(cero)).niveles
    assert (g[0], g[-1]) == (50000.0, 70000.0) and np.allclose(np.diff(g), 2000.0)
    c = t.Hipotesis('c', 'cerca', 11, 24, 3.0, 0.5, 250.0, frac=0.1).politica()(estado(cero)).niveles
    assert (round(c[0]), round(c[-1])) == (54000, 63000)


def test_la_familia_tiene_nombres_distintos_y_la_de_la_demo_por_cada_a():
    fam = t.familia('BTCUSD')
    assert len({h.nombre for h in fam}) == len(fam) == len(t.A_GRILLA) * t.HIPOTESIS_POR_A
    demo = [h for h in fam if h.nombre.startswith('demo_')]
    assert [h.a for h in demo] == list(t.A_GRILLA)
    assert all((h.modo, h.n, h.delta_h, h.factor_b, h.perdida_max) == ('grilla', 180, 24, 0.5, 250.0) for h in demo)
    assert t.familia('BTCUSD') == fam


def test_los_meses_de_btcusd_van_de_enero_al_18_de_junio_de_2026():
    p = t.periodos(activos.ficha_de('BTCUSD'))
    assert [x[0] for x in p] == ['2026-01', '2026-02', '2026-03', '2026-04', '2026-05', '2026-06']
    assert p[0][1] == pd.Timestamp('2026-01-01') and p[-1][2] == pd.Timestamp('2026-06-19')
    assert p[-2][2] == pd.Timestamp('2026-06-01')
    assert [x[0] for x in t.periodos(activos.ficha_de('BTCUSD'), '2026-03', '2026-04')] == ['2026-03', '2026-04']


# ─── Criterio del A mínimo ───────────────────────────────────────────────────────────────────────

def casos(resultados_ticks, resultados_minutos, meses=2):
    filas = []
    for i, (rt, rm) in enumerate(zip(resultados_ticks, resultados_minutos)):
        for mes in range(meses):
            filas.append({'nombre': f'h{i}', 'mes': mes, 'resultado_ticks': rt / meses, 'resultado_minutos': rm / meses})
    return pd.DataFrame(filas)


def test_el_criterio_acepta_el_mismo_orden_aunque_los_valores_difieran():
    ev = t._evaluar(casos([100, 400, 700, 1000, 1300], [90, 420, 650, 1100, 1280]), 2, 'resultado_minutos')
    assert ev['cumple'] and ev['pares_invertidos'] == 0


def test_el_criterio_rechaza_un_par_invertido_con_diferencia_grande():
    ev = t._evaluar(casos([100, 400, 700, 1000, 1300], [100, 400, 1500, 1000, 1300]), 2, 'resultado_minutos')
    assert not ev['cumple'] and ev['pares_invertidos'] > 0 and ev['arrepentimiento_usd_mes'] > t.BRECHA_USD_MES


def test_el_criterio_no_exige_orden_entre_hipotesis_que_ticks_no_distingue():
    base = [100, 110] + [300 * k for k in range(1, 9)]
    ev = t._evaluar(casos(base, [110, 100] + base[2:]), 2, 'resultado_minutos')
    assert ev['cumple'] and ev['pares_invertidos'] == 0
