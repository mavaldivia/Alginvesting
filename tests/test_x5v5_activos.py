"""
Fichas y revisión de datos de X5 v5 (scripts/X5V5_activos.py): corte, tramo reservado, avisos y huella de los datos.

    conda run -n revenAI python -m pytest tests -q
"""

import dataclasses
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5V5_activos as a  # noqa: E402

HORAS = pd.date_range('2026-06-17 00:00', '2026-06-20 23:00', freq='h')   # 96 velas: 48 antes y 48 desde 2026-06-19


def _velas(index) -> pd.DataFrame:
    n = len(index)
    base = 50000 + np.arange(n, dtype=float)
    return pd.DataFrame({'DateTime': index, 'Open': base, 'High': base + 10, 'Low': base - 10, 'Close': base + 1,
                         'Tick_Volume': 100.0})


def _escribir(carpeta_h1: Path, carpeta_m1: Path, h1: pd.DataFrame, m1: pd.DataFrame, activo='BTCUSD'):
    carpeta_h1.mkdir(exist_ok=True)
    carpeta_m1.mkdir(exist_ok=True)
    h1.to_parquet(carpeta_h1 / f'{activo}.parquet')
    m1.to_parquet(carpeta_m1 / f'{activo}.parquet')


@pytest.fixture
def datos(tmp_path):
    """H1 y M1 completos: cada hora con sus 60 minutos."""
    h1 = _velas(HORAS)
    m1 = _velas(pd.date_range(HORAS[0], HORAS[-1] + pd.Timedelta('59min'), freq='min'))
    carpetas = (tmp_path / 'Data', tmp_path / 'Data_minuto')
    _escribir(*carpetas, h1, m1)
    return carpetas, h1, m1


def test_ficha_de_btcusd_calza_con_el_plan():
    f = a.ficha_de('BTCUSD')
    corte_del_plan = pd.Timestamp('2026-12-16')
    dias = (corte_del_plan - pd.Timestamp(f.inicio)).days + 1
    reservados = (corte_del_plan - pd.Timestamp(f.reservado_desde)).days + 1
    assert (dias, reservados) == (1811, 181)
    assert reservados / dias == pytest.approx(0.10, abs=0.001)


def test_ficha_de_btcusd_trae_el_a_minimo_medido_contra_ticks():
    assert a.ficha_de('BTCUSD').a_minimo == 3.0


def test_ficha_desconocida_avisa_cuales_hay():
    with pytest.raises(KeyError, match='BTCUSD'):
        a.ficha_de('XYZ')


def test_corte_y_reserva(datos):
    (h1, m1), _, _ = datos
    r = a.revisar('BTCUSD', h1, m1)
    assert r['corte'] == pd.Timestamp('2026-06-20 23:00')
    assert r['reservado_desde'] == pd.Timestamp('2026-06-19')
    assert r['ultima_aprendizaje'] == pd.Timestamp('2026-06-18 23:00')
    assert (r['velas_aprendizaje'], r['velas_reservado']) == (48, 48)
    assert r['avisos'] == []


def test_datos_nuevos_mueven_el_corte_sin_tocar_la_reserva(datos):
    (c_h1, c_m1), h1, m1 = datos
    nuevas = pd.date_range('2026-06-21 00:00', '2026-06-21 05:00', freq='h')
    nuevas_m1 = pd.date_range('2026-06-21 00:00', '2026-06-21 05:59', freq='min')
    _escribir(c_h1, c_m1, pd.concat([h1, _velas(nuevas)]), pd.concat([m1, _velas(nuevas_m1)]))
    r = a.revisar('BTCUSD', c_h1, c_m1)
    assert r['corte'] == pd.Timestamp('2026-06-21 05:00')
    assert r['reservado_desde'] == pd.Timestamp('2026-06-19') and r['velas_aprendizaje'] == 48
    assert r['velas_reservado'] == 54


def test_avisa_horas_sin_vela_en_tramos(datos):
    (c_h1, c_m1), h1, m1 = datos
    quitar = pd.DatetimeIndex(['2026-06-18 05:00', '2026-06-18 06:00', '2026-06-18 07:00', '2026-06-20 10:00'])
    _escribir(c_h1, c_m1, h1[~h1['DateTime'].isin(quitar)], m1)
    r = a.revisar('BTCUSD', c_h1, c_m1)
    assert r['horas_sin_vela'] == 4
    assert [n for _, _, n in r['tramos_sin_vela']] == [3, 1]
    assert r['tramos_sin_vela'][0][:2] == (pd.Timestamp('2026-06-18 05:00'), pd.Timestamp('2026-06-18 07:00'))
    assert len(r['avisos']) == 1 and '4 horas sin vela' in r['avisos'][0]


def test_avisa_duplicados_en_h1_y_m1(datos):
    (c_h1, c_m1), h1, m1 = datos
    _escribir(c_h1, c_m1, pd.concat([h1, h1.iloc[[10]]]), pd.concat([m1, m1.iloc[[5, 6]]]))
    r = a.revisar('BTCUSD', c_h1, c_m1)
    assert r['duplicados'] == {'h1': 1, 'm1': 2}
    assert len(r['avisos']) == 2


def test_avisa_velas_h1_sin_minutos(datos):
    (c_h1, c_m1), h1, m1 = datos
    hora = pd.Timestamp('2026-06-18 12:00')
    _escribir(c_h1, c_m1, h1, m1[m1['DateTime'].dt.floor('h') != hora])
    r = a.revisar('BTCUSD', c_h1, c_m1)
    assert r['h1_sin_minutos'] == 1
    assert len(r['avisos']) == 1 and 'sin ningún minuto' in r['avisos'][0]


def test_hora_con_minutos_incompletos_se_cuenta_pero_no_avisa(datos):
    (c_h1, c_m1), h1, m1 = datos
    hora = pd.Timestamp('2026-06-18 12:00')
    quitar = m1['DateTime'].between(hora + pd.Timedelta('10min'), hora + pd.Timedelta('14min'))
    _escribir(c_h1, c_m1, h1, m1[~quitar])
    r = a.revisar('BTCUSD', c_h1, c_m1)
    assert r['horas_m1_incompletas'] == 1 and r['h1_sin_minutos'] == 0 and r['avisos'] == []


def test_activo_por_sesion_no_revisa_vacios(datos, monkeypatch):
    (c_h1, c_m1), h1, m1 = datos
    _escribir(c_h1, c_m1, h1.iloc[::2], m1, activo='TSLA')
    monkeypatch.setitem(a.FICHAS, 'TSLA', dataclasses.replace(a.FICHAS['BTCUSD'], activo='TSLA', opera='sesion'))
    r = a.revisar('TSLA', c_h1, c_m1)
    assert r['revisa_vacios'] is False and r['horas_sin_vela'] == 0 and r['avisos'] == []


def test_huella_igual_con_los_mismos_datos_aunque_cambie_el_orden(datos):
    (c_h1, c_m1), h1, m1 = datos
    antes = a.huella_datos('BTCUSD', c_h1, c_m1)
    _escribir(c_h1, c_m1, h1.sample(frac=1, random_state=0), m1.sample(frac=1, random_state=0))
    assert a.huella_datos('BTCUSD', c_h1, c_m1) == antes
    assert antes['corte'] == '2026-06-20 23:00:00'


def test_huella_datos_nuevos_mueven_el_total_no_el_aprendizaje(datos):
    (c_h1, c_m1), h1, m1 = datos
    antes = a.huella_datos('BTCUSD', c_h1, c_m1)
    nuevas = pd.date_range('2026-06-21 00:00', '2026-06-21 05:00', freq='h')
    nuevas_m1 = pd.date_range('2026-06-21 00:00', '2026-06-21 05:59', freq='min')
    _escribir(c_h1, c_m1, pd.concat([h1, _velas(nuevas)]), pd.concat([m1, _velas(nuevas_m1)]))
    despues = a.huella_datos('BTCUSD', c_h1, c_m1)
    for tabla in ('h1', 'm1'):
        assert despues[tabla]['aprendizaje'] == antes[tabla]['aprendizaje']
        assert despues[tabla]['total'] != antes[tabla]['total']
    assert despues['corte'] == '2026-06-21 05:00:00'


def test_huella_un_cambio_en_el_aprendizaje_mueve_las_dos(datos):
    (c_h1, c_m1), h1, m1 = datos
    antes = a.huella_datos('BTCUSD', c_h1, c_m1)
    h1_nuevo = h1.copy()
    h1_nuevo.loc[3, 'Close'] += 0.5     # 2026-06-17 03:00, antes del tramo reservado
    _escribir(c_h1, c_m1, h1_nuevo, m1)
    despues = a.huella_datos('BTCUSD', c_h1, c_m1)
    assert despues['h1']['aprendizaje'] != antes['h1']['aprendizaje'] and despues['h1']['total'] != antes['h1']['total']
    assert despues['m1'] == antes['m1']


def test_main_sin_datos_o_sin_ficha_sale_con_error(capsys):
    assert a.main(['revisar', 'XYZ']) == 1
    assert 'no tiene ficha' in capsys.readouterr().err


def test_main_revisar_imprime_corte_y_reserva(datos, monkeypatch, capsys):
    (c_h1, c_m1), _, _ = datos
    original = a.revisar
    monkeypatch.setattr(a, 'revisar', lambda activo: original(activo, c_h1, c_m1))
    assert a.main(['revisar', 'BTCUSD']) == 0
    salida = capsys.readouterr().out
    assert '2026-06-20 23:00:00' in salida and 'reservado desde 2026-06-19' in salida and 'Sin avisos.' in salida
