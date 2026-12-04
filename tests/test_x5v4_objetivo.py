"""
Función biobjetivo de X5 v4 (scripts/X5V4_objetivo.py): los dos riesgos se cuentan bien, la frontera descarta lo dominado y
`elegir` respeta el riesgo máximo.

    conda run -n revenAI python -m pytest tests -q
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5V4_objetivo as ob  # noqa: E402


def test_evaluar_cuenta_quemadas_y_casi_quemadas():
    r = ob.evaluar(res=[-3000, -1700, 500, 1000], quemada=[True, False, False, False],
                   valor_min=[-50, 1300, 2800, 3000], capital=3000)
    assert r['p_quemar'] == 0.25 and r['p_casi'] == 0.5  # 1300 y -50 quedan bajo 1500
    assert r['media'] == pytest.approx(-800) and r['n'] == 4 and r['cvar10'] == -3000


def test_frontera_descarta_lo_dominado_y_ordena_por_riesgo():
    df = pd.DataFrame({'p_casi': [0.1, 0.2, 0.3, 0.25], 'media': [700, 900, 850, 1000]}, index=list('abcd'))
    assert ob.frontera(df).index.tolist() == ['a', 'b', 'd']  # c rinde menos que d con más riesgo


def test_elegir_toma_la_mayor_ganancia_dentro_del_riesgo_maximo():
    df = pd.DataFrame({'p_casi': [0.1, 0.2, 0.3], 'media': [700, 900, 1100]}, index=list('abc'))
    assert ob.elegir(df, 0.25).name == 'b'
    assert ob.elegir(df, 0.05) is None
