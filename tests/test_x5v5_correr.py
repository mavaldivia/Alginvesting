"""
[X5V5-B2] Correr una hipótesis y guardar todo (scripts/X5V5_correr.py).

Pruebas, en orden: qué queda guardado y que calza con el motor; sin tramo apartado (`[X5V5-R1]`); PA2
(dos corridas iguales dan archivos iguales, los datos futuros no cambian lo pasado, una corrida cortada a la mitad no
queda como buena); los errores técnicos quedan separados; y el sello y los parámetros de partida.

    conda run -n revenAI python -m pytest tests -q
"""

import copy
import dataclasses
import json
import subprocess
import sys
import textwrap
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X4_v4_recolector as r  # noqa: E402
import X5V5_correr as c  # noqa: E402
import X5V5_hipotesis as h  # noqa: E402
import config as gc  # noqa: E402
import X5V5_activos as a  # noqa: E402
import X5V5_metricas as mt  # noqa: E402
import X5V5_motor as m  # noqa: E402
import X5V5_sesion as sesion  # noqa: E402
from test_x5v5_hipotesis import DECLARACION, escribir  # noqa: E402

INICIO = pd.Timestamp('2026-06-10')
HORAS = 21 * 24                          # 10 al 30 de junio
N = 40

# Grilla de N niveles entre el mínimo y el máximo vistos, cada vez que el reloj lo permite.
POLITICA = '''
import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e):
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(HIPOTESIS['reglas']['n']['inicial'], e.minimo, e.maximo, oa=e.niveles_oa).niveles)
'''


def declaracion(**cambios) -> dict:
    d = copy.deepcopy(DECLARACION)
    d['reglas']['n'] = {'regla': 'Siempre 40 niveles', 'inicial': N, 'rango': (N, N)}
    d['reglas']['delta_h'] = {'regla': 'Cada 12 horas', 'inicial': 12.0, 'rango': (12.0, 12.0)}
    d['reglas'].update(cambios)
    return d


def velas(horas=HORAS, semilla=1, desde=INICIO) -> pd.DataFrame:
    """Un paseo al azar con oscilaciones suficientes para que haya compras y cierres."""
    rng = np.random.default_rng(semilla)
    cierre = 60000 + np.cumsum(rng.normal(0, 90, horas)) + 600 * np.sin(np.arange(horas) / 9)
    apertura = np.concatenate([[60000.0], cierre[:-1]])
    rango = rng.uniform(60, 260, horas)
    df = pd.DataFrame({'Open': apertura, 'Close': cierre,
                       'High': np.maximum(apertura, cierre) + rango, 'Low': np.minimum(apertura, cierre) - rango},
                      index=pd.date_range(desde, periods=horas, freq='h', name='DateTime'))
    return df[['Open', 'High', 'Low', 'Close']]


HUELLA = {'activo': 'BTCUSD', 'corte': 'sintetico', 'h1': {'total': 'x'}, 'm1': {'total': 'y'}}


@pytest.fixture
def hipotesis(tmp_path):
    carpeta = tmp_path / 'hipotesis'
    (carpeta / 'BTCUSD').mkdir(parents=True)
    escribir(carpeta, declaracion=declaracion(), politica=POLITICA)
    return carpeta


def correr(hipotesis, destino, datos=None, id_='H000'):
    datos = (velas(), None, None) if datos is None else datos
    return c.correr('BTCUSD', id_, destino, hipotesis, datos=datos, huella=HUELLA, version='prueba')


def leer(carpeta: Path, nombre: str) -> pd.DataFrame:
    return pd.read_parquet(carpeta / f'{nombre}.parquet')


def motor_de_referencia(datos=None):
    """El mismo motor armado a mano, sin pasar por el guardado."""
    ns = {}
    exec(POLITICA, ns)
    ns['HIPOTESIS'] = declaracion()
    params = r.construir_params('BTCUSD', 3.0, 0.5, 250.0, c.tope_de(10))
    sim = c.Grabador([], params, None, h.vigilar(ns['politica'], declaracion()), None, m.Reloj(12.0))
    return sim, sim.correr(velas() if datos is None else datos)


# ─── Qué queda guardado ──────────────────────────────────────────────────────────────────────────

def test_la_carpeta_de_la_corrida_trae_todo(hipotesis, tmp_path):
    final = correr(hipotesis, tmp_path / 'salida')
    assert final == tmp_path / 'salida' / 'BTCUSD' / 'H000'
    esperados = {'corrida.json', 'ejecucion.json', 'curva.parquet', 'actualizaciones.parquet', 'eventos.parquet'}
    assert esperados <= {p.name for p in final.iterdir()}
    assert 'estado.json' in {p.name for p in final.iterdir()}
    assert not (final / 'reservado').exists()
    assert not (final.parent / '.H000.corriendo').exists()


def test_la_curva_calza_con_el_motor_y_con_la_cuenta_hecha_a_mano(hipotesis, tmp_path):
    final = correr(hipotesis, tmp_path / 'salida')
    sim, res = motor_de_referencia()
    curva = leer(final, 'curva')
    assert len(curva) == HORAS
    np.testing.assert_allclose(curva['valor'], res['curva']['valor'])
    np.testing.assert_allclose(curva['saldo'], res['curva']['balance'])
    np.testing.assert_allclose(curva['flotante'], curva['valor'] - curva['saldo'])
    np.testing.assert_array_equal(curva['n_oa'], res['curva']['n_OA'])
    maximo = np.maximum.accumulate(np.concatenate([[3000.0], curva['valor']]))[1:]
    np.testing.assert_allclose(curva['caida'], 1 - curva['valor'] / maximo)
    # exposición: OA × precio de cierre × unidades (0,01 BTC por OA)
    np.testing.assert_allclose(curva['exposicion_usd'], curva['n_oa'] * curva['precio'] * 0.01)
    assert (curva['a'] == 3.0).all() and (curva['factor_b'] == 0.5).all() and (curva['perdida_max'] == 250.0).all()
    assert curva['n_oa'].max() > 0, 'la prueba no abrió ninguna OA'


def test_la_curva_guarda_el_tope_y_el_cupo_de_oa_de_cada_hora(hipotesis, tmp_path):
    """`[X5V5-C8]`: `tope` es el de la corrida y `cupo_oa` el último que usó el motor esa hora; con él nunca hay más OA
    que cupo en las horas en que el motor decidió con la cuenta de esa hora."""
    final = correr(hipotesis, tmp_path / 'salida')
    curva = leer(final, 'curva')
    partida = json.loads((final / 'corrida.json').read_text(encoding='utf-8'))['partida']
    assert (curva['tope'] == partida['tope']).all()
    assert curva['cupo_oa'].notna().all() and (curva['cupo_oa'] >= 0).all()
    ratio = gc.LOTAJES['BTCUSD'] / gc.MIN_LOTAJES['BTCUSD']
    recalculado = np.floor(curva['tope'] * curva['valor'] / (curva['perdida_max'] * ratio))
    assert (curva['cupo_oa'].astype(float) - recalculado).abs().max() <= 2, 'el cupo guardado se aleja de la fórmula'


def test_los_eventos_son_las_compras_y_los_cierres_del_simulador(hipotesis, tmp_path):
    final = correr(hipotesis, tmp_path / 'salida')
    _, res = motor_de_referencia()
    ev = leer(final, 'eventos')
    op = res['operaciones']
    assert (ev['evento'] == 'compra').sum() == len(op)
    assert (ev['evento'] == 'cierre').sum() == op['ts_cierre'].notna().sum()
    assert (ev['evento'] == 'cierre').sum() > 0, 'la prueba no cerró ninguna OA'
    assert ev['ts'].is_monotonic_increasing
    cierres = ev[ev['evento'] == 'cierre']
    compras = ev[ev['evento'] == 'compra'].set_index('operacion')
    # la ganancia de cada cierre es (cierre - compra) × unidades y la suma es el resultado cerrado del simulador
    ganancia = (cierres['precio'].to_numpy() - compras.loc[cierres['operacion'], 'precio'].to_numpy()) * 0.01
    np.testing.assert_allclose(cierres['ganancia_usd'], ganancia)
    assert cierres['ganancia_usd'].sum() == pytest.approx(res['cerrado_usd'])
    assert set(cierres['motivo']) <= {'trailing_stop', 'perdida_max', 'cuenta_quemada'}


def test_las_actualizaciones_dicen_hora_prevista_efectiva_y_que_se_puso(hipotesis, tmp_path):
    final = correr(hipotesis, tmp_path / 'salida')
    act = leer(final, 'actualizaciones')
    sim, _ = motor_de_referencia()
    assert len(act) == len(sim.actualizaciones) > 10
    assert (act['delta_h'] == 12.0).all()
    assert ((act['ts_efectiva'] - act['ts_prevista']) >= pd.Timedelta(0)).all()
    assert (act['ts_efectiva'].diff().dropna() == pd.Timedelta(hours=12)).all()
    con_cambio = act[act['cambio']]
    assert len(con_cambio) > 0
    assert (con_cambio['niveles'].map(len) == con_cambio['n_niveles']).all()
    # cada nivel guardado es el que puso el motor
    esperado = {ts: list(v) for ts, v in sim.niveles_puestos.items()}
    for ts, niveles in zip(con_cambio['ts_efectiva'], con_cambio['niveles']):
        assert list(niveles) == esperado[ts]
    # O0 + OE + OA = niveles, y el motivo de cada O0 suma lo mismo
    assert (con_cambio['o0'] + con_cambio['oe'] + con_cambio['oa'] == con_cambio['n_niveles']).all()
    motivos = con_cambio[list(c.MOTIVOS_O0)].sum(axis=1)
    assert (motivos == con_cambio['o0']).all()
    assert (act.loc[~act['cambio'], 'niveles'].isna()).all()


def test_el_manifiesto_deja_reconstruir_la_corrida(hipotesis, tmp_path):
    final = correr(hipotesis, tmp_path / 'salida')
    corrida = json.loads((final / 'corrida.json').read_text(encoding='utf-8'))
    cargada = h.cargar('BTCUSD', 'H000', hipotesis)
    assert corrida['activo'] == 'BTCUSD' and corrida['hipotesis'] == 'H000'
    assert corrida['huella_hipotesis'] == cargada.huella == corrida['sello']['huella']
    assert corrida['declaracion']['reglas']['n']['inicial'] == N
    assert corrida['version_codigo'] == 'prueba' and corrida['datos'] == HUELLA
    assert corrida['semillas'] == {'d': None}
    assert corrida['partida'] == {'capital': 3000.0, 'a': 3.0, 'factor_b': 0.5, 'perdida_max': 250.0,
                                  'nivel_riesgo': 10, 'tope': pytest.approx(0.85), 'delta_h': 12.0}
    assert 'reservado_desde' not in corrida
    assert corrida['velas'] == {'total': HORAS, 'simuladas': HORAS, 'con_minutos': 0, 'sin_m1': corrida['velas']['sin_m1']}
    # la huella de cada archivo calza con el archivo
    assert set(corrida['archivos']) == {'curva.parquet', 'actualizaciones.parquet', 'eventos.parquet', 'estado.json'}
    for nombre, huella in corrida['archivos'].items():
        assert c._huella_archivo(final / nombre) == huella


def test_el_tope_sale_del_nivel_de_riesgo_y_es_la_recta_de_config():
    import config as gc
    assert c.tope_de(0) == 0.5 and c.tope_de(100) == 4.0 and c.tope_de(10) == pytest.approx(0.85)
    assert c.tope_de(gc.NIVEL_RIESGO) == pytest.approx(gc.TOPE_OA_FRACCION)


# ─── Sin tramo apartado ([X5V5-R1]) ──────────────────────────────────────────────────────────────

def test_la_curva_llega_de_la_primera_vela_a_la_ultima_y_no_hay_carpeta_reservado(hipotesis, tmp_path):
    final = correr(hipotesis, tmp_path / 'salida')
    curva = leer(final, 'curva')
    assert len(curva) == HORAS
    assert curva['ts'].iloc[0] == INICIO and curva['ts'].iloc[-1] == INICIO + pd.Timedelta(hours=HORAS - 1)
    assert curva['ts'].diff().dropna().eq(pd.Timedelta(hours=1)).all()
    assert not (final / 'reservado').exists()


def test_cada_tabla_trae_la_corrida_entera(hipotesis, tmp_path):
    final = correr(hipotesis, tmp_path / 'salida')
    for nombre, columna in (('curva', 'ts'), ('actualizaciones', 'ts_efectiva'), ('eventos', 'ts')):
        t = leer(final, nombre)
        assert t[columna].is_monotonic_increasing, nombre
        assert t[columna].iloc[-1] > pd.Timestamp('2026-06-19') or nombre == 'eventos', nombre
    assert tuple(c.TABLAS) == ('curva', 'actualizaciones', 'eventos')


def test_el_estado_dice_el_resultado_de_toda_la_cuenta_y_la_curva_llega_al_mismo_numero(hipotesis, tmp_path):
    """La comprobación de `[X5V5-R1]`: el valor final de la curva es los 3.000 iniciales más el resultado que cierra el simulador."""
    final = correr(hipotesis, tmp_path / 'salida')
    estado = json.loads((final / 'estado.json').read_text())
    _, res = motor_de_referencia()
    assert estado['resultado_usd'] == pytest.approx(res['resultado_usd'])
    assert estado['velas'] == HORAS
    assert leer(final, 'curva')['valor'].iloc[-1] == pytest.approx(3000.0 + estado['resultado_usd'])
    assert estado['cerrado_usd'] + estado['abierto_usd'] == pytest.approx(estado['resultado_usd'])


def test_las_metricas_de_la_corrida_son_las_de_toda_la_curva(hipotesis, tmp_path):
    final = correr(hipotesis, tmp_path / 'salida')
    m = mt.de_corrida(final)
    curva = leer(final, 'curva')
    assert m['valor_final'] == pytest.approx(float(curva['valor'].iloc[-1]))
    assert m['hasta'] == curva['ts'].iloc[-1]


def test_la_salida_dice_donde_termina_la_cuenta(hipotesis, tmp_path, capsys):
    correr(hipotesis, tmp_path / 'salida')
    salida = capsys.readouterr().out
    assert 'termina en valor' in salida and '2026-06-30 23:00' in salida and 'aprendizaje' not in salida


def quema_en(monkeypatch, vela: int):
    """El motor con la cuenta quemada en la vela número `vela` (el motor ya sabe cerrarla: `[X5V5-A2]`)."""
    class Quema(c.Grabador):
        def _anotar_cuenta(self, ts, cierre):
            super()._anotar_cuenta(ts, cierre)
            if len(self.curva) == vela and self.ts_quemado is None:
                self.ts_quemado = ts
    monkeypatch.setattr(c, 'Grabador', Quema)


def test_una_cuenta_quemada_termina_la_corrida_y_queda_en_el_manifiesto_y_en_el_estado(hipotesis, tmp_path, monkeypatch):
    quema_en(monkeypatch, 100)                                   # 2026-06-14 03:00
    final = correr(hipotesis, tmp_path / 'salida')
    corrida = json.loads((final / 'corrida.json').read_text())
    assert corrida['ts_quemado'] == str(INICIO + pd.Timedelta(hours=99))
    assert json.loads((final / 'estado.json').read_text())['ts_quemado'] == corrida['ts_quemado']
    assert corrida['velas']['simuladas'] == 100
    assert len(leer(final, 'curva')) == 100
    assert leer(final, 'curva')['n_oa'].iloc[-1] == 0
    assert not (final.parent / 'errores').exists()               # un mal resultado no es un error técnico
    assert mt.de_corrida(final)['quemada'] is True


def test_una_cuenta_quemada_tarde_tambien_cuenta(hipotesis, tmp_path, monkeypatch):
    quema_en(monkeypatch, 400)                                   # 2026-06-26 15:00
    final = correr(hipotesis, tmp_path / 'salida')
    assert json.loads((final / 'corrida.json').read_text())['ts_quemado'] == str(INICIO + pd.Timedelta(hours=399))
    assert len(leer(final, 'curva')) == 400
    assert mt.de_corrida(final)['quemada'] is True


# ─── PA2: repetible, sin futuro, sin corridas a medias ───────────────────────────────────────────

def archivos(carpeta: Path) -> dict:
    return {str(p.relative_to(carpeta)): p.read_bytes() for p in sorted(carpeta.rglob('*'))
            if p.is_file() and p.name != 'ejecucion.json'}


def test_dos_corridas_iguales_dan_archivos_iguales(hipotesis, tmp_path):
    uno = correr(hipotesis, tmp_path / 'uno')
    dos = correr(hipotesis, tmp_path / 'dos')
    a, b = archivos(uno), archivos(dos)
    assert a.keys() == b.keys() and len(a) == 5   # corrida.json, estado.json y las tres tablas
    for nombre in a:
        assert a[nombre] == b[nombre], nombre


def test_con_azar_y_semilla_fija_dan_lo_mismo_y_con_otra_semilla_no(tmp_path):
    # Con azar la hipótesis elige cuántas semillas corre (`[X5V5-B5]`): 2 para que la prueba sea corta.
    politica = '''
import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(40, e.minimo, e.maximo, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles)
'''
    resultados = {}
    for semilla in (1, 1, 2):
        carpeta = tmp_path / f'hip{semilla}{len(resultados)}'
        (carpeta / 'BTCUSD').mkdir(parents=True)
        d = declaracion(d={'regla': 'Uniforme al azar entre el mínimo y el máximo vistos', 'azar': True, 'semilla': semilla, 'semillas': 2})
        escribir(carpeta, declaracion=d, politica=politica)
        final = correr(carpeta, tmp_path / f'out{semilla}{len(resultados)}')
        assert json.loads((final / 'corrida.json').read_text())['semillas'] == {'d': semilla}
        assert list(leer(final, 'corridas')['semilla']) == [semilla, semilla + 1]
        resultados[len(resultados)] = leer(final, 'actualizaciones')['niveles'].map(lambda x: None if x is None else tuple(x))
    assert resultados[0].equals(resultados[1])
    assert not resultados[0].equals(resultados[2])


def test_cambiar_datos_futuros_no_cambia_lo_ya_decidido(hipotesis, tmp_path):
    base = velas()
    futuro = base.copy()
    cambio = base.index >= pd.Timestamp('2026-06-25')
    futuro.loc[cambio, :] = futuro.loc[cambio, :] * 1.2
    uno = correr(hipotesis, tmp_path / 'uno', datos=(base, None, None))
    dos = correr(hipotesis, tmp_path / 'dos', datos=(futuro, None, None))
    a = leer(uno, 'curva')
    b = leer(dos, 'curva')
    antes = a['ts'] < pd.Timestamp('2026-06-25')
    pd.testing.assert_frame_equal(a[antes], b[antes])
    assert not a.equals(b)


def test_una_corrida_que_ya_existe_no_se_repite(hipotesis, tmp_path, capsys):
    destino = tmp_path / 'salida'
    final = correr(hipotesis, destino)
    antes = archivos(final)
    otras = (velas(semilla=7), None, None)   # datos distintos: la corrida que existe no los toma
    assert correr(hipotesis, destino, datos=otras) == final
    assert archivos(final) == antes
    assert 'no se repite' in capsys.readouterr().out


# ─── Rehacer ([X5V5-R1]) ─────────────────────────────────────────────────────────────────────────

def test_rehacer_corre_otra_vez_con_los_datos_nuevos_y_guarda_la_anterior_aparte(hipotesis, tmp_path):
    destino = tmp_path / 'salida'
    final = correr(hipotesis, destino)
    antes = archivos(final)
    otros = (velas(semilla=7), None, None)
    nueva = c.correr('BTCUSD', 'H000', destino, hipotesis, datos=otros, huella=HUELLA, version='prueba', rehacer=True)
    assert nueva == final and archivos(final) != antes
    previas = list((final.parent / c.PREVIAS).iterdir())
    assert len(previas) == 1 and previas[0].name.startswith('H000_')
    assert {k: v for k, v in archivos(previas[0]).items()} == antes
    # la carpeta de previas no cuenta como una hipótesis ni como una corrida
    assert [p.name for p in mt.corridas('BTCUSD', destino)] == ['H000']


def test_si_rehacer_falla_la_corrida_anterior_sigue_en_su_lugar(hipotesis, tmp_path, monkeypatch):
    destino = tmp_path / 'salida'
    final = correr(hipotesis, destino)
    antes = archivos(final)
    monkeypatch.setattr(c, '_armar', lambda *args, **kw: (_ for _ in ()).throw(RuntimeError('se cayó')))
    with pytest.raises(RuntimeError, match='se cayó'):
        c.correr('BTCUSD', 'H000', destino, hipotesis, datos=(velas(), None, None), huella=HUELLA, version='prueba', rehacer=True)
    assert archivos(final) == antes
    assert not (final.parent / c.PREVIAS).exists() and not (final.parent / '.H000.corriendo').exists()


def test_una_corrida_con_la_carpeta_reservado_es_del_formato_anterior(hipotesis, tmp_path):
    final = correr(hipotesis, tmp_path / 'salida')
    assert c.en_formato_anterior(final) is False
    (final / 'reservado').mkdir()
    assert c.en_formato_anterior(final) is True


def _dos_hipotesis_del_formato_anterior(hipotesis, destino):
    escribir(hipotesis, id_='H001', declaracion={**declaracion(), 'id': 'H001', 'compara_con': 'H000'}, politica=POLITICA)
    for id_ in ('H000', 'H001'):
        final = correr(hipotesis, destino, id_=id_)
        (final / 'reservado').mkdir()


def test_rehacer_todas_rehace_las_del_formato_anterior_con_los_mismos_datos_y_deja_las_nuevas(hipotesis, tmp_path, monkeypatch):
    destino = tmp_path / 'salida'
    _dos_hipotesis_del_formato_anterior(hipotesis, destino)
    monkeypatch.setattr(c.activos, 'huella_datos', lambda activo: HUELLA)
    monkeypatch.setattr(c, '_cargar', lambda activo, inicio: (velas(semilla=3), None, None))
    monkeypatch.setattr(c.recolector, 'version_codigo', lambda: 'prueba')
    r = c.rehacer_todas('BTCUSD', destino, hipotesis)
    assert r == {'hechas': ['H000', 'H001'], 'fallas': {}}
    assert not any(c.en_formato_anterior(p) for p in mt.corridas('BTCUSD', destino))
    assert sorted(p.name.split('_')[0] for p in (destino / 'BTCUSD' / c.PREVIAS).iterdir()) == ['H000', 'H001']
    datos = [json.loads((destino / 'BTCUSD' / h / 'corrida.json').read_text())['datos'] for h in ('H000', 'H001')]
    assert datos[0] == datos[1] == HUELLA
    # una segunda vuelta no encuentra nada que rehacer
    assert c.rehacer_todas('BTCUSD', destino, hipotesis) == {'hechas': [], 'fallas': {}}


def test_rehacer_todas_sigue_con_las_demas_si_una_falla(hipotesis, tmp_path, monkeypatch):
    destino = tmp_path / 'salida'
    _dos_hipotesis_del_formato_anterior(hipotesis, destino)
    monkeypatch.setattr(c.activos, 'huella_datos', lambda activo: HUELLA)
    monkeypatch.setattr(c, '_cargar', lambda activo, inicio: (velas(semilla=3), None, None))
    monkeypatch.setattr(c.recolector, 'version_codigo', lambda: 'prueba')
    original = c._armar

    def armar(cargada, valores, datos):
        if cargada.id == 'H000':
            raise RuntimeError('H000 se cayó')
        return original(cargada, valores, datos)

    monkeypatch.setattr(c, '_armar', armar)
    r = c.rehacer_todas('BTCUSD', destino, hipotesis)
    assert r['hechas'] == ['H001'] and list(r['fallas']) == ['H000'] and 'se cayó' in r['fallas']['H000']
    assert c.en_formato_anterior(destino / 'BTCUSD' / 'H000') and not c.en_formato_anterior(destino / 'BTCUSD' / 'H001')


def test_rehacer_todas_no_toca_las_retiradas(hipotesis, tmp_path, monkeypatch):
    destino = tmp_path / 'salida'
    _dos_hipotesis_del_formato_anterior(hipotesis, destino)
    monkeypatch.setattr(mt, 'retiradas', lambda activo, destino=None: {'H001': 'mal formulada'})
    monkeypatch.setattr(c.activos, 'huella_datos', lambda activo: HUELLA)
    monkeypatch.setattr(c, '_cargar', lambda activo, inicio: (velas(semilla=3), None, None))
    monkeypatch.setattr(c.recolector, 'version_codigo', lambda: 'prueba')
    assert c.rehacer_todas('BTCUSD', destino, hipotesis)['hechas'] == ['H000']
    assert c.en_formato_anterior(destino / 'BTCUSD' / 'H001')


def test_la_linea_de_comandos_pide_hipotesis_o_rehacer_todas(capsys):
    with pytest.raises(SystemExit):
        c.main(['--activo', 'BTCUSD'])
    assert '--hipotesis' in capsys.readouterr().err


def test_matar_el_proceso_a_la_mitad_no_deja_una_corrida_buena(hipotesis, tmp_path):
    destino = tmp_path / 'salida'
    guion = tmp_path / 'matar.py'
    guion.write_text(textwrap.dedent(f'''
        import os, sys
        from pathlib import Path
        sys.path.insert(0, {str(Path(__file__).parent)!r})
        sys.path.insert(0, {str(Path(__file__).parent.parent / 'scripts')!r})
        import pandas as pd
        import X5V5_correr as c
        import X5V5_hipotesis as hip
        import X5V5_motor as m
        from test_x5v5_correr import velas, HUELLA

        hip.EXIGIR_RANGO_CORRIDAS = False      # el subproceso no hereda el parche de `conftest.py`
        hip.EXIGIR_REPARTO = False

        class Mata(c.Grabador):
            def _cerrar_hora(self, ts, *a):
                super()._cerrar_hora(ts, *a)
                if len(self.horas) == 200:
                    os._exit(9)           # como un kill: no corre ningún finally

        c.Grabador = Mata
        c.correr('BTCUSD', 'H000', Path({str(destino)!r}), Path({str(hipotesis)!r}), datos=(velas(), None, None), huella=HUELLA, version='prueba')
    '''), encoding='utf-8')
    proceso = subprocess.run([sys.executable, str(guion)])
    assert proceso.returncode == 9
    assert not (destino / 'BTCUSD' / 'H000').exists(), 'una corrida cortada quedó como buena'
    assert (destino / 'BTCUSD' / '.H000.corriendo').exists()

    final = correr(hipotesis, destino)        # la siguiente limpia lo que quedó y termina bien
    assert (final / 'corrida.json').exists() and not (destino / 'BTCUSD' / '.H000.corriendo').exists()
    assert len(leer(final, 'curva')) == HORAS


# ─── Errores técnicos aparte de los malos resultados ─────────────────────────────────────────────

def test_un_error_de_la_politica_queda_en_errores_y_no_deja_corrida(hipotesis, tmp_path):
    escribir(hipotesis, id_='H001', declaracion={**declaracion(), 'id': 'H001', 'compara_con': 'H000'},
             politica='def politica(e):\n    raise ZeroDivisionError("falla de prueba")\n')
    destino = tmp_path / 'salida'
    with pytest.raises(ZeroDivisionError):
        correr(hipotesis, destino, id_='H001')
    assert not (destino / 'BTCUSD' / 'H001').exists() and not (destino / 'BTCUSD' / '.H001.corriendo').exists()
    [ruta] = list((destino / 'BTCUSD' / 'errores').glob('H001_*.json'))
    error = json.loads(ruta.read_text(encoding='utf-8'))
    assert error['tipo'] == 'ZeroDivisionError' and 'falla de prueba' in error['mensaje']
    assert error['ts_simulado'] is None and any('politica' in linea for linea in error['traza'])


def test_salir_de_los_limites_declarados_corta_la_corrida_y_queda_como_error(hipotesis, tmp_path):
    fuera = POLITICA.replace('return Ajuste(niveles=', 'return Ajuste(a=50.0, niveles=')
    escribir(hipotesis, id_='H001', declaracion={**declaracion(), 'id': 'H001', 'compara_con': 'H000'}, politica=fuera)
    destino = tmp_path / 'salida'
    with pytest.raises(h.FueraDeLimites):
        correr(hipotesis, destino, id_='H001')
    [ruta] = list((destino / 'BTCUSD' / 'errores').glob('H001_*.json'))
    error = json.loads(ruta.read_text(encoding='utf-8'))
    assert error['tipo'] == 'FueraDeLimites' and error['ts_simulado'] is not None


def test_una_interrupcion_del_usuario_limpia_y_no_es_un_error(hipotesis, tmp_path):
    escribir(hipotesis, id_='H001', declaracion={**declaracion(), 'id': 'H001', 'compara_con': 'H000'},
             politica='def politica(e):\n    raise KeyboardInterrupt\n')
    destino = tmp_path / 'salida'
    with pytest.raises(KeyboardInterrupt):
        correr(hipotesis, destino, id_='H001')
    assert not (destino / 'BTCUSD' / '.H001.corriendo').exists() and not (destino / 'BTCUSD' / 'errores').exists()


# ─── Sello y hipótesis inválida ──────────────────────────────────────────────────────────────────

def test_antes_de_correr_se_sella_la_hipotesis(hipotesis, tmp_path):
    assert 'H000' not in h.leer_sellos('BTCUSD', hipotesis)
    final = correr(hipotesis, tmp_path / 'salida')
    sello = h.leer_sellos('BTCUSD', hipotesis)['H000']
    assert sello['huella'] == json.loads((final / 'corrida.json').read_text())['huella_hipotesis']


def test_una_hipotesis_cambiada_despues_del_sello_no_corre(hipotesis, tmp_path):
    correr(hipotesis, tmp_path / 'uno')
    ruta = h.ruta_de('BTCUSD', 'H000', hipotesis)
    ruta.write_text(ruta.read_text(encoding='utf-8') + '\n# retoque\n', encoding='utf-8')
    with pytest.raises(h.HipotesisInvalida, match='cambió después de sellarla'):
        correr(hipotesis, tmp_path / 'dos')
    assert not (tmp_path / 'dos').exists()


def test_una_hipotesis_invalida_no_corre_ni_deja_nada(hipotesis, tmp_path):
    escribir(hipotesis, declaracion={**declaracion(), 'cambio': ''}, politica=POLITICA)
    with pytest.raises(h.HipotesisInvalida):
        correr(hipotesis, tmp_path / 'salida')
    assert not (tmp_path / 'salida').exists()


def test_la_linea_de_comandos_devuelve_1_con_una_hipotesis_inexistente(tmp_path, capsys):
    assert c.main(['--activo', 'BTCUSD', '--hipotesis', 'H099', '--destino', str(tmp_path)]) == 1
    assert 'H099' in capsys.readouterr().err


# ─── Activos por sesión (`[X5V5-F2]`) ────────────────────────────────────────────────────────────

def como_activo_por_sesion(monkeypatch, **cambios):
    ficha = dataclasses.replace(a.ficha_de('BTCUSD'), **{'opera': 'sesion', 'sesion': dict(sesion.SESION_USA), **cambios})
    monkeypatch.setattr(c.activos, 'ficha_de', lambda activo: ficha)


def test_un_activo_24_7_no_tiene_aperturas_ni_velas_fuera_de_sesion():
    assert c.sesion_de('BTCUSD', velas()) == (None, frozenset())


def test_un_activo_por_sesion_sin_horario_en_la_ficha_falla_con_un_mensaje_que_lo_dice(monkeypatch):
    como_activo_por_sesion(monkeypatch, sesion=None)
    with pytest.raises(ValueError, match='no trae `sesion`'):
        c.sesion_de('TSLA', velas())


def test_las_aperturas_y_las_velas_de_fuera_salen_de_la_ficha(monkeypatch):
    como_activo_por_sesion(monkeypatch)
    v = velas()   # 24 velas por día, en UTC, en verano: la sesión va de las 13:00 a las 19:00
    aperturas, fuera = c.sesion_de('TSLA', v)
    assert sorted(aperturas) == [pd.Timestamp(d) + pd.Timedelta(hours=13) for d in pd.date_range(INICIO, periods=21)]
    assert len(fuera) == len(v) - 7 * 21 and all(not 13 <= t.hour <= 19 for t in fuera)


def test_un_activo_por_sesion_regenera_en_la_apertura_y_solo_compra_dentro_de_la_sesion(hipotesis, tmp_path, monkeypatch):
    como_activo_por_sesion(monkeypatch)
    final = correr(hipotesis, tmp_path / 'salida')
    act = leer(final, 'actualizaciones')
    ev = leer(final, 'eventos')
    assert len(act) > 15 and (act['ts_efectiva'].dt.hour == 13).all()
    assert (act['ts_efectiva'].diff().dropna() == pd.Timedelta(days=1)).all()   # Δ de 12 horas: una vez por sesión
    compras = ev[ev['evento'] == 'compra']
    assert len(compras) > 10 and compras['ts'].dt.hour.between(13, 19).all()
    assert (~ev[ev['evento'] == 'cierre']['ts'].dt.hour.between(13, 19)).any()   # los stops sí cierran fuera de la sesión
