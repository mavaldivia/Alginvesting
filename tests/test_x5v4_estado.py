"""
Estado s_t de X5 v4 (scripts/X5V4_estado.py): no mira el futuro, las ventanas incompletas quedan en NaN y las fórmulas dan lo
esperado en un caso donde se calculan a mano.

    conda run -n revenAI python -m pytest tests -q
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5V4_estado as e  # noqa: E402

HORAS = 24 * 120


@pytest.fixture(scope='module')
def velas_azar():
    rng = np.random.default_rng(0)
    cierre = 20000 * np.exp(np.cumsum(rng.normal(0, 0.004, HORAS)))
    apertura = np.concatenate([[20000.0], cierre[:-1]])
    return pd.DataFrame({'Open': apertura, 'High': np.maximum(apertura, cierre) * (1 + rng.uniform(0, 0.003, HORAS)),
                         'Low': np.minimum(apertura, cierre) * (1 - rng.uniform(0, 0.003, HORAS)), 'Close': cierre,
                         'Tick_Volume': rng.integers(100, 5000, HORAS).astype(float)},
                        index=pd.date_range('2022-01-01', periods=HORAS, freq='h'))


def test_borrar_el_futuro_no_cambia_ningun_valor(velas_azar):
    completo = e.calcular_estado(velas_azar)
    for k in (1400, 2000, HORAS - 1):
        sin_futuro = e.calcular_estado(velas_azar.iloc[:k + 1]).iloc[-1]
        pd.testing.assert_series_equal(sin_futuro, completo.iloc[k], check_names=False)


def test_lista_base_esta_en_el_catalogo(velas_azar):
    assert set(e.ESTADO_BASE) <= set(e.calcular_estado(velas_azar).columns)


def test_ventana_incompleta_es_nan(velas_azar):
    estado = e.calcular_estado(velas_azar)
    for d in e.VENTANAS:
        n = d * 24
        assert estado[f'vol_{d}d'].iloc[:n].isna().all() and estado[f'vol_{d}d'].iloc[n:].notna().all()
    assert estado['vol_ratio'].iloc[:56 * 24].isna().all() and estado['vol_rel'].iloc[:56 * 24].isna().all()


def test_formulas_con_precio_que_sube_1_por_ciento_por_hora():
    n = 24 * 70
    cierre = 100 * 1.01 ** np.arange(n)
    velas = pd.DataFrame({'Open': cierre, 'High': cierre, 'Low': cierre, 'Close': cierre, 'Tick_Volume': 1000.0},
                         index=pd.date_range('2022-01-01', periods=n, freq='h'))
    s = e.calcular_estado(velas).iloc[-1]
    r = np.log(1.01)
    assert s['vol_7d'] == pytest.approx(r * np.sqrt(24))
    assert s['ret_7d'] == pytest.approx(168 * r)
    assert s['dd_7d'] == pytest.approx(0) and s['dias_max_7d'] == pytest.approx(0) and s['pos_rango_7d'] == pytest.approx(1)
    assert s['rango_7d'] == pytest.approx(1 - 1.01 ** -167)
    assert s['dist_sma_7d'] == pytest.approx(1 / np.mean(1.01 ** -np.arange(168)) - 1)
    assert s['vol_ratio'] == pytest.approx(0) and s['vol_rel'] == pytest.approx(0)


def test_dias_desde_el_maximo():
    n = 24 * 70
    cierre = np.full(n, 100.0)
    alto = cierre.copy()
    alto[-49] = 120.0  # el máximo quedó hace 48 horas
    velas = pd.DataFrame({'Open': cierre, 'High': alto, 'Low': cierre, 'Close': cierre, 'Tick_Volume': 1000.0},
                         index=pd.date_range('2022-01-01', periods=n, freq='h'))
    s = e.calcular_estado(velas).iloc[-1]
    assert s['dias_max_7d'] == pytest.approx(2 / 7) and s['dd_7d'] == pytest.approx(100 / 120 - 1)
