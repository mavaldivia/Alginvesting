"""
[X5V5-D6] Validar la mejor en el tramo reservado (scripts/X5V5_validar.py).

Pruebas, en orden: el protocolo se sella y no se puede tocar; lo congelado tiene que seguir siendo lo que se corre; las
dos cuentas (la que venía y la nueva de 3.000) calzan con un motor armado a mano; la regla de validada; el conteo (una
sola apertura por candidata); el ensayo nunca ve el tramo reservado; y una corrida rehecha que no calza corta sin mostrar
ni contar nada.

    conda run -n revenAI python -m pytest tests -q
"""

import dataclasses
import json
import multiprocessing
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import config as gc  # noqa: E402
import X4_v4_recolector as r  # noqa: E402
import X5V5_activos as activos  # noqa: E402
import X5V5_correr as c  # noqa: E402
import X5V5_hipotesis as h  # noqa: E402
import X5V5_metricas as mt  # noqa: E402
import X5V5_motor as m  # noqa: E402
import X5V5_panel_reservado as pr  # noqa: E402
import X5V5_validar as v  # noqa: E402
from test_x5v5_correr import POLITICA, declaracion, velas  # noqa: E402
from test_x5v5_hipotesis import escribir  # noqa: E402

CORTE = pd.Timestamp('2026-06-19')
HUELLA = {'activo': 'BTCUSD', 'corte': 'sintetico', 'h1': {'total': 'x', 'aprendizaje': 'h1-a'},
          'm1': {'total': 'y', 'aprendizaje': 'm1-a'}}
SEMILLAS = 3

POLITICA_P = '''
import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles)
'''


def _candidata() -> dict:
    d = declaracion()
    d['id'] = 'H001'
    d['compara_con'] = 'H000'
    d['reglas']['a'].update(opciones=[3.0, 4.0], inicial=3.0, rango=(3.0, 4.0))
    d['reglas']['d'].update(azar=True, semilla=5, semillas=SEMILLAS)
    return d


@pytest.fixture
def mundo(tmp_path):
    """H000 (referencia, una corrida) y H001 (candidata: 2 combinaciones por 3 semillas), corridas guardadas y listas para
    congelar. Los datos son sintéticos: 9 días de aprendizaje y 12 reservados."""
    carpeta = tmp_path / 'hipotesis'
    (carpeta / 'BTCUSD').mkdir(parents=True)
    escribir(carpeta, declaracion=declaracion(), politica=POLITICA)
    escribir(carpeta, id_='H001', declaracion=_candidata(), politica=POLITICA_P)
    destino = tmp_path / 'salida'
    datos = (velas(), None, None)
    for id_ in ('H000', 'H001'):
        c.correr('BTCUSD', id_, destino, carpeta, datos=datos, huella=HUELLA, version='prueba')
    return {'hipotesis': carpeta, 'destino': destino, 'base': tmp_path / 'validacion', 'datos': datos}


def congelar(mundo, combinacion=0):
    return v.congelar('BTCUSD', 'H001', combinacion, 'H000', mundo['destino'], mundo['hipotesis'], mundo['base'], HUELLA)


def abrir(mundo, **kw):
    return v.abrir('BTCUSD', 'H001', 0, procesos=1, destino=mundo['destino'], carpeta_hipotesis=mundo['hipotesis'],
                   base=mundo['base'], datos=mundo['datos'], huella=HUELLA, **kw)


# ─── Protocolo y sello ───────────────────────────────────────────────────────────────────────────

def test_el_protocolo_queda_sellado_con_lo_que_se_compara_y_la_regla(mundo):
    ruta = congelar(mundo)
    assert ruta == mundo['base'] / 'BTCUSD' / 'H001_c0_protocolo.json'
    sellado = v.cargar_protocolo('BTCUSD', 'H001', 0, mundo['base'])
    p = sellado['protocolo']
    assert sellado['sello'] == v.sello_de(p) and sellado['sellado_en']
    assert p['candidata']['id'] == 'H001' and p['referencia']['id'] == 'H000'
    assert len(p['candidata']['indices']) == SEMILLAS and p['candidata']['semillas'] == [5, 6, 7]
    assert p['tramo']['desde'] == '2026-06-19' and p['conteo_maximo'] == 1
    assert p['regla']['gana_en'] == ['venia', 'nueva'] and p['regla']['quemadas_max'] == 0
    f = activos.ficha_de('BTCUSD')
    assert p['criterio']['pesos'] == {'w1': f.peso_valor, 'w2': f.peso_caida, 'w3': f.peso_error}
    assert set(p['codigo']) == set(v.CODIGO)
    assert p['datos_aprendizaje'] == {'h1': 'h1-a', 'm1': 'm1-a'}


def test_un_protocolo_tocado_despues_de_sellarlo_no_se_acepta(mundo):
    ruta = congelar(mundo)
    sellado = json.loads(ruta.read_text())
    sellado['protocolo']['regla']['quemadas_max'] = 5
    ruta.write_text(json.dumps(sellado))
    with pytest.raises(v.ProtocoloRoto, match='sello'):
        v.cargar_protocolo('BTCUSD', 'H001', 0, mundo['base'])


def test_sin_protocolo_no_se_abre(mundo):
    with pytest.raises(v.ProtocoloRoto, match='congelar'):
        abrir(mundo)


def test_la_referencia_tiene_que_ser_una_sola_corrida_y_la_combinacion_existir(mundo):
    with pytest.raises(v.ProtocoloRoto, match='combinación 9'):
        congelar(mundo, combinacion=9)
    with pytest.raises(v.ProtocoloRoto, match='variantes'):
        v.congelar('BTCUSD', 'H000', 0, 'H001', mundo['destino'], mundo['hipotesis'], mundo['base'], HUELLA)


def test_no_se_congela_con_datos_distintos_a_los_de_la_corrida(mundo):
    otra = {**HUELLA, 'h1': {'total': 'x', 'aprendizaje': 'otra'}}
    with pytest.raises(v.ProtocoloRoto, match='datos del aprendizaje'):
        v.congelar('BTCUSD', 'H001', 0, 'H000', mundo['destino'], mundo['hipotesis'], mundo['base'], otra)


@pytest.mark.parametrize('cambio, texto', [
    ('codigo', 'cambió el código'),
    ('hipotesis', 'cambió el archivo de H001'),
    ('datos', 'cambiaron los datos del aprendizaje'),
    ('pesos', 'criterio o sus pesos'),
])
def test_si_lo_congelado_cambia_no_se_abre(mundo, monkeypatch, cambio, texto):
    congelar(mundo)
    huella = HUELLA
    if cambio == 'codigo':
        monkeypatch.setattr(v, 'huellas_codigo', lambda: {n: 'otra' for n in v.CODIGO})
    elif cambio == 'hipotesis':
        ruta = mundo['hipotesis'] / 'BTCUSD' / 'H001.py'
        ruta.write_text(ruta.read_text() + '\n# cambio\n')
    elif cambio == 'datos':
        huella = {**HUELLA, 'm1': {'total': 'y', 'aprendizaje': 'otra'}}
    else:
        monkeypatch.setitem(activos.FICHAS, 'BTCUSD', dataclasses.replace(activos.FICHAS['BTCUSD'], peso_valor=9.0))
    with pytest.raises(v.ProtocoloRoto, match=texto):
        v.abrir('BTCUSD', 'H001', 0, procesos=1, destino=mundo['destino'], carpeta_hipotesis=mundo['hipotesis'],
                base=mundo['base'], datos=mundo['datos'], huella=huella)
    assert not v.ruta_registro('BTCUSD', 'H001', 0, mundo['destino']).exists()


# ─── [X5V5-F1b] El sello cubre la ficha de un activo que vive en un archivo JSON ───────────────────

def _con_la_ficha_en_json(tmp_path, monkeypatch) -> Path:
    """BTCUSD sin ficha en `FICHAS` y con la misma como `X5/v5/fichas/BTCUSD.json`: lo que pasa con un activo dado de alta
    con `alta`. Devuelve la ruta del archivo."""
    carpeta = tmp_path / 'fichas'
    carpeta.mkdir()
    ruta = carpeta / 'BTCUSD.json'
    ruta.write_text(json.dumps(dataclasses.asdict(activos.FICHAS['BTCUSD'])), encoding='utf-8')
    monkeypatch.setattr(gc, 'CARPETA_X5_V5_FICHAS', carpeta)
    monkeypatch.delitem(activos.FICHAS, 'BTCUSD')
    return ruta


def _verificar(mundo, huella=HUELLA):
    sellado = v.cargar_protocolo('BTCUSD', 'H001', 0, mundo['base'])
    v.verificar(sellado, mundo['destino'], mundo['hipotesis'], huella)


def test_un_activo_con_la_ficha_en_el_codigo_no_lleva_huella_de_ficha_y_verifica(mundo):
    congelar(mundo)
    assert 'ficha_json' not in v.cargar_protocolo('BTCUSD', 'H001', 0, mundo['base'])['protocolo']
    _verificar(mundo)


def test_un_activo_con_la_ficha_en_json_sella_el_archivo(mundo, tmp_path, monkeypatch):
    ruta = _con_la_ficha_en_json(tmp_path, monkeypatch)
    congelar(mundo)
    assert v.cargar_protocolo('BTCUSD', 'H001', 0, mundo['base'])['protocolo']['ficha_json'] == c._huella_archivo(ruta)
    _verificar(mundo)


@pytest.mark.parametrize('campo, valor', [('inicio', '2022-02-01'), ('propuesta', True), ('notas', {'pesos': 'otra nota'})])
def test_si_la_ficha_en_json_cambia_despues_de_congelar_no_se_abre(mundo, tmp_path, monkeypatch, campo, valor):
    ruta = _con_la_ficha_en_json(tmp_path, monkeypatch)
    congelar(mundo)
    ficha = json.loads(ruta.read_text(encoding='utf-8'))
    ficha[campo] = valor
    ruta.write_text(json.dumps(ficha), encoding='utf-8')
    with pytest.raises(v.ProtocoloRoto, match='cambió la ficha BTCUSD.json'):
        _verificar(mundo)


def test_no_se_congela_con_la_ficha_en_propuesta_y_con_la_revisada_si(mundo, tmp_path, monkeypatch):
    ruta = _con_la_ficha_en_json(tmp_path, monkeypatch)
    ficha = json.loads(ruta.read_text(encoding='utf-8'))
    ruta.write_text(json.dumps({**ficha, 'propuesta': True}), encoding='utf-8')
    with pytest.raises(v.ProtocoloRoto, match='es propuesta'):
        congelar(mundo)
    assert not v.ruta_protocolo('BTCUSD', 'H001', 0, mundo['base']).exists()
    ruta.write_text(json.dumps({**ficha, 'propuesta': False}), encoding='utf-8')
    assert congelar(mundo).exists()


def test_si_falta_la_ficha_en_json_el_protocolo_se_rompe(mundo, tmp_path, monkeypatch):
    ruta = _con_la_ficha_en_json(tmp_path, monkeypatch)
    congelar(mundo)
    ruta.unlink()
    with pytest.raises(v.ProtocoloRoto, match='falta la ficha'):
        _verificar(mundo)


# ─── Las dos cuentas ─────────────────────────────────────────────────────────────────────────────

def _referencia_a_mano():
    """H000 armada a mano, sin pasar por `cuentas_de_una_corrida`."""
    d = declaracion()
    ns = {}
    exec(POLITICA, ns)
    ns['HIPOTESIS'] = d
    params = r.construir_params('BTCUSD', 3.0, 0.5, 250.0, c.tope_de(10))
    return lambda: c.Grabador([], params, None, h.vigilar(ns['politica'], d), None, m.Reloj(12.0)), params


def test_la_cuenta_que_venia_parte_del_valor_del_corte_y_la_nueva_de_3000_con_la_historia_sembrada(mundo):
    congelar(mundo)
    registro = abrir(mundo)
    ref = registro['aperturas'][0]['referencia']
    guardada = mundo['destino'] / 'BTCUSD' / 'H000'
    base = pd.read_parquet(guardada / 'curva.parquet')['valor'].iloc[-1]
    final = pd.read_parquet(guardada / 'reservado' / 'curva.parquet')['valor'].iloc[-1]
    assert ref['venia']['base'] == pytest.approx(base)
    assert ref['venia']['valor_final'] == pytest.approx(final)
    assert ref['venia']['resultado'] == pytest.approx(final - base)
    assert ref['venia']['rel'] == pytest.approx(final / base)

    nuevo, params = _referencia_a_mano()
    sim = nuevo()
    previo = velas()[velas().index < CORTE]
    sim.sembrar(float(previo['Close'].iloc[-1]), float(previo['Low'].min()), float(previo['High'].max()))
    sim.correr(velas()[velas().index >= CORTE])
    assert ref['nueva']['base'] == 3000.0
    assert ref['nueva']['valor_final'] == pytest.approx(sim.horas[-1][2])
    assert ref['nueva']['rel'] == pytest.approx(sim.horas[-1][2] / 3000.0)
    # Sin la historia sembrada la política no vería mínimo ni máximo en la primera hora: es otra cuenta.
    sin = nuevo()
    sin.correr(velas()[velas().index >= CORTE])
    assert sin.horas[-1][2] != pytest.approx(sim.horas[-1][2])


def test_la_peor_caida_del_tramo_parte_del_valor_del_corte(mundo):
    congelar(mundo)
    ref = abrir(mundo)['aperturas'][0]['referencia']['venia']
    curva = pd.read_parquet(mundo['destino'] / 'BTCUSD' / 'H000' / 'reservado' / 'curva.parquet')
    valor = curva['valor'].to_numpy()
    maximo = pd.Series([ref['base']] + list(valor)).cummax().to_numpy()[1:]
    assert ref['peor_caida'] == pytest.approx(float((1 - valor / maximo).max()))


def test_el_resumen_usa_el_criterio_vigente_sobre_f1_relativo(mundo):
    f = activos.ficha_de('BTCUSD')
    filas = [{'rel': 1.1, 'peor_caida': 0.2, 'resultado': 300.0, 'valor_final': 3300.0, 'base': 3000.0, 'compras': 4,
              'max_oa': 3, 'quemada': False},
             {'rel': 0.9, 'peor_caida': 0.4, 'resultado': -300.0, 'valor_final': 2700.0, 'base': 3000.0, 'compras': 6,
              'max_oa': 5, 'quemada': False}]
    res = v.resumen(filas, f)
    esperado = mt.objetivos([1.1, 0.9], [0.2, 0.4], 1.0, f.peso_valor, f.peso_caida, f.peso_error)
    assert res['puntaje'] == pytest.approx(esperado['puntaje'])
    assert (res['n'], res['quemadas'], res['max_oa'], res['resultado_min'], res['resultado_max']) == (2, 0, 5, -300.0, 300.0)
    assert res['compras_promedio'] == 5.0 and res['peor_caida_max'] == 0.4


# ─── La regla ────────────────────────────────────────────────────────────────────────────────────

REGLA = {'gana_en': ['venia', 'nueva'], 'quemadas_max': 0}


def _cuentas(venia, nueva, quemadas=0):
    c = lambda p, q=0: {'puntaje': p, 'quemadas': q}
    return {'venia': {'candidata': c(venia[0], quemadas), 'referencia': c(venia[1])},
            'nueva': {'candidata': c(nueva[0], quemadas), 'referencia': c(nueva[1])}}


@pytest.mark.parametrize('venia, nueva, quemadas, validada', [
    ((0.5, 0.1), (0.4, 0.2), 0, True),     # gana en las dos
    ((0.5, 0.1), (0.1, 0.2), 0, False),    # pierde en la nueva
    ((0.1, 0.5), (0.4, 0.2), 0, False),    # pierde en la que venía
    ((0.2, 0.2), (0.4, 0.2), 0, False),    # empate no valida
    ((0.5, 0.1), (0.4, 0.2), 1, False),    # gana pero quema una semilla
])
def test_validada_solo_si_gana_en_las_dos_cuentas_y_no_quema(venia, nueva, quemadas, validada):
    veredicto = v.decidir(REGLA, _cuentas(venia, nueva, quemadas))
    assert veredicto['validada'] is validada
    assert set(veredicto['detalle']) == {'venia', 'nueva'}


# ─── Apertura: resultado, conteo y comprobación ──────────────────────────────────────────────────

def test_abrir_guarda_el_resultado_con_el_sello_y_la_comprobacion(mundo):
    sellado = json.loads(congelar(mundo).read_text())
    registro = abrir(mundo)
    ruta = v.ruta_registro('BTCUSD', 'H001', 0, mundo['destino'])
    assert json.loads(ruta.read_text()) == json.loads(json.dumps(registro, default=str))
    assert registro['sello'] == sellado['sello'] and registro['sellado_en'] == sellado['sellado_en']
    a = registro['aperturas'][0]
    assert a['n'] == 1 and a['abierto_en'] >= sellado['sellado_en']
    assert a['comprobacion']['corridas'] == SEMILLAS + 1
    assert a['comprobacion']['max_diferencia_valor'] <= v.TOL_VALOR and a['comprobacion']['max_diferencia_caida'] <= v.TOL_CAIDA
    assert [s['semilla'] for s in a['por_semilla']] == [5, 6, 7]
    assert a['cuentas']['venia']['candidata']['n'] == SEMILLAS and a['cuentas']['venia']['referencia']['n'] == 1
    assert a['veredicto'] == v.decidir(sellado['protocolo']['regla'], a['cuentas'])
    assert a['datos']['corte'] == 'sintetico'


def test_una_candidata_se_abre_una_sola_vez(mundo):
    congelar(mundo)
    abrir(mundo)
    with pytest.raises(v.ProtocoloRoto, match='una sola vez'):
        abrir(mundo)
    ruta = v.ruta_registro('BTCUSD', 'H001', 0, mundo['destino'])
    assert len(json.loads(ruta.read_text())['aperturas']) == 1
    otra = abrir(mundo, otra_vez=True)
    assert [a['n'] for a in otra['aperturas']] == [1, 2]
    # Lo abierto es igual: el tramo y el código no cambiaron.
    assert otra['aperturas'][1]['cuentas'] == otra['aperturas'][0]['cuentas']


def test_ya_abierta_no_se_vuelve_a_congelar(mundo):
    congelar(mundo)
    abrir(mundo)
    with pytest.raises(v.ProtocoloRoto, match='ya se abrió'):
        congelar(mundo)


def test_se_puede_volver_a_congelar_mientras_no_se_abra(mundo):
    primero = json.loads(congelar(mundo).read_text())
    segundo = json.loads(congelar(mundo).read_text())
    assert primero['sello'] == segundo['sello'] and segundo['sellado_en'] >= primero['sellado_en']


@pytest.mark.skipif('fork' not in multiprocessing.get_all_start_methods(), reason='la pool usa fork')
def test_en_paralelo_da_lo_mismo_que_en_serie(mundo):
    congelar(mundo)
    serie = abrir(mundo)['aperturas'][0]
    ruta = v.ruta_registro('BTCUSD', 'H001', 0, mundo['destino'])
    ruta.unlink()
    paralelo = v.abrir('BTCUSD', 'H001', 0, procesos=2, destino=mundo['destino'], carpeta_hipotesis=mundo['hipotesis'],
                       base=mundo['base'], datos=mundo['datos'], huella=HUELLA)['aperturas'][0]
    assert paralelo['cuentas'] == serie['cuentas'] and paralelo['por_semilla'] == serie['por_semilla']


def test_si_la_corrida_rehecha_no_calza_con_la_guardada_no_se_muestra_ni_se_cuenta(mundo, capsys):
    congelar(mundo)
    otros = (velas(semilla=7), None, None)   # otros precios: el aprendizaje ya no es el de la corrida guardada
    with pytest.raises(v.ProtocoloRoto, match='no calza con la guardada'):
        v.abrir('BTCUSD', 'H001', 0, procesos=1, destino=mundo['destino'], carpeta_hipotesis=mundo['hipotesis'],
                base=mundo['base'], datos=otros, huella=HUELLA)
    assert not v.ruta_registro('BTCUSD', 'H001', 0, mundo['destino']).exists(), 'una apertura que no calzó no cuenta'
    salida = capsys.readouterr().out
    assert 'Cuenta' not in salida and 'Veredicto' not in salida


def test_el_estado_dice_el_conteo_sin_cifras_del_tramo(mundo):
    assert 'sin protocolo' in v.estado('BTCUSD', 'H001', 0, mundo['destino'], mundo['base'])
    congelar(mundo)
    assert 'conteo 0' in v.estado('BTCUSD', 'H001', 0, mundo['destino'], mundo['base'])
    registro = abrir(mundo)
    texto = v.estado('BTCUSD', 'H001', 0, mundo['destino'], mundo['base'])
    assert 'abierta 1' in texto and registro['aperturas'][0]['abierto_en'] in texto
    assert 'puntaje' not in texto and 'validada' not in texto.lower().replace('abierta', '')


# ─── El ensayo ───────────────────────────────────────────────────────────────────────────────────

def test_el_ensayo_nunca_pasa_velas_del_tramo_reservado_ni_guarda_nada(mundo, monkeypatch, capsys):
    congelar(mundo)
    vistas = []
    original = c.Grabador.correr

    def espia(self, vs, *a, **k):
        vistas.append(vs.index.max())
        return original(self, vs, *a, **k)

    monkeypatch.setattr(c.Grabador, 'correr', espia)
    res = v.ensayo('BTCUSD', 'H001', 0, desde='2026-06-15', semillas=2, procesos=1, destino=mundo['destino'],
                   base=mundo['base'], datos=mundo['datos'], carpeta_hipotesis=mundo['hipotesis'])
    assert vistas and max(vistas) < CORTE
    assert res['comprobacion']['corridas'] == 3
    assert 'ENSAYO' in capsys.readouterr().out
    assert not v.ruta_registro('BTCUSD', 'H001', 0, mundo['destino']).exists()
    assert 'conteo 0' in v.estado('BTCUSD', 'H001', 0, mundo['destino'], mundo['base'])


def test_el_ensayo_tiene_que_partir_antes_del_corte(mundo):
    congelar(mundo)
    with pytest.raises(v.ProtocoloRoto, match='antes del 2026-06-19'):
        v.ensayo('BTCUSD', 'H001', 0, desde='2026-06-20', destino=mundo['destino'], base=mundo['base'], datos=mundo['datos'])


# ─── El panel ────────────────────────────────────────────────────────────────────────────────────

def test_el_panel_marca_la_candidata_con_el_veredicto_las_dos_cuentas_y_el_conteo(mundo, tmp_path):
    salida = tmp_path / 'panel'
    assert pr.armar_validacion(mundo['destino'], salida=salida) == [], 'sin apertura no hay nada que marcar'
    congelar(mundo)
    registro = abrir(mundo)
    assert pr.armar_validacion(mundo['destino'], salida=salida) == [salida / 'datos' / 'validacion.json']
    fila, = json.loads((salida / 'datos' / 'validacion.json').read_text())
    a = registro['aperturas'][0]
    assert (fila['activo'], fila['hipotesis'], fila['combinacion'], fila['referencia']) == ('BTCUSD', 'H001', 0, 'H000')
    assert fila['validada'] is a['veredicto']['validada'] and fila['conteo'] == 1 and fila['regla'] == registro['regla']
    for cuenta in v.CUENTAS:
        x = fila['cuentas'][cuenta]
        assert x['candidata']['puntaje'] == pytest.approx(a['cuentas'][cuenta]['candidata']['puntaje'])
        assert x['referencia']['n'] == 1 and x['gana'] is a['veredicto']['detalle'][cuenta]['gana']
    abrir(mundo, otra_vez=True)
    pr.armar_validacion(mundo['destino'], salida=salida)
    assert json.loads((salida / 'datos' / 'validacion.json').read_text())[0]['conteo'] == 2


def test_armar_el_reservado_deja_la_validacion_junto_a_la_curva_y_se_publican_los_dos_archivos(mundo, tmp_path):
    congelar(mundo)
    abrir(mundo)
    salida = tmp_path / 'panel'
    rutas = pr.armar_reservado(mundo['destino'], salida=salida)
    assert [r.name for r in rutas] == ['reservado.json', 'validacion.json']
    assert set(pr.archivos_reservado(salida)) == {'datos/reservado.json', 'datos/validacion.json'}


def test_el_panel_no_abre_reservado_para_marcar_la_validacion(mundo, tmp_path, monkeypatch):
    congelar(mundo)
    abrir(mundo)
    abiertos = []
    original = pd.read_parquet
    monkeypatch.setattr(pd, 'read_parquet', lambda ruta, *a, **k: (abiertos.append(Path(ruta)), original(ruta, *a, **k))[1])
    pr.armar_validacion(mundo['destino'], salida=tmp_path / 'panel')
    assert abiertos == []
