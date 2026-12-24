"""
Fichas y revisión de datos de X5 v5 (scripts/X5V5_activos.py): corte, avisos y huella de los datos. Sin tramo apartado (`[X5V5-R1]`).

    conda run -n revenAI python -m pytest tests -q
"""

import dataclasses
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5V5_activos as a  # noqa: E402

HORAS = pd.date_range('2026-06-17 00:00', '2026-06-20 23:00', freq='h')   # 96 velas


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


def test_la_ficha_ya_no_trae_un_tramo_reservado():
    assert 'reservado_desde' not in {c.name for c in dataclasses.fields(a.Ficha)}
    assert a.ficha_de('BTCUSD').inicio == '2022-01-01'


def test_ficha_de_btcusd_trae_el_a_minimo_medido_contra_ticks():
    assert a.ficha_de('BTCUSD').a_minimo == 3.0


def test_ficha_desconocida_avisa_cuales_hay():
    with pytest.raises(KeyError, match='BTCUSD'):
        a.ficha_de('XYZ')


def test_corte_y_velas(datos):
    (h1, m1), _, _ = datos
    r = a.revisar('BTCUSD', h1, m1)
    assert r['corte'] == pd.Timestamp('2026-06-20 23:00')
    assert r['velas'] == 96
    assert 'reservado_desde' not in r and 'velas_reservado' not in r
    assert r['avisos'] == []


def test_datos_nuevos_mueven_el_corte(datos):
    (c_h1, c_m1), h1, m1 = datos
    nuevas = pd.date_range('2026-06-21 00:00', '2026-06-21 05:00', freq='h')
    nuevas_m1 = pd.date_range('2026-06-21 00:00', '2026-06-21 05:59', freq='min')
    _escribir(c_h1, c_m1, pd.concat([h1, _velas(nuevas)]), pd.concat([m1, _velas(nuevas_m1)]))
    r = a.revisar('BTCUSD', c_h1, c_m1)
    assert r['corte'] == pd.Timestamp('2026-06-21 05:00')
    assert r['velas'] == 102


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


def test_activo_por_sesion_avisa_de_las_velas_fuera_de_la_sesion_regular(datos, monkeypatch):
    """HORAS son 24 velas por día en UTC, en verano: la sesión regular de Nueva York es de las 13:00 a las 19:00, 7 por día."""
    (c_h1, c_m1), h1, m1 = datos
    _escribir(c_h1, c_m1, h1, m1, activo='TSLA')
    monkeypatch.setitem(a.FICHAS, 'TSLA', dataclasses.replace(a.FICHAS['BTCUSD'], activo='TSLA', opera='sesion',
                                                              sesion=dict(a.SESION_USA)))
    r = a.revisar('TSLA', c_h1, c_m1)
    assert len(r['avisos']) == 1
    assert r['avisos'][0].startswith(f'{4 * 17} velas H1 fuera de la sesión regular (desde 2026-06-17)')
    assert 'no coloca ni llena OE' in r['avisos'][0]


def test_huella_igual_con_los_mismos_datos_aunque_cambie_el_orden(datos):
    (c_h1, c_m1), h1, m1 = datos
    antes = a.huella_datos('BTCUSD', c_h1, c_m1)
    _escribir(c_h1, c_m1, h1.sample(frac=1, random_state=0), m1.sample(frac=1, random_state=0))
    assert a.huella_datos('BTCUSD', c_h1, c_m1) == antes
    assert antes['corte'] == '2026-06-20 23:00:00'


def test_huella_datos_nuevos_mueven_el_total(datos):
    (c_h1, c_m1), h1, m1 = datos
    antes = a.huella_datos('BTCUSD', c_h1, c_m1)
    nuevas = pd.date_range('2026-06-21 00:00', '2026-06-21 05:00', freq='h')
    nuevas_m1 = pd.date_range('2026-06-21 00:00', '2026-06-21 05:59', freq='min')
    _escribir(c_h1, c_m1, pd.concat([h1, _velas(nuevas)]), pd.concat([m1, _velas(nuevas_m1)]))
    despues = a.huella_datos('BTCUSD', c_h1, c_m1)
    for tabla in ('h1', 'm1'):
        assert set(despues[tabla]) == {'filas', 'desde', 'hasta', 'total'}
        assert despues[tabla]['total'] != antes[tabla]['total']
    assert despues['corte'] == '2026-06-21 05:00:00'


def test_huella_un_cambio_en_una_vela_vieja_mueve_la_total_de_h1_y_no_la_de_m1(datos):
    (c_h1, c_m1), h1, m1 = datos
    antes = a.huella_datos('BTCUSD', c_h1, c_m1)
    h1_nuevo = h1.copy()
    h1_nuevo.loc[3, 'Close'] += 0.5     # 2026-06-17 03:00
    _escribir(c_h1, c_m1, h1_nuevo, m1)
    despues = a.huella_datos('BTCUSD', c_h1, c_m1)
    assert despues['h1']['total'] != antes['h1']['total']
    assert despues['m1'] == antes['m1']


def test_main_sin_datos_o_sin_ficha_sale_con_error(capsys):
    assert a.main(['revisar', 'XYZ']) == 1
    assert 'no tiene ficha' in capsys.readouterr().err


def test_main_revisar_imprime_el_corte_y_las_velas(datos, monkeypatch, capsys):
    (c_h1, c_m1), _, _ = datos
    original = a.revisar
    monkeypatch.setattr(a, 'revisar', lambda activo: original(activo, c_h1, c_m1))
    assert a.main(['revisar', 'BTCUSD']) == 0
    salida = capsys.readouterr().out
    assert '2026-06-20 23:00:00' in salida and '96 velas H1 de principio a fin' in salida and 'reservado' not in salida and 'Sin avisos.' in salida


# ─── [X5V5-F1] Alta de un activo ─────────────────────────────────────────────

import json  # noqa: E402

import config as gc  # noqa: E402
import X5V5_hipotesis as hip  # noqa: E402
import X5V5_memoria as memoria  # noqa: E402

H1_ALTA = pd.date_range('2025-06-02 00:00', '2026-06-20 23:00', freq='h')   # 384 días
M1_ALTA = pd.date_range('2026-05-01 00:00', '2026-06-20 23:59', freq='min')


@pytest.fixture
def mundo(tmp_path, monkeypatch):
    """Datos de BTCUSD y ETHUSD y carpetas de ficha, hipótesis y memoria propias de la prueba."""
    h1, m1 = tmp_path / 'Data', tmp_path / 'Data_minuto'
    for activo, base in (('BTCUSD', 50000.0), ('ETHUSD', 3000.0)):
        _escribir(h1, m1, _velas(H1_ALTA).assign(Open=lambda d: d['Open'] * base / 50000, High=lambda d: d['High'] * base / 50000,
                                                  Low=lambda d: d['Low'] * base / 50000, Close=lambda d: d['Close'] * base / 50000),
                  _velas(M1_ALTA).assign(Open=lambda d: d['Open'] * base / 50000, High=lambda d: d['High'] * base / 50000,
                                         Low=lambda d: d['Low'] * base / 50000, Close=lambda d: d['Close'] * base / 50000), activo)
    monkeypatch.setattr(gc, 'CARPETA_X5_V5_FICHAS', tmp_path / 'fichas')
    monkeypatch.setattr(gc, 'CARPETA_DATA_TICKS', tmp_path / 'ticks')

    class Mundo:
        pass

    m = Mundo()
    m.h1, m.m1, m.hipotesis, m.destino = h1, m1, tmp_path / 'hipotesis', tmp_path / 'v5'
    m.ticks = tmp_path / 'ticks'
    alta_real = a.alta
    m.alta = lambda activo='ETHUSD': alta_real(activo, m.h1, m.m1, m.destino, m.hipotesis)
    return m


def test_alta_deja_ficha_h000_y_memoria_y_la_ficha_se_lee_de_vuelta(mundo):
    r = mundo.alta()
    assert r['ruta_ficha'].exists() and r['h0'].exists() and r['memoria'].exists()
    f = a.ficha_de('ETHUSD')
    assert f == r['ficha'] and f.propuesta and f.opera == '24/7'
    assert f.rangos['A_RANGO'] == (0.45, 9.0)
    assert isinstance(f.promedios_criterio, tuple) and a.ficha_de('BTCUSD') is a.FICHAS['BTCUSD']
    assert 'ETHUSD' in a.fichas_conocidas()
    assert memoria.abrir('ETHUSD', mundo.destino)['activo'] == 'ETHUSD'


def test_h000_del_alta_es_la_receta_de_la_demo_y_pasa_la_revision(mundo):
    mundo.alta()
    assert hip.revisar('ETHUSD', 'H000', mundo.hipotesis) == []
    d = hip.cargar('ETHUSD', 'H000', mundo.hipotesis).declaracion
    assert d['nivel_riesgo'] == gc.NIVEL_RIESGO_ACTIVO['ETHUSD']
    inicial = {k: v['inicial'] for k, v in d['reglas'].items() if k != 'd'}
    assert inicial == {'n': gc.n_sizes_ejecucion['ETHUSD'], 'a': gc.A['ETHUSD'], 'factor_b': gc.B['ETHUSD'] / gc.A['ETHUSD'],
                       'perdida_max': gc.PERDIDA_MAX['ETHUSD'], 'delta_h': 24.0}


def test_si_la_demo_queda_fuera_del_rango_propuesto_el_rango_la_incluye_y_lo_dice(mundo):
    f = mundo.alta()['ficha']
    # La pérdida máxima de la demo de ETHUSD (200) pasa el 190 de `POR_ACTIVO`.
    assert f.rangos['PERDIDA_MAX_RANGO'] == (70.0, float(gc.PERDIDA_MAX['ETHUSD']))
    assert 'Se amplió' in f.notas['rangos'] and 'pérdida máxima (demo 200)' in f.notas['rangos']


def test_los_limites_de_la_hipotesis_son_pisos_y_el_nivel_de_riesgo_parte_del_de_la_ficha(mundo):
    mundo.alta()
    lim = hip.limites_de('ETHUSD')
    assert lim.a == (1.35, float('inf')) and lim.perdida_max == (1.0, float('inf')) and lim.nivel_riesgo == 0
    assert hip.limites_de('BTCUSD').perdida_max == (1.0, float('inf'))


def test_la_ficha_propuesta_dice_de_donde_sale_cada_numero(mundo):
    f = mundo.alta()['ficha']
    for clave in ('rangos', 'ticks_desde', 'a_minimo', 'spread_compra_usd', 'nivel_riesgo', 'pesos'):
        assert f.notas[clave]
    assert f.ticks_desde == '' and 'Sin ticks' in f.notas['ticks_desde']
    assert f.a_minimo == pytest.approx(3.0 * 0.45) and f.spread_compra_usd == pytest.approx(4.48 * 0.45, abs=0.01)
    assert (f.peso_valor, f.peso_caida, f.peso_error) == (a.FICHAS['BTCUSD'].peso_valor, a.FICHAS['BTCUSD'].peso_caida,
                                                           a.FICHAS['BTCUSD'].peso_error)
    assert f.notas['periodo'] and f.inicio == '2025-06-02'   # el de sus datos, no el de BTCUSD


def test_alta_no_pisa_una_ficha_existente(mundo):
    mundo.alta()
    antes = a.ruta_ficha('ETHUSD').read_text(encoding='utf-8')
    with pytest.raises(FileExistsError, match='ya tiene ficha'):
        mundo.alta()
    with pytest.raises(FileExistsError, match='ya tiene ficha'):
        mundo.alta('BTCUSD')
    assert a.ruta_ficha('ETHUSD').read_text(encoding='utf-8') == antes


def test_si_algo_falla_no_queda_ni_la_ficha_ni_h000_ni_la_memoria(mundo, monkeypatch):
    monkeypatch.setattr(hip, 'revisar', lambda *args, **kw: ['algo no calza'])
    with pytest.raises(hip.HipotesisInvalida, match='algo no calza'):
        mundo.alta()
    assert not a.ruta_ficha('ETHUSD').exists() and not hip.ruta_de('ETHUSD', 'H000', mundo.hipotesis).exists()
    assert not memoria.ruta_de('ETHUSD', mundo.destino).exists()
    with pytest.raises(KeyError):
        a.ficha_de('ETHUSD')


def test_un_activo_sin_datos_o_sin_config_falla_sin_escribir_nada(mundo):
    (mundo.m1 / 'ETHUSD.parquet').unlink()
    with pytest.raises(FileNotFoundError):
        mundo.alta()
    with pytest.raises(KeyError, match='config.py'):
        mundo.alta('ZZZUSD')
    assert not a.ruta_ficha('ETHUSD').exists() and not (mundo.hipotesis / 'ETHUSD').exists()


def test_alta_no_toca_nada_de_btcusd(mundo):
    (mundo.hipotesis / 'BTCUSD').mkdir(parents=True)
    (mundo.hipotesis / 'BTCUSD' / 'H000.py').write_text('# de BTCUSD\n', encoding='utf-8')
    memoria.abrir('BTCUSD', mundo.destino)
    antes = {p: p.read_bytes() for p in list(mundo.hipotesis.glob('BTCUSD/*')) + list(mundo.destino.glob('BTCUSD/*'))}
    mundo.alta()
    assert antes == {p: p.read_bytes() for p in antes}


def test_sin_ficha_en_la_lista_el_error_dice_como_crearla():
    with pytest.raises(KeyError, match='alta XYZ'):
        a.ficha_de('XYZ')


def test_main_alta_imprime_la_ficha_y_el_siguiente_paso(mundo, monkeypatch, capsys):
    monkeypatch.setattr(a, 'alta', lambda activo: mundo.alta(activo))
    assert a.main(['alta', 'ETHUSD']) == 0
    salida = capsys.readouterr().out
    assert 'ETHUSD: dado de alta' in salida and 'X5V5_iteracion.py --activo ETHUSD' in salida
    assert a.main(['alta', 'ETHUSD']) == 1
    assert 'ya tiene ficha' in capsys.readouterr().err


def test_main_alta_con_la_revision_de_h000_fallando_sale_con_error_y_codigo_1(mundo, monkeypatch, capsys):
    monkeypatch.setattr(hip, 'revisar', lambda *args, **kw: ['algo no calza'])
    monkeypatch.setattr(a, 'alta', lambda activo: mundo.alta(activo))
    assert a.main(['alta', 'ETHUSD']) == 1
    err = capsys.readouterr().err
    assert err.startswith('Error:') and 'algo no calza' in err


_DATOS_REALES = Path(__file__).parent.parent / 'Data' / 'ETHUSD.parquet'


@pytest.mark.skipif(not (_DATOS_REALES.exists() and (_DATOS_REALES.parent.parent / 'Data_minuto' / 'ETHUSD.parquet').exists()),
                    reason='sin los datos reales de ETHUSD en este equipo')
def test_la_escala_desde_btcusd_reproduce_los_rangos_de_eth_de_f4a(monkeypatch):
    """Sin `POR_ACTIVO`, lo medido en los datos cae a menos de 15 % de lo que se propuso a mano en `[X5V4-F4a]`."""
    import X5_sampleo_config as muestreo
    propuesto = muestreo.POR_ACTIVO['ETHUSD']
    monkeypatch.setattr(muestreo, 'POR_ACTIVO', {})
    f = a.proponer('ETHUSD')
    for clave in ('A_RANGO', 'PERDIDA_MAX_RANGO'):
        for medido, a_mano in zip(f.rangos[clave], propuesto[clave]):
            assert medido == pytest.approx(a_mano, rel=0.15), clave
    assert 'Escalados desde BTCUSD' in f.notas['rangos']


# ─── [X5V5-F1b] Deshacer del alta y aviso de ficha propuesta ───────────────────────

def _falla_la_revision(monkeypatch):
    monkeypatch.setattr(hip, 'revisar', lambda *args, **kw: ['algo no calza'])


def test_un_alta_fallida_no_deja_las_carpetas_que_creo(mundo, monkeypatch):
    _falla_la_revision(monkeypatch)
    assert not (mundo.hipotesis / 'ETHUSD').exists() and not a.ruta_ficha('ETHUSD').parent.exists()
    with pytest.raises(hip.HipotesisInvalida):
        mundo.alta()
    assert not (mundo.hipotesis / 'ETHUSD').exists() and not a.ruta_ficha('ETHUSD').parent.exists()


def test_un_alta_fallida_no_borra_las_carpetas_que_ya_existian(mundo, monkeypatch):
    _falla_la_revision(monkeypatch)
    carpeta_h0, carpeta_ficha = mundo.hipotesis / 'ETHUSD', a.ruta_ficha('ETHUSD').parent
    carpeta_h0.mkdir(parents=True)
    carpeta_ficha.mkdir(parents=True)
    with pytest.raises(hip.HipotesisInvalida):
        mundo.alta()
    assert carpeta_h0.is_dir() and carpeta_ficha.is_dir()
    assert not a.ruta_ficha('ETHUSD').exists() and not (carpeta_h0 / 'H000.py').exists()


def test_si_falla_la_escritura_de_la_ficha_no_queda_la_carpeta_nueva(mundo, monkeypatch):
    escribir = Path.write_text

    def falla(self, *args, **kw):
        if self.name == 'ETHUSD.json':
            raise OSError('disco lleno')
        return escribir(self, *args, **kw)

    monkeypatch.setattr(Path, 'write_text', falla)
    with pytest.raises(OSError, match='disco lleno'):
        mundo.alta()
    assert not a.ruta_ficha('ETHUSD').parent.exists() and not (mundo.hipotesis / 'ETHUSD').exists()


def test_el_deshacer_no_tapa_el_error_original_si_una_carpeta_nueva_no_queda_vacia(mundo, monkeypatch):
    def revisar_y_ensuciar(*args, **kw):
        (mundo.hipotesis / 'ETHUSD' / 'ajeno.txt').write_text('de otro', encoding='utf-8')
        return ['algo no calza']

    monkeypatch.setattr(hip, 'revisar', revisar_y_ensuciar)
    with pytest.raises(hip.HipotesisInvalida, match='algo no calza'):
        mundo.alta()
    assert (mundo.hipotesis / 'ETHUSD' / 'ajeno.txt').exists()
    assert not a.ruta_ficha('ETHUSD').exists() and not (mundo.hipotesis / 'ETHUSD' / 'H000.py').exists()


def test_revisar_avisa_de_la_ficha_propuesta_y_btcusd_no(mundo, capsys):
    mundo.alta()
    propuesta, base = a.revisar('ETHUSD', mundo.h1, mundo.m1), a.revisar('BTCUSD', mundo.h1, mundo.m1)
    assert propuesta['propuesta'] is True and base['propuesta'] is False
    a.imprimir_revision(propuesta)
    assert 'ficha propuesta, pendiente de revisión de Mauricio' in capsys.readouterr().out
    a.imprimir_revision(base)
    assert 'ficha propuesta' not in capsys.readouterr().out


def test_alta_no_pisa_una_h000_existente_aunque_no_haya_ficha(mundo):
    h0 = hip.ruta_de('ETHUSD', 'H000', mundo.hipotesis)
    h0.parent.mkdir(parents=True)
    h0.write_text('# escrita a mano\n', encoding='utf-8')
    with pytest.raises(FileExistsError, match='ya existe'):
        mundo.alta()
    assert h0.read_text(encoding='utf-8') == '# escrita a mano\n'
    assert not a.ruta_ficha('ETHUSD').exists() and not a.ruta_ficha('ETHUSD').parent.exists()


def test_con_ticks_la_ficha_toma_el_primer_dia_de_ticks(mundo):
    mundo.ticks.mkdir()
    ticks = pd.DataFrame({'DateTime': pd.date_range('2026-03-05 10:00', periods=5, freq='min'), 'Bid': 3000.0, 'Ask': 3000.2})
    ticks.to_parquet(mundo.ticks / 'ETHUSD.parquet')
    f = mundo.alta()['ficha']
    assert f.ticks_desde == '2026-03-05' and f.notas['ticks_desde'] == 'Primer día con ticks.'
    assert 'fecha del primer tick' not in f.notas['a_minimo']   # la fecha ya está: no hay nada que pedir


def test_sin_ticks_la_nota_dice_que_hay_que_poner_la_fecha_en_la_ficha(mundo):
    f = mundo.alta()['ficha']
    assert f.ticks_desde == '' and 'poner en esta ficha la fecha del primer tick' in f.notas['ticks_desde']
    assert 'después de poner en la ficha la fecha del primer tick' in f.notas['a_minimo']


def test_si_la_a_de_la_demo_pasa_el_rango_propuesto_el_rango_la_incluye(mundo, monkeypatch):
    monkeypatch.setitem(gc.A, 'ETHUSD', 12.0)
    monkeypatch.setitem(gc.B, 'ETHUSD', 6.0)   # B/A sigue en 0,5
    f = mundo.alta()['ficha']
    assert f.rangos['A_RANGO'] == (0.45, 12.0) and 'A (demo 12)' in f.notas['rangos']


def test_sin_rangos_propios_se_escalan_desde_btcusd_y_dicen_de_donde_salen(mundo, monkeypatch):
    import X5_sampleo_config as muestreo
    monkeypatch.setattr(muestreo, 'POR_ACTIVO', {})
    f = a.proponer('ETHUSD', mundo.h1, mundo.m1)
    assert f.opera == '24/7' and f.notas['rangos'].startswith('Escalados desde BTCUSD')
    assert 'revisar a mano' not in f.notas['rangos']
    for clave in ('A_RANGO', 'PERDIDA_MAX_RANGO'):
        assert 0 < f.rangos[clave][0] <= f.rangos[clave][1]


def test_la_escala_multiplica_el_lote_por_el_rango_en_a_y_el_lote_por_la_volatilidad_en_la_perdida_maxima(mundo, monkeypatch):
    """Con razones conocidas (ETHUSD / BTCUSD): lote 0,4, rango 1,2 y volatilidad 1,5, sobre los rangos de BTCUSD
    A (1,0 a 20,0) y pérdida máxima (150 a 400).
      A:  0,4 × 1,2 = 0,48 -> 1,0 × 0,48 = 0,48 (paso 0,05: 0,5) y 20,0 × 0,48 = 9,6 (paso 0,5: 9,5).
      PM: 0,4 × 1,5 = 0,6  -> 150 × 0,6 = 90 y 400 × 0,6 = 240 (paso 5).
    Los mutantes caen en otros pasos: lote / rango da (0,35, 6,5), lote / vol da (40, 105), sin lote da A (1,2, 24,0) y
    pérdida máxima (225, 600)."""
    import X5_sampleo_config as muestreo
    monkeypatch.setattr(muestreo, 'POR_ACTIVO', {})   # sin esto ETHUSD toma sus rangos de `POR_ACTIVO` y no la fórmula
    medidas = {'BTCUSD': {'lote': 1000.0, 'vol': 0.01, 'rango': 0.001, 'finde': 0.3},
               'ETHUSD': {'lote': 400.0, 'vol': 0.015, 'rango': 0.0012, 'finde': 0.3}}
    monkeypatch.setattr(a, '_medidas', lambda activo, *args, **kw: medidas[activo])
    monkeypatch.setitem(gc.A, 'ETHUSD', 3.0)               # dentro de los rangos: la demo no los ensancha
    monkeypatch.setitem(gc.PERDIDA_MAX, 'ETHUSD', 150.0)
    f = a.proponer('ETHUSD', mundo.h1, mundo.m1)
    assert f.rangos['A_RANGO'] == (0.5, 9.5) and f.rangos['PERDIDA_MAX_RANGO'] == (90.0, 240.0)
    assert 'Se amplió' not in f.notas['rangos']
    assert 'valor del lote (0.40)' in f.notas['rangos'] and 'rango por minuto (1.20)' in f.notas['rangos']
    assert 'volatilidad por hora (1.50)' in f.notas['rangos']


def test_un_activo_por_sesion_trae_el_horario_de_la_sesion_regular_en_la_ficha_y_se_lee_de_vuelta(mundo, monkeypatch):
    monkeypatch.setattr(a, 'UMBRAL_FINDE', 2.0)   # ninguna parte de las velas pasa de 1: se toma como activo por sesión
    f = mundo.alta()['ficha']
    assert f.opera == 'sesion' and f.sesion == a.SESION_USA and 'Nueva York' in f.notas['sesion']
    assert a.ficha_de('ETHUSD').sesion == a.SESION_USA and a.ficha_de('ETHUSD').sesion is not a.SESION_USA


def test_un_activo_24_7_no_trae_horario_de_sesion(mundo):
    f = mundo.alta()['ficha']
    assert f.opera == '24/7' and f.sesion is None and 'sesion' not in f.notas


def test_una_ficha_guardada_antes_de_f2_se_lee_sin_horario(mundo):
    """Las fichas en JSON de antes (ETHUSD) no traen `sesion`: se leen igual."""
    mundo.alta()
    ruta = a.ruta_ficha('ETHUSD')
    datos = json.loads(ruta.read_text(encoding='utf-8'))
    datos.pop('sesion')
    ruta.write_text(json.dumps(datos), encoding='utf-8')
    assert a.ficha_de('ETHUSD').sesion is None


def test_un_activo_por_sesion_con_rangos_escalados_pide_revisarlos_a_mano(mundo, monkeypatch):
    import X5_sampleo_config as muestreo
    monkeypatch.setattr(muestreo, 'POR_ACTIVO', {})
    monkeypatch.setattr(a, 'UMBRAL_FINDE', 2.0)   # ninguna parte de las velas pasa de 1: se toma como activo por sesión
    f = a.proponer('ETHUSD', mundo.h1, mundo.m1)
    assert f.opera == 'sesion' and 'revisar a mano' in f.notas['rangos']


def test_si_no_se_puede_borrar_la_ficha_el_deshacer_sigue_y_no_tapa_el_error_original(mundo, monkeypatch):
    _falla_la_revision(monkeypatch)
    unlink = Path.unlink

    def sin_permiso(self, *args, **kw):
        if self.name == 'ETHUSD.json':
            raise PermissionError('sin permiso')
        return unlink(self, *args, **kw)

    monkeypatch.setattr(Path, 'unlink', sin_permiso)
    with pytest.raises(hip.HipotesisInvalida, match='algo no calza'):
        mundo.alta()
    assert not (mundo.hipotesis / 'ETHUSD').exists()   # H000 y su carpeta se borraron pese al fallo anterior


# ─── [X5V5-F3] Primera fecha de cada activo; [X5V5-R1] sin tramo apartado ────────────────────────

def _h1_desde(carpeta: Path, activo: str, desde: str, hasta: str):
    carpeta.mkdir(exist_ok=True)
    _velas(pd.date_range(desde, hasta, freq='h')).to_parquet(carpeta / f'{activo}.parquet')


def test_cada_activo_parte_de_su_propia_primera_vela(tmp_path):
    """TSLA parte el primer día hábil del 2022; ANT, el 2026-11-17: cada activo es independiente."""
    _h1_desde(tmp_path, 'TSLA', '2022-01-03 14:00', '2026-12-22 14:00')
    _h1_desde(tmp_path, 'ANT', '2026-11-17 15:00', '2026-12-22 14:00')
    assert a.inicio_de('TSLA', tmp_path) == '2022-01-03'
    assert a.inicio_de('ANT', tmp_path) == '2026-11-17'


def test_el_alta_deja_el_inicio_del_activo_medido_en_sus_datos_y_lo_dice(mundo):
    """Los datos de la prueba parten el 2025-06-02 y llegan al 2026-06-20: se prueba de principio a fin."""
    f = mundo.alta()['ficha']
    assert f.inicio == '2025-06-02'
    assert 'De principio a fin' in f.notas['periodo'] and '2025-06-02' in f.notas['periodo']
    assert 'reserv' not in f.notas['periodo'].replace('sin tramo apartado', '')


def test_las_medidas_de_la_ficha_cuentan_las_velas_hasta_la_ultima(datos):
    (c_h1, c_m1), h1, m1 = datos
    base = a.FICHAS['BTCUSD']
    antes = a._medidas('BTCUSD', base, c_h1, c_m1)
    h1_nuevo = h1.copy()
    h1_nuevo.loc[h1_nuevo.index[-60:], 'Close'] *= 3     # el tramo final de la historia
    _escribir(c_h1, c_m1, h1_nuevo, m1)
    assert a._medidas('BTCUSD', base, c_h1, c_m1)['lote'] > antes['lote']


def test_cada_activo_con_ficha_guardada_tiene_sus_propios_pesos_y_sin_semillas_w3_no_pesa():
    # `[X5V5-R1]` y `[X5V5-F17]`: `w_i = α_i / promedio(F_i)` de cada activo, no los de BTCUSD. Sin semillas no hay F3 y `w3` queda en 1.
    btc = a.FICHAS['BTCUSD']
    for activo in ('ETHUSD', 'AMZN', 'ANT', 'GOOGL', 'MSFT', 'NVDA', 'TSLA'):
        f = a.ficha_de(activo)
        assert (f.peso_valor, f.peso_caida) != (btc.peso_valor, btc.peso_caida)
        assert f.peso_valor == pytest.approx(f.alphas[0] / f.promedios_criterio[0])
        assert f.peso_caida == pytest.approx(f.alphas[1] / f.promedios_criterio[1])
        if activo == 'ETHUSD':
            assert f.peso_error == pytest.approx(f.alphas[2] / f.promedios_criterio[2])
        else:
            assert len(f.promedios_criterio) == 2 and f.peso_error == 1.0
