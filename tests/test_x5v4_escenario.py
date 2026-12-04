"""
Escenario h_t de X5 v4 (scripts/X5V4_escenario.py): no cambia al trasladar las velas, usa solo la ventana [t2, t2 + T) y
las fórmulas dan lo esperado en casos donde se calculan a mano.

    conda run -n revenAI python -m pytest tests -q
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5V4_escenario as e  # noqa: E402


def _velas(cierre, apertura=None, alto=None, bajo=None):
    cierre = np.asarray(cierre, dtype=float)
    apertura = np.concatenate([[cierre[0]], cierre[:-1]]) if apertura is None else np.asarray(apertura, dtype=float)
    return pd.DataFrame({'Open': apertura, 'High': np.maximum(apertura, cierre) if alto is None else alto,
                         'Low': np.minimum(apertura, cierre) if bajo is None else bajo, 'Close': cierre},
                        index=pd.date_range('2022-01-01', periods=len(cierre), freq='h'))


@pytest.fixture(scope='module')
def velas_azar():
    rng = np.random.default_rng(0)
    n = 24 * 200
    cierre = 20000 * np.exp(np.cumsum(rng.normal(0, 0.004, n)))
    apertura = np.concatenate([[20000.0], cierre[:-1]])
    return _velas(cierre, apertura, np.maximum(apertura, cierre) * (1 + rng.uniform(0, 0.003, n)),
                  np.minimum(apertura, cierre) * (1 - rng.uniform(0, 0.003, n)))


def test_trasladar_las_velas_no_cambia_ningun_valor(velas_azar):
    ventana = velas_azar.iloc[500:500 + 24 * 30]
    trasladada = ventana * (31000 / float(ventana['Open'].iloc[0]))
    pd.testing.assert_series_equal(e.calcular_escenario(ventana), e.calcular_escenario(trasladada))


def test_solo_usa_la_ventana_de_t2_a_t2_mas_T(velas_azar):
    T = pd.Timedelta(days=30)
    t2 = velas_azar.index[500]
    h = e.calcular_escenarios(velas_azar, [t2], T).iloc[0]
    alterada = velas_azar.copy()
    alterada.iloc[:500] *= 7
    alterada.iloc[500 + 24 * 30:] *= 0.1
    pd.testing.assert_series_equal(h, e.calcular_escenarios(alterada, [t2], T).iloc[0], check_names=False)
    pd.testing.assert_series_equal(h, e.calcular_escenario(velas_azar.iloc[500:500 + 24 * 30], 30), check_names=False)


def test_precio_que_sube_1_por_ciento_por_hora():
    n = 24 * 10
    h = e.calcular_escenario(_velas(100 * 1.01 ** np.arange(1, n + 1), apertura=100 * 1.01 ** np.arange(n)))
    r = np.log(1.01)
    assert h['ret_T'] == pytest.approx(n * r)
    assert h['vol_T'] == pytest.approx(r * np.sqrt(24))
    assert h['mayor_caida_T'] == pytest.approx(0.0)
    assert h['mayor_subida_T'] == pytest.approx(1.01 ** n - 1)
    assert h['dd_max_T'] == pytest.approx(0.0)
    assert h['frac_bajo_T'] == 0.0
    assert h['eficiencia_T'] == pytest.approx(1.0)


def test_caida_y_recuperacion_a_mano():
    # 100 -> 80 en 2 velas (cierres 90 y 80), vuelve a 100 en 2 velas (90 y 100); sin mechas
    h = e.calcular_escenario(_velas([90, 80, 90, 100], apertura=[100, 90, 80, 90]), dias=1)
    assert h['ret_T'] == pytest.approx(0.0)
    assert h['mayor_caida_T'] == pytest.approx(-0.20)
    assert h['mayor_subida_T'] == pytest.approx(0.0)
    assert h['rango_T'] == pytest.approx(0.20)
    assert h['dd_max_T'] == pytest.approx(-0.20)
    assert h['frac_bajo_T'] == pytest.approx(0.75)
    assert h['dia_min_T'] == pytest.approx(1 / 4)
    assert h['eficiencia_T'] == pytest.approx(0.0)
    assert h['vol_T'] == pytest.approx(np.sqrt(np.log(0.9) ** 2 + np.log(80 / 90) ** 2 + np.log(90 / 80) ** 2 +
                                               np.log(100 / 90) ** 2))


def test_lista_esta_completa_y_en_orden():
    h = e.calcular_escenario(_velas([100, 101, 99, 102]), dias=1)
    assert tuple(h.index) == e.ESCENARIO


def test_lista_base_es_subconjunto_del_catalogo():
    assert e.ESCENARIO_BASE == ('ret_T', 'vol_T', 'dd_max_T', 'eficiencia_T')
    assert set(e.ESCENARIO_BASE) <= set(e.ESCENARIO)
