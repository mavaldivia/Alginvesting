"""Cobertura de datos (`[X5V5-O2]`): qué se marca como atrasado y el contraste de X3."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import cobertura_datos as cob  # noqa: E402

HOY = pd.Timestamp('2026-12-28')


def _fechas(h1='2026-12-28', x2='2026-12-27', historia='2026-12-26'):
    h1 = pd.Timestamp(h1)
    return {'H1': h1, 'M1': h1, 'X3': h1,
            'X2': pd.Timestamp(x2) if x2 else None,
            'X2 historia': pd.Timestamp(historia) if historia else None}


def _h1(n=600):
    rng = np.random.default_rng(1)
    close = 60000 * np.exp(rng.normal(0, 0.01, n).cumsum())
    return pd.DataFrame({'DateTime': pd.date_range('2026-01-01', periods=n, freq='h'),
                         'High': close * 1.01, 'Low': close * 0.99, 'Close': close})


def test_al_dia_no_marca_nada():
    assert cob.atrasadas('BTCUSD', _fechas(), HOY, 4) == set()


def test_marca_velas_y_x2_atrasados():
    assert cob.atrasadas('BTCUSD', _fechas(h1='2026-12-22', x2='2026-11-19'), HOY, 4) == {'H1', 'M1', 'X3', 'X2'}


def test_historia_solo_se_exige_donde_existe():
    f = _fechas(historia=None)
    assert cob.atrasadas('BTCUSD', f, HOY, 4) == {'X2 historia'}
    assert cob.atrasadas('TSLA', f, HOY, 4) == set()


def test_x3_calza_con_el_calculo_aparte():
    assert cob.contrastar_x3(_h1()) == []


def test_x3_detecta_una_diferencia(monkeypatch):
    original = cob.x3_aparte

    def con_error(*a):
        out = original(*a)
        out['rsi_14'] = out['rsi_14'] + 0.01
        return out

    monkeypatch.setattr(cob, 'x3_aparte', con_error)
    assert cob.contrastar_x3(_h1()) == ['rsi_14']
