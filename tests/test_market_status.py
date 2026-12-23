"""
[X5V5-F9] Toda acción de `VALORES` (ANT incluida) usa las horas de Nueva York en `market_status.py`.

    conda run -n revenAI python -m pytest tests/test_market_status.py -q
"""

import importlib.util
import sys
import types
from datetime import datetime
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).parent.parent / 'scripts'
sys.path.insert(0, str(SCRIPTS))

import config  # noqa: E402
from X2_fundamentals import _CRYPTO  # noqa: E402

ZONA_NY = importlib.import_module('zoneinfo').ZoneInfo('America/New_York')

ACCIONES = [v for v in config.VALORES if v not in _CRYPTO]


class _Mt5:
    def symbol_info(self, valor):
        return object()


def cargar_market_status(monkeypatch):
    x1 = types.ModuleType('X1_trading')
    x1._servidor_ahora = lambda: None
    x1.mercado_abierto = lambda valor, max_staleness_s=300: True
    monkeypatch.setitem(sys.modules, 'MetaTrader5', _Mt5())
    monkeypatch.setitem(sys.modules, 'X1_trading', x1)
    spec = importlib.util.spec_from_file_location('market_status_bajo_prueba', SCRIPTS / 'market_status.py')
    ms = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ms)
    return ms


def ny(hora, minuto=0):
    # martes 2026-12-22
    return datetime(2026, 12, 22, hora, minuto, tzinfo=ZONA_NY)


@pytest.mark.parametrize('valor', ACCIONES)
def test_toda_accion_de_valores_esta_en_acciones_usa(valor, monkeypatch):
    ms = cargar_market_status(monkeypatch)
    assert valor in ms.ACCIONES_USA


def test_ant_da_lo_mismo_que_tsla_a_la_misma_hora(monkeypatch):
    ms = cargar_market_status(monkeypatch)
    for hora, minuto, esperado in [(3, 0, 'cerrado'), (6, 0, 'pre-market'), (10, 0, 'abierto'), (16, 0, 'cerrado')]:
        ahora = ny(hora, minuto)
        assert ms.estado_mercado('ANT', ahora) == ms.estado_mercado('TSLA', ahora) == esperado


def test_ant_tiene_proximo_cambio_como_tsla(monkeypatch):
    ms = cargar_market_status(monkeypatch)
    ahora = ny(10, 0)
    assert ms.proximo_cambio('ANT', 'abierto', ahora) == ms.proximo_cambio('TSLA', 'abierto', ahora)
    assert ms.proximo_cambio('ANT', 'abierto', ahora) is not None
