"""
Control de calidad de la recolección de X5 v4 (scripts/X5V4_control.py): una corrida real sobre velas H1 sintéticas pasa sin
fallas, y cada tipo de daño (valor vacío, id repetido, lote que falta, fecha fuera de rango) se detecta.

    conda run -n revenAI python -m pytest tests -q
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5_sampleo_config as cfg  # noqa: E402
import X5V4_control as ctl  # noqa: E402
import X5V4_recolectar as rec  # noqa: E402

T_DIAS = 20
N_ITER = 8


@pytest.fixture(scope='module')
def velas():
    rng = np.random.default_rng(0)
    n = 24 * 365 * 2
    cierre = 20000 * np.exp(np.cumsum(rng.normal(0, 0.004, n)))
    apertura = np.concatenate([[20000.0], cierre[:-1]])
    alto = np.maximum(apertura, cierre) * (1 + rng.uniform(0, 0.003, n))
    bajo = np.minimum(apertura, cierre) * (1 - rng.uniform(0, 0.003, n))
    return pd.DataFrame({'Open': apertura, 'High': alto, 'Low': bajo, 'Close': cierre},
                        index=pd.date_range('2022-01-01', periods=n, freq='h'))


@pytest.fixture
def carpeta(velas, tmp_path, monkeypatch):
    monkeypatch.setattr(cfg, 'T_DIAS', T_DIAS)
    monkeypatch.setattr(cfg, 'N_RANGO', (10, 15))
    monkeypatch.setattr(cfg, 'K_CONFIGS', 2)
    return rec.ejecutar(tmp_path, 'BTCUSD', 7, N_ITER, 4, datos=(velas, None), version='test')


def fallas(carpeta, velas):
    return [texto for nivel, texto in ctl.controlar(carpeta, N_ITER, velas) if nivel == 'FALLA']


def editar(carpeta, tabla, cambio):
    ruta = sorted((carpeta / tabla).glob('lote_*.parquet'))[0]
    df = pd.read_parquet(ruta)
    cambio(df)
    df.to_parquet(ruta)


def test_corrida_limpia_no_tiene_fallas(carpeta, velas):
    assert fallas(carpeta, velas) == []


def test_detecta_valor_vacio(carpeta, velas):
    editar(carpeta, 'configs', lambda df: df.__setitem__('resultado_usd', df['resultado_usd'].where(df.index != 0)))
    assert any('sin valores vacíos' in f for f in fallas(carpeta, velas))


def test_detecta_id_repetido(carpeta, velas):
    editar(carpeta, 'iteraciones', lambda df: df.__setitem__('id', [0] * len(df)))
    assert any('ids de iteraciones únicos' in f for f in fallas(carpeta, velas))


def test_detecta_lote_que_falta_en_una_tabla(carpeta, velas):
    sorted((carpeta / 'soportes').glob('lote_*.parquet'))[0].unlink()
    assert any('lotes iguales' in f for f in fallas(carpeta, velas))


def test_detecta_fecha_fuera_de_rango(carpeta, velas):
    editar(carpeta, 'iteraciones', lambda df: df.__setitem__('t', pd.Timestamp('2000-01-01')))
    assert any(f.startswith('t dentro de') for f in fallas(carpeta, velas))
