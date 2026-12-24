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


# ─── El reloj Δ ──────────────────────────────────────────────────────────────────────────────────
# [X5V5-D4b] `correr_ticks` llamaba a la política sin pasar por el reloj: con una política que espera `actualiza` (de
# H015 en adelante) nunca recibía niveles y no compraba nada.

def con_reloj(clase, politica, delta_h, tope=0.3):
    sim = clase([], params(3.0, 200.0, tope), None, politica, reloj=m.Reloj(delta_h))
    sim.sembrar(60000.0, 59000.0, 61000.0)
    return sim


def niveles_cerca(e, n=40, frac=0.03):
    return m.Ajuste(niveles=np.linspace(e.precio * (1 - frac), e.precio * (1 + frac / 2), n).tolist())


def espera_actualiza(e):
    return niveles_cerca(e) if e.actualiza else None


def siempre_da_niveles(e):
    return niveles_cerca(e)


@pytest.mark.parametrize('politica', [espera_actualiza, siempre_da_niveles])
def test_con_reloj_los_niveles_se_regeneran_cada_delta_horas_en_ticks_igual_que_en_minutos(politica):
    velas, fechas, bid = ticks_sinteticos(60, 1)
    sim_t, sim_m = (con_reloj(clase, politica, 12) for clase in (t.MotorSobreTicks, m.Motor))
    sim_t.correr_ticks(velas, fechas, bid)
    sim_m.correr(velas)
    efectivas = [a['ts_efectiva'] for a in sim_t.actualizaciones]
    assert efectivas == [velas.index[0] + pd.Timedelta(hours=12 * k) for k in range(5)]
    assert sim_t.actualizaciones == sim_m.actualizaciones
    assert len(sim_t.operaciones) > 3, 'con niveles de las actualizaciones el motor tenía que comprar'


def test_con_reloj_el_atajo_no_cambia_el_resultado():
    velas, fechas, bid = ticks_sinteticos(60, 2)
    con, sin = (con_reloj(t.MotorSobreTicks, espera_actualiza, 12) for _ in range(2))
    res = [con.correr_ticks(velas, fechas, bid, atajo=True), sin.correr_ticks(velas, fechas, bid, atajo=False)]
    assert len(sin.operaciones) > 3, 'la prueba no operó lo suficiente para decir algo'
    assert firma(con, res[0]) == firma(sin, res[1])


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


def test_los_meses_de_btcusd_van_de_enero_al_ultimo_dia_con_ticks():
    p = t.periodos(activos.ficha_de('BTCUSD'), fin_datos=pd.Timestamp('2026-06-19'))
    assert [x[0] for x in p] == ['2026-01', '2026-02', '2026-03', '2026-04', '2026-05', '2026-06']
    assert p[0][1] == pd.Timestamp('2026-01-01') and p[-1][2] == pd.Timestamp('2026-06-19')
    assert p[-2][2] == pd.Timestamp('2026-06-01')
    assert [x[0] for x in t.periodos(activos.ficha_de('BTCUSD'), '2026-03', '2026-04')] == ['2026-03', '2026-04']
    assert [x[0] for x in t.periodos(activos.ficha_de('BTCUSD'), '2026-03', '2026-08', pd.Timestamp('2026-05-10'))] == ['2026-03', '2026-04', '2026-05']
    with pytest.raises(ValueError, match='fin_datos'):
        t.periodos(activos.ficha_de('BTCUSD'))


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


# ─── Una hora sin ticks baja de nivel: minutos, y si no hay, la vela según su dirección ──────────

def _tres_horas_la_del_medio_sin_ticks():
    """Hora 0 y 2 con ticks planos en 60.000; la hora 1 no tiene ticks y su vela baja a 58.800 y vuelve a 60.000."""
    horas = pd.date_range(INICIO, periods=3, freq='h')
    velas = pd.DataFrame({'Open': [60000.0] * 3, 'High': [60000.0] * 3, 'Low': [60000.0, 58800.0, 60000.0],
                          'Close': [60000.0] * 3}, index=horas)
    fechas = np.array([horas[0], horas[0] + pd.Timedelta('30min'), horas[2], horas[2] + pd.Timedelta('30min')],
                      dtype='datetime64[ns]')
    return velas, fechas, np.full(4, 60000.0)


def _corrida_con_nivel_en_59000(velas, fechas, bid, minutos=None):
    def politica(e):
        return m.Ajuste(niveles=[59000.0]) if not e.niveles else None

    sim = t.MotorSobreTicks([], params(1.0, 200.0, None), minutos, politica)
    sim.sembrar(60000.0, 60000.0, 60000.0)
    return sim.correr_ticks(velas, fechas, bid)


def test_una_hora_sin_ticks_se_recorre_con_la_direccion_de_su_vela():
    velas, fechas, bid = _tres_horas_la_del_medio_sin_ticks()
    res = _corrida_con_nivel_en_59000(velas, fechas, bid)
    assert res['horas_sin_ticks'] == 1
    compra = res['operaciones'].iloc[0]
    assert (compra['soporte'], compra['precio_apertura']) == (59000.0, 59000.0)
    assert compra['ts_apertura'] == velas.index[1]  # en la hora sin ticks, no al volver los ticks
    assert len(res['curva']) == 3


def test_una_hora_sin_ticks_usa_los_minutos_si_los_hay_y_hacen_falta():
    velas, fechas, bid = _tres_horas_la_del_medio_sin_ticks()
    velas.loc[velas.index[1], ['High', 'Close']] = [60100.0, 58900.0]
    minutos = pd.date_range(velas.index[1], periods=60, freq='min')
    m1 = pd.DataFrame({'DateTime': minutos, 'Open': 58800.0, 'High': 58800.0, 'Low': 58800.0, 'Close': 58800.0})
    m1.loc[0, ['Open', 'High', 'Low', 'Close']] = [60000.0, 60000.0, 58800.0, 58800.0]  # baja y compra la OE
    m1.loc[40, ['Open', 'High', 'Low', 'Close']] = [58800.0, 60100.0, 58800.0, 60100.0]  # sube: el stop se pone
    m1.loc[41, ['Open', 'High', 'Low', 'Close']] = [60100.0, 60100.0, 58900.0, 58900.0]  # baja: toca el stop
    m1.loc[42:, ['Open', 'High', 'Low', 'Close']] = 58900.0

    sin_minutos = _corrida_con_nivel_en_59000(velas, fechas, bid)
    con_minutos = _corrida_con_nivel_en_59000(velas, fechas, bid, r.Minutos(m1))
    # La vela sola (cierre bajo apertura: O-H-L-C) sube antes de comprar: la OA queda abierta con su stop sin tocar.
    assert sin_minutos['operaciones']['motivo'].iloc[0] is None
    # Con minutos el orden real manda: compra abajo, sube, y el stop se toca al volver a bajar.
    assert con_minutos['operaciones']['motivo'].iloc[0] == 'trailing_stop'
    assert con_minutos['velas_con_minutos'] == 1


def test_sin_ningun_tick_en_el_periodo_corre_con_las_velas():
    velas, _, _ = _tres_horas_la_del_medio_sin_ticks()
    res = _corrida_con_nivel_en_59000(velas, np.array([], dtype='datetime64[ns]'), np.array([]))
    assert res['horas_sin_ticks'] == 3
    assert res['operaciones'].iloc[0]['precio_apertura'] == 59000.0


def _hora_con_el_minuto_30_sin_ticks(con_vela_m1: bool):
    """Una hora con ticks planos en 60.000 salvo el minuto 30, que no tiene ticks. Su vela M1 (si está) baja a 58.800
    y vuelve a 60.000, y la H1 la incluye."""
    hora = pd.date_range(INICIO, periods=1, freq='h')
    velas = pd.DataFrame({'Open': [60000.0], 'High': [60000.0], 'Low': [58800.0], 'Close': [60000.0]}, index=hora)
    minutos = pd.date_range(INICIO, periods=60, freq='min')
    fechas = minutos.delete(30).to_numpy().astype('datetime64[ns]')
    m1 = pd.DataFrame({'DateTime': minutos, 'Open': 60000.0, 'High': 60000.0, 'Low': 60000.0, 'Close': 60000.0})
    m1.loc[30, 'Low'] = 58800.0
    if not con_vela_m1:
        m1 = m1.drop(index=30)
    return velas, fechas, np.full(len(fechas), 60000.0), r.Minutos(m1)


def test_un_minuto_sin_ticks_se_recorre_como_su_vela_m1():
    velas, fechas, bid, minutos = _hora_con_el_minuto_30_sin_ticks(con_vela_m1=True)
    res = _corrida_con_nivel_en_59000(velas, fechas, bid, minutos)
    assert (res['horas_sin_ticks'], res['minutos_sin_ticks']) == (0, 1)
    compra = res['operaciones'].iloc[0]
    assert (compra['soporte'], compra['precio_apertura']) == (59000.0, 59000.0)  # la baja del minuto sin ticks se vio
    assert len(res['curva']) == 1


def test_un_minuto_sin_ticks_y_sin_vela_m1_se_une_con_un_salto():
    velas, fechas, bid, minutos = _hora_con_el_minuto_30_sin_ticks(con_vela_m1=False)
    res = _corrida_con_nivel_en_59000(velas, fechas, bid, minutos)
    assert res['minutos_sin_ticks'] == 0
    assert res['operaciones'].empty  # no hay nada que recorrer: el precio sigue en 60.000 antes y después


def test_una_ficha_sin_ticks_desde_da_un_error_claro_y_con_desde_explicito_sigue_andando():
    import dataclasses
    ficha = dataclasses.replace(activos.ficha_de('BTCUSD'), ticks_desde='')
    with pytest.raises(ValueError, match='ticks_desde'):
        t.periodos(ficha)
    assert [x[0] for x in t.periodos(ficha, '2026-03', '2026-04')] == ['2026-03', '2026-04']
