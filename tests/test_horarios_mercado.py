"""
[X5V5-F11] Registro de horarios de mercado: la foto de `registrar` y la línea base desde las velas H1.

    conda run -n revenAI python -m pytest tests/test_horarios_mercado.py -q
"""

import importlib.util
import json
import sys
import types
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import pytest

SCRIPTS = Path(__file__).parent.parent / 'scripts'
sys.path.insert(0, str(SCRIPTS))

import horarios_mercado as hm  # noqa: E402

NY = ZoneInfo('America/New_York')


class _Info:
    trade_mode = 4


class _Tick:
    def __init__(self, t):
        self.time = t


class _Mt5:
    def __init__(self, servidor):
        self.servidor = servidor
        self.llamadas = []

    def initialize(self):
        self.llamadas.append('initialize')
        return True

    def shutdown(self):
        self.llamadas.append('shutdown')

    def symbol_select(self, valor, activar):
        self.llamadas.append(('select', valor))

    def symbol_info(self, valor):
        return _Info()

    def symbol_info_tick(self, valor):
        return _Tick(self.servidor - 20)


def cargar_market_status(monkeypatch, ahora_ny, servidor):
    x1 = types.ModuleType('X1_trading')
    x1._servidor_ahora = lambda: servidor
    x1.mercado_abierto = lambda valor, max_staleness_s=300: True
    monkeypatch.setitem(sys.modules, 'X1_trading', x1)
    mt5 = _Mt5(servidor)
    monkeypatch.setitem(sys.modules, 'MetaTrader5', mt5)
    spec = importlib.util.spec_from_file_location('market_status', SCRIPTS / 'market_status.py')
    ms = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ms)
    ms.ahora_nueva_york = lambda: ahora_ny
    monkeypatch.setitem(sys.modules, 'market_status', ms)
    return ms, mt5


def test_foto_de_una_accion_en_sesion(monkeypatch):
    ahora = datetime(2026, 12, 22, 10, 0, tzinfo=NY)
    servidor = int(ahora.timestamp()) + 2 * 3600
    ms, mt5 = cargar_market_status(monkeypatch, ahora, servidor)

    f = hm.foto('ANT', mt5, ms)

    assert f['utc'] == '2026-12-22T15:00:00Z'
    assert f['estado'] == 'abierto'
    assert f['offset_servidor_h'] == 2.0
    assert f['trade_mode'] == 4
    assert f['edad_tick_s'] == 20
    assert f['proximo_estado'] == 'cerrado'
    assert f['proximo_cambio_ny'].startswith('2026-12-22T16:00:00')


def test_foto_de_crypto_no_declara_proximo_cambio(monkeypatch):
    ahora = datetime(2026, 12, 27, 3, 0, tzinfo=NY)  # domingo
    ms, mt5 = cargar_market_status(monkeypatch, ahora, int(ahora.timestamp()))

    f = hm.foto('BTCUSD', mt5, ms)

    assert f['estado'] == 'abierto'
    assert f['proximo_estado'] is None and f['proximo_cambio_ny'] is None


def test_registrar_agrega_una_linea_por_llamada_y_cierra_mt5(monkeypatch, tmp_path):
    ahora = datetime(2026, 12, 22, 10, 0, tzinfo=NY)
    ms, mt5 = cargar_market_status(monkeypatch, ahora, int(ahora.timestamp()))
    monkeypatch.setattr(hm, 'CARPETA_HORARIOS', tmp_path / 'horarios')

    hm.registrar('TSLA')
    hm.registrar('TSLA')

    lineas = (tmp_path / 'horarios' / 'TSLA.jsonl').read_text().splitlines()
    assert len(lineas) == 2
    assert json.loads(lineas[0])['estado'] == 'abierto'
    assert mt5.llamadas[0] == 'initialize' and mt5.llamadas[-1] == 'shutdown'
    assert ('select', 'TSLA') in mt5.llamadas


def velas_utc(dias, horas_ny):
    """H1 en UTC (sin zona) con vela en esas horas de Nueva York, para cada fecha de `dias`."""
    filas = []
    for dia in dias:
        for h in horas_ny:
            filas.append(datetime(dia.year, dia.month, dia.day, h, tzinfo=NY).astimezone(ZoneInfo('UTC')).replace(tzinfo=None))
    return pd.DataFrame({'DateTime': pd.to_datetime(filas)})


def test_linea_base_ve_horas_feriado_y_cierre_anticipado():
    lunes_a_viernes = pd.bdate_range('2026-11-02', '2026-11-27').date
    feriado = datetime(2026, 11, 26).date()
    corto = datetime(2026, 11, 27).date()
    normales = [d for d in lunes_a_viernes if d not in (feriado, corto)]

    df = pd.concat([velas_utc(normales, range(9, 16)), velas_utc([corto], range(9, 12))], ignore_index=True)
    r = hm.linea_base_activo(df)

    assert r['horas_por_dia_habitual'] == 7
    assert r['dias_de_semana_sin_vela'] == ['2026-11-26']
    assert r['dias_con_menos_horas'] == {'2026-11-27': 3}
    martes = r['fraccion_de_dias_con_vela'][1]
    assert martes[9] == 1.0 and martes[15] == 1.0 and 16 not in martes


def test_linea_base_de_un_24_7_ve_el_fin_de_semana():
    dias = pd.date_range('2026-12-07', '2026-12-20', freq='D').date
    r = hm.linea_base_activo(velas_utc(dias, range(24)))

    assert r['horas_por_dia_habitual'] == 24
    assert set(r['fraccion_de_dias_con_vela']) == set(range(7))
    assert len(r['fraccion_de_dias_con_vela'][5]) == 24
