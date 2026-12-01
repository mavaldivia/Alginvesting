"""
Descarga de ticks de X0 con un MetaTrader5 falso (en Mac no existe el real).

    conda run -n revenAI python -m pytest tests -q
"""

import datetime
import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X0_data_supports as x0  # noqa: E402

HOY = datetime.datetime.now(datetime.timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
INICIO = HOY - datetime.timedelta(days=20)


def mt5_falso(historia_desde, hasta, falla_desde=None, sin_historia=()):
    """Un tick cada 6 horas, dos de ellos en el mismo milisegundo, entre `historia_desde` y `hasta`."""
    ms = np.arange(int(historia_desde.timestamp()), int(hasta.timestamp()), 6 * 3600) * 1000
    ms = np.sort(np.append(ms, ms[-3]))
    ticks = np.zeros(len(ms), dtype=[('time_msc', 'i8'), ('bid', 'f8'), ('ask', 'f8')])
    ticks['time_msc'], ticks['bid'], ticks['ask'] = ms, ms % 1000 + 100, ms % 1000 + 101

    def copy_ticks_range(valor, desde, hasta_pedido, flags):
        if falla_desde is not None and hasta_pedido > falla_desde:
            return None
        if sin_historia is None and hasta_pedido <= historia_desde:
            return None
        ini, fin = desde.timestamp() * 1000, hasta_pedido.timestamp() * 1000
        return ticks[(ticks['time_msc'] >= ini) & (ticks['time_msc'] <= fin)]

    return types.SimpleNamespace(initialize=lambda: True, shutdown=lambda: None, symbol_select=lambda *a: True,
                                 last_error=lambda: (0, ''), copy_ticks_range=copy_ticks_range,
                                 COPY_TICKS_INFO=1), len(ms)


def descargar(monkeypatch, tmp_path, mt5):
    monkeypatch.setitem(sys.modules, 'MetaTrader5', mt5)
    monkeypatch.setattr(x0, 'FECHA_INICIAL_TICKS', f'{INICIO:%Y-%m-%d}')
    monkeypatch.setattr(x0.time, 'sleep', lambda s: None)
    x0.descargar_datos_ticks(['BTCUSD'], tmp_path, verbose=False)
    return pd.read_parquet(tmp_path / 'BTCUSD.parquet')


def test_primera_vez_trae_toda_la_historia_y_despues_solo_agrega(monkeypatch, tmp_path):
    mt5, n = mt5_falso(INICIO, HOY - datetime.timedelta(days=5))
    primera = descargar(monkeypatch, tmp_path, mt5)
    assert len(primera) == n and primera.DateTime.is_monotonic_increasing   # sin perder el repetido
    mt5, n = mt5_falso(INICIO, HOY)
    segunda = descargar(monkeypatch, tmp_path, mt5)
    assert segunda.DateTime.is_monotonic_increasing
    pd.testing.assert_frame_equal(segunda.iloc[:len(primera) - 1], primera.iloc[:-1])
    assert segunda.DateTime.max() > primera.DateTime.max()
    assert descargar(monkeypatch, tmp_path, mt5).equals(segunda)            # repetir no duplica


def test_un_error_a_mitad_no_deja_huecos(monkeypatch, tmp_path):
    mt5, _ = mt5_falso(INICIO, HOY, falla_desde=INICIO + datetime.timedelta(days=10))
    parcial = descargar(monkeypatch, tmp_path, mt5)
    assert parcial.DateTime.max() < pd.Timestamp((INICIO + datetime.timedelta(days=7)).replace(tzinfo=None))
    mt5, n = mt5_falso(INICIO, HOY)
    completo = descargar(monkeypatch, tmp_path, mt5)
    assert len(completo) == n and completo.DateTime.diff().max() <= pd.Timedelta(hours=6)


@pytest.mark.parametrize('sin_historia', [(), None], ids=['responde_vacio', 'responde_error'])
def test_si_el_broker_guarda_menos_historia_parte_donde_hay(monkeypatch, tmp_path, sin_historia):
    mt5, n = mt5_falso(HOY - datetime.timedelta(days=4), HOY, sin_historia=sin_historia)
    assert len(descargar(monkeypatch, tmp_path, mt5)) == n
