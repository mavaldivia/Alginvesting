"""
Tablas de entrenamiento de X5 v4 (scripts/X5V4_tablas.py): los conteos por tramo suman `N`, `s_t` y `s_t2` no usan
velas posteriores a su instante, y (con la recolección real, si está) la suma de los soportes reproduce el
resultado de cada configuración.

    conda run -n revenAI python -m pytest tests -q
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import config as gc  # noqa: E402
import X5V4_escenario as esc  # noqa: E402
import X5V4_estado as est  # noqa: E402
import X5V4_tablas as tb  # noqa: E402


@pytest.fixture(scope='module')
def velas():
    rng = np.random.default_rng(1)
    n = 24 * 400
    cierre = 20000 * np.exp(np.cumsum(rng.normal(0, 0.004, n)))
    apertura = np.concatenate([[20000.0], cierre[:-1]])
    return pd.DataFrame({'Open': apertura, 'High': np.maximum(apertura, cierre) * (1 + rng.uniform(0, 0.003, n)),
                         'Low': np.minimum(apertura, cierre) * (1 - rng.uniform(0, 0.003, n)), 'Close': cierre,
                         'Tick_Volume': rng.uniform(100, 1000, n)},
                        index=pd.date_range('2022-01-01', periods=n, freq='h'))


def _recoleccion(velas, ids):
    """Iteraciones y configs a mano (2 configuraciones por iteración) sobre las velas sintéticas."""
    t = velas.index[24 * 100]
    its = pd.DataFrame({'id': ids, 't': t, 't2': [velas.index[24 * (150 + 10 * i)] for i in ids], 'T_dias': 30,
                        'n': 4, 'precio_t': 100.0, 'soportes': [[30.0, 80.0, 100.0, 250.0]] * len(ids)})
    filas = [{'id': i, 'config': c, 'a': 2.0, 'factor_b': 0.5, 'perdida_max': 200.0, 'tope': np.nan if c else 0.6,
              'resultado_usd': 10.0 * i, 'caida_max_usd': 5.0, 'ts_quemado': pd.NaT, 'tope_activado': False,
              'compras_en_salto_multiple': 0} for i in ids for c in range(2)]
    return its, pd.DataFrame(filas)


def test_los_conteos_por_tramo_suman_n_y_respetan_los_bordes():
    d = np.array([-0.7, -0.6, -0.41, 0.0, 0.099, 0.1, 0.99, 1.0, 5.0])
    cuentas = tb.contar_tramos(d)
    assert cuentas.sum() == len(d) and len(cuentas) == 10
    assert cuentas.tolist() == [1, 2, 0, 0, 0, 2, 1, 0, 1, 2]  # [borde, siguiente): −0,6, 0,0, 0,1 y 1,0 abren tramo


def test_contexto_tiene_una_fila_por_config_y_los_tramos_suman_n(velas):
    its, cfgs = _recoleccion(velas, [0, 1, 2])
    ctx = tb.tabla_contexto(its, cfgs, velas)
    assert len(ctx) == 6 and ctx[['id', 'config']].duplicated().sum() == 0
    assert (ctx[tb.COLUMNAS_TRAMOS].sum(axis=1) == ctx['n']).all()
    assert ctx['sin_tope'].tolist() == [False, True] * 3 and ctx['exacta'].all() and not ctx['quemada'].any()


def test_s_t_y_s_t2_no_usan_velas_posteriores_a_su_instante(velas):
    its, cfgs = _recoleccion(velas, [0, 1])
    ctx = tb.tabla_contexto(its, cfgs, velas)
    fila = ctx[ctx['id'] == 1].iloc[0]
    solo_hasta_t = est.calcular_estado(velas[velas.index <= fila['t']]).iloc[-1]
    solo_antes_de_t2 = est.calcular_estado(velas[velas.index < fila['t2']]).iloc[-1]
    for nombre in est.ESTADO_BASE:
        assert fila[f's_{nombre}'] == pytest.approx(solo_hasta_t[nombre])
        assert fila[f's2_{nombre}'] == pytest.approx(solo_antes_de_t2[nombre])


def test_h_sale_de_la_ventana_t2_mas_T(velas):
    its, cfgs = _recoleccion(velas, [0])
    fila = tb.tabla_contexto(its, cfgs, velas).iloc[0]
    ventana = velas[(velas.index >= fila['t2']) & (velas.index < fila['t2'] + pd.Timedelta(days=30))]
    esperado = esc.calcular_escenario(ventana, 30)
    for nombre in esc.ESCENARIO_BASE:
        assert fila[f'h_{nombre}'] == pytest.approx(esperado[nombre])


def test_tabla_soportes_posicion_y_vecinos():
    d = [0.5, -0.5, 0.0]  # desordenados a propósito
    s = pd.DataFrame({'id': 0, 'config': 0, 'soporte': [150.0, 50.0, 100.0], 'distancia_t': d, 'compras': 1,
                      'cerrado_usd': 1.0, 'abierto_usd': 2.0, 'peor_flotante_usd': -3.0})
    out = tb.tabla_soportes(s)
    assert out['distancia_t'].tolist() == [-0.5, 0.0, 0.5] and out['j'].tolist() == [0, 1, 2]
    assert out['pos'].tolist() == [0.0, 0.5, 1.0]
    assert out['gap_abajo'].tolist() == [0.0, 0.5, 0.5] and out['gap_arriba'].tolist() == [0.5, 0.5, 0.0]


_REAL = Path(gc.CARPETA_X5_V4) / 'BTCUSD_s0'


@pytest.mark.skipif(not (_REAL / 'configs').exists(), reason='sin la recolección real de BTCUSD')
def test_con_datos_reales_la_suma_de_soportes_reproduce_el_resultado_de_cada_config():
    lote = sorted((_REAL / 'soportes').glob('lote_*.parquet'))[0]
    s = tb.tabla_soportes(pd.read_parquet(lote))
    por_config = (s['cerrado_usd'] + s['abierto_usd']).groupby([s['id'], s['config']]).sum()
    c = pd.read_parquet(_REAL / 'configs').set_index(['id', 'config']).loc[por_config.index]
    assert np.allclose(por_config, c['resultado_usd'], atol=0.01)
