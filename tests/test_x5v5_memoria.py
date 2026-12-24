"""
[X5V5-D1] Memoria del activo (scripts/X5V5_memoria.py).

La lógica (historial, mejor, pasos) se prueba con corridas inventadas, con el puntaje que cada prueba necesita y sin
simular nada; una prueba usa una corrida de verdad (la de `[X5V5-B2]`) para ver que lo anotado calza con lo guardado
y que no se abre el tramo reservado. PA4: tras una corrida peor la mejor no cambia, y matar el proceso en cada paso (y
en cada escritura de la memoria) retoma desde el último paso confirmado.

    conda run -n revenAI python -m pytest tests -q
"""

import contextlib
import copy
import json
import os
import shutil
import signal
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5V5_hipotesis as hip  # noqa: E402
import X5V5_memoria as mem  # noqa: E402
import X5V5_metricas as mt  # noqa: E402
from test_x5v5_correr import correr, hipotesis, leer  # noqa: E402,F401
from test_x5v5_hipotesis import DECLARACION, escribir  # noqa: E402

SCRIPTS = Path(__file__).parent.parent / 'scripts'


class Muerto(BaseException):
    """El proceso murió aquí (BaseException: ningún `except Exception` del código la puede tragar)."""


def metricas(puntaje, valor_final=3000.0, peor_caida=0.5, quemada=False, opera=True) -> dict:
    return {'puntaje': puntaje, 'valor_final': valor_final, 'resultado': valor_final - 3000, 'peor_caida': peor_caida,
            'caida_dias': 10.0, 'recuperada': False, 'max_oa': 5, 'compras': 20, 'costo_spread_usd': 1.0,
            'compras_anio': 40.0 if opera else 3.0, 'opera': opera, 'nivel_riesgo': 10, 'zona': 'verde', 'quemada': quemada, 'hasta': pd.Timestamp('2026-06-18 23:00'),
            'por_anio': {2022: -100.0, 2023: 250.0}}


def declaracion_de(id_: str, cambio: str | None = None) -> dict:
    d = copy.deepcopy(DECLARACION)
    d['id'], d['compara_con'] = id_, None if id_ == 'H000' else 'H000'
    d['cambio'] = cambio or f'Cambio de prueba de {id_}.'
    return d


class Entorno:
    """Carpetas de una prueba y las dos cosas que la memoria mira del disco: archivos de hipótesis y corridas."""

    def __init__(self, tmp_path, monkeypatch):
        self.destino, self.hipotesis = tmp_path / 'salida', tmp_path / 'hipotesis'
        (self.hipotesis / 'BTCUSD').mkdir(parents=True)
        (self.destino / 'BTCUSD').mkdir(parents=True)
        self.resultados = {}
        self.archivos_escritos = self.corridas_terminadas = 0
        monkeypatch.setattr(mt, 'de_corrida', lambda carpeta: dict(self.resultados[Path(carpeta).name]))

    def escribir_hipotesis(self, id_, cambio=None):
        escribir(self.hipotesis, id_, declaracion_de(id_, cambio))
        self.archivos_escritos += 1

    def empezar_corrida(self, id_, puntaje=-2.0, **kw):
        self.resultados[id_] = metricas(puntaje, **kw)
        tmp = self.destino / 'BTCUSD' / f'.{id_}.corriendo'
        shutil.rmtree(tmp, ignore_errors=True)   # `X5V5_correr` parte con la carpeta de trabajo limpia
        tmp.mkdir()
        (tmp / 'corrida.json').write_text(json.dumps({
            'activo': 'BTCUSD', 'hipotesis': id_, 'declaracion': declaracion_de(id_), 'huella_hipotesis': 'x',
            'version_codigo': 'prueba'}), encoding='utf-8')

    def terminar_corrida(self, id_):
        (self.destino / 'BTCUSD' / f'.{id_}.corriendo').rename(self.destino / 'BTCUSD' / id_)
        self.corridas_terminadas += 1

    def correr(self, id_, puntaje=-2.0, **kw):
        self.empezar_corrida(id_, puntaje, **kw)
        self.terminar_corrida(id_)

    def reanudar(self):
        return mem.reanudar('BTCUSD', self.destino, self.hipotesis)

    def memoria(self) -> dict:
        return json.loads(mem.ruta_de('BTCUSD', self.destino).read_text(encoding='utf-8'))

    def iteracion_completa(self, id_, puntaje, **kw):
        """Formula, corre y analiza `id_` sin cortes."""
        self.escribir_hipotesis(id_)
        mem.registrar_formulada('BTCUSD', id_, self.destino, self.hipotesis)
        self.correr(id_, puntaje, **kw)
        r = mem.registrar_corrida('BTCUSD', id_, self.destino)
        mem.registrar_analisis('BTCUSD', id_, f'Resultado de {id_} sin cortes.', f'Se aprendió algo de {id_}.', destino=self.destino)
        return r


@pytest.fixture
def entorno(tmp_path, monkeypatch):
    return Entorno(tmp_path, monkeypatch)


# ─── La memoria parte con lo de X5_V4 ────────────────────────────────────────────────────────────

def test_la_memoria_nueva_trae_las_lecciones_de_x5v4_y_no_se_duplican(entorno):
    m = mem.abrir('BTCUSD', entorno.destino)
    assert [x['origen'] for x in m['lecciones']] == ['X5V4-P1', 'X5V4-Q3', 'X5V4-P3']
    assert [x['id'] for x in m['lecciones']] == ['L001', 'L002', 'L003']
    assert m['criterio'] == mt.VERSION_CRITERIO and m['hipotesis'] == {} and m['mejor'] is None
    mem.abrir('BTCUSD', entorno.destino)
    assert len(entorno.memoria()['lecciones']) == 3
    assert mem.agregar_leccion('BTCUSD', 'Con Δ de 7 días el costo de spread baja.', 'H001', entorno.destino) == 'L004'
    assert entorno.memoria()['lecciones'][-1]['origen'] == 'H001'


def test_una_leccion_sin_texto_o_sin_origen_no_se_anota(entorno):
    with pytest.raises(ValueError):
        mem.agregar_leccion('BTCUSD', 'ok', 'H001', entorno.destino)
    with pytest.raises(ValueError):
        mem.agregar_leccion('BTCUSD', 'Una lección con texto suficiente.', ' ', entorno.destino)


def test_cada_activo_tiene_su_memoria(entorno):
    mem.abrir('BTCUSD', entorno.destino)
    mem.agregar_leccion('ETHUSD', 'Algo propio de ETHUSD que se aprendió.', 'H001', entorno.destino)
    assert len(entorno.memoria()['lecciones']) == 3
    assert mem.ruta_de('ETHUSD', entorno.destino).exists() and mem.ruta_de('ETHUSD', entorno.destino) != mem.ruta_de('BTCUSD', entorno.destino)


# ─── Pasos de una iteración ──────────────────────────────────────────────────────────────────────

def test_una_iteracion_completa_pasa_por_formulada_corrida_y_analizada(entorno):
    r = entorno.reanudar()
    assert (r.siguiente, r.hipotesis, r.ultimo_confirmado) == ('formular', 'H000', None)
    entorno.escribir_hipotesis('H000')
    assert mem.registrar_formulada('BTCUSD', 'H000', entorno.destino, entorno.hipotesis) == 'formulada'
    r = entorno.reanudar()
    assert (r.siguiente, r.hipotesis, r.ultimo_confirmado) == ('correr', 'H000', 'formulada')
    entorno.correr('H000', -1.9, valor_final=1091.0, peor_caida=0.889)
    reg = mem.registrar_corrida('BTCUSD', 'H000', entorno.destino)
    assert (reg.hipotesis, reg.mejor, reg.nueva_mejor, reg.entro_a_frontera, reg.quemada) == ('H000', 'H000', True, True, False)
    r = entorno.reanudar()
    assert (r.siguiente, r.hipotesis, r.ultimo_confirmado) == ('analizar', 'H000', 'corrida')
    mem.registrar_analisis('BTCUSD', 'H000', 'Gana en 2023 a 2025 y pierde en 2022 y 2026.', 'Es la base para comparar.',
                           'Cambiar Δ a 7 días.', entorno.destino)
    r = entorno.reanudar()
    assert (r.siguiente, r.hipotesis, r.ultimo_confirmado) == ('formular', 'H001', None)
    e = entorno.memoria()['hipotesis']['H000']
    assert e['paso'] == 'analizada' and e['analisis']['sigue'] == 'Cambiar Δ a 7 días.'
    assert e['corrida']['metricas']['valor_final'] == 1091.0 and e['cambio'] == 'Cambio de prueba de H000.'


def test_la_mejor_no_es_una_que_opera_menos_del_minimo_aunque_tenga_mas_puntaje(entorno):
    for h, puntaje, opera in (('H000', 1.0, True), ('H001', 1.4, False)):
        entorno.escribir_hipotesis(h)
        mem.registrar_formulada('BTCUSD', h, entorno.destino, entorno.hipotesis)
        entorno.correr(h, puntaje, opera=opera)
        reg = mem.registrar_corrida('BTCUSD', h, entorno.destino)
        mem.registrar_analisis('BTCUSD', h, 'Gana en 2023 a 2025 y pierde en 2022 y 2026.', 'Es la base para comparar.',
                               'Cambiar Δ a 7 días.', entorno.destino)
    m = entorno.memoria()
    assert reg.mejor == 'H000' and m['mejor']['hipotesis'] == 'H000' and m['criterio'] == 4
    assert m['hipotesis']['H001']['corrida']['metricas']['opera'] is False


def test_solo_puede_haber_una_hipotesis_abierta(entorno):
    entorno.escribir_hipotesis('H000')
    mem.registrar_formulada('BTCUSD', 'H000', entorno.destino, entorno.hipotesis)
    entorno.escribir_hipotesis('H001')
    with pytest.raises(mem.IteracionAbierta, match='H000 sigue abierta'):
        mem.registrar_formulada('BTCUSD', 'H001', entorno.destino, entorno.hipotesis)
    assert list(entorno.memoria()['hipotesis']) == ['H000']
    r = entorno.reanudar()   # el archivo de H001 queda sin anotar y se avisa; se sigue con la abierta
    assert (r.siguiente, r.hipotesis) == ('correr', 'H000') and any('H001.py no se anotó' in a for a in r.avisos)


def test_una_hipotesis_invalida_no_se_anota_y_se_avisa(entorno):
    entorno.escribir_hipotesis('H000')
    ruta = entorno.hipotesis / 'BTCUSD' / 'H000.py'
    ruta.write_text(ruta.read_text(encoding='utf-8')[:200], encoding='utf-8')   # el proceso murió escribiéndola
    with pytest.raises(hip.HipotesisInvalida):
        mem.registrar_formulada('BTCUSD', 'H000', entorno.destino, entorno.hipotesis)
    r = entorno.reanudar()
    assert r.siguiente == 'formular' and r.hipotesis == 'H001' and any('H000.py no pasa la revisión' in a for a in r.avisos)
    assert entorno.memoria()['hipotesis'] == {}


def test_no_se_analiza_lo_que_no_se_corrio_ni_con_texto_corto(entorno):
    entorno.escribir_hipotesis('H000')
    mem.registrar_formulada('BTCUSD', 'H000', entorno.destino, entorno.hipotesis)
    with pytest.raises(mem.SinCorrida):
        mem.registrar_analisis('BTCUSD', 'H000', 'Un análisis largo.', 'Un aprendizaje largo.', destino=entorno.destino)
    with pytest.raises(mem.SinCorrida):
        mem.registrar_corrida('BTCUSD', 'H000', entorno.destino)
    entorno.correr('H000')
    mem.registrar_corrida('BTCUSD', 'H000', entorno.destino)
    with pytest.raises(ValueError, match='que_paso'):
        mem.registrar_analisis('BTCUSD', 'H000', 'corto', 'Un aprendizaje largo.', destino=entorno.destino)
    assert entorno.memoria()['hipotesis']['H000']['paso'] == 'corrida'


def test_una_corrida_guardada_antes_de_tener_memoria_se_importa(entorno):
    entorno.correr('H000', -1.9)
    r = entorno.reanudar()
    assert (r.siguiente, r.hipotesis, r.ultimo_confirmado) == ('analizar', 'H000', 'corrida')
    assert entorno.memoria()['mejor']['hipotesis'] == 'H000'


# ─── La mejor ────────────────────────────────────────────────────────────────────────────────────

def test_tras_una_corrida_peor_la_mejor_no_cambia(entorno):
    r0 = entorno.iteracion_completa('H000', -1.90, valor_final=1091.0, peor_caida=0.889)
    assert r0.nueva_mejor
    r1 = entorno.iteracion_completa('H001', -2.50, valor_final=900.0, peor_caida=0.95)
    assert (r1.mejor, r1.nueva_mejor, r1.entro_a_frontera) == ('H000', False, False)
    assert entorno.memoria()['mejor']['hipotesis'] == 'H000' and entorno.memoria()['mejor']['puntaje'] == -1.90
    r2 = entorno.iteracion_completa('H002', -1.20, valor_final=2400.0, peor_caida=0.70)
    assert (r2.mejor, r2.nueva_mejor, r2.entro_a_frontera) == ('H002', True, True)
    r3 = entorno.iteracion_completa('H003', -1.90, valor_final=1091.0, peor_caida=0.889)   # peor que H002
    assert (r3.mejor, r3.nueva_mejor) == ('H002', False)
    assert [x['hipotesis'] for x in entorno.memoria()['mejores']] == ['H000', 'H002']


def test_con_igual_puntaje_la_mejor_sigue_siendo_la_mas_antigua(entorno):
    entorno.iteracion_completa('H000', -1.90, valor_final=1091.0, peor_caida=0.889)
    r = entorno.iteracion_completa('H001', -1.90, valor_final=1091.0, peor_caida=0.889)
    assert (r.mejor, r.nueva_mejor) == ('H000', False)


def test_las_malas_quedan_en_el_historial_pero_una_quemada_no_compite(entorno):
    entorno.iteracion_completa('H000', -1.90, valor_final=1091.0, peor_caida=0.889)
    r = entorno.iteracion_completa('H001', 9.0, valor_final=0.0, peor_caida=1.0, quemada=True)   # puntaje alto, pero quemada
    assert (r.mejor, r.quemada, r.nueva_mejor) == ('H000', True, False)
    m = entorno.memoria()
    assert set(m['hipotesis']) == {'H000', 'H001'} and m['quemadas'] == ['H001']
    assert 'Quemadas: H001' in mem.texto_estado(m, entorno.reanudar())


def test_cambiar_el_criterio_recalcula_sin_repetir_corridas(entorno):
    entorno.iteracion_completa('H000', -1.90, valor_final=1091.0, peor_caida=0.889)
    entorno.iteracion_completa('H001', -1.30, valor_final=2900.0, peor_caida=0.97)   # el v2 prefiere H001; el v0, también por valor final
    entorno.iteracion_completa('H002', -1.60, valor_final=3500.0, peor_caida=0.99)   # el v0 prefiere H002 (mayor valor final)
    assert entorno.memoria()['mejor']['hipotesis'] == 'H001'
    corridas_antes = entorno.corridas_terminadas
    assert mem.recalcular('BTCUSD', criterio=0, destino=entorno.destino) == 'H002'
    assert entorno.corridas_terminadas == corridas_antes
    m = entorno.memoria()
    assert m['criterio'] == 0 and m['mejor']['criterio'] == 0 and [x['hipotesis'] for x in m['mejores']][-2:] == ['H001', 'H002']
    assert mem.recalcular('BTCUSD', destino=entorno.destino) == 'H002'   # el mismo criterio no suma una entrada nueva
    assert len(entorno.memoria()['mejores']) == len(m['mejores'])
    with pytest.raises(ValueError):
        mem.recalcular('BTCUSD', criterio=7, destino=entorno.destino)


def test_las_variantes_de_la_corrida_quedan_resumidas(entorno):
    entorno.escribir_hipotesis('H000')
    entorno.correr('H000', -1.0)
    ruta = entorno.destino / 'BTCUSD' / 'H000' / 'corrida.json'
    corrida = json.loads(ruta.read_text(encoding='utf-8'))
    corrida['variantes'] = {'corridas': 500, 'combinaciones': 100, 'puntaje_promedio': -1.0, 'combinacion_ganadora': 7}
    ruta.write_text(json.dumps(corrida), encoding='utf-8')
    (ruta.parent / 'analisis.json').write_text(json.dumps({
        'efecto_por_decision': {'delta_h': [{'opcion': 24.0, 'puntaje_promedio': -1.9}, {'opcion': 168.0, 'puntaje_promedio': -1.5}]},
        'semilla': {'desvio_dentro_de_una_combinacion': 0.2, 'parte_de_la_varianza': 0.1},
        'confiabilidad': {'tol': 0.1, 'ganadora': {'n': 20, 'promedio': -1.151, 'ee': 0.139, 'confiabilidad': 0.519}},
        'mejores': ['no se copia']}), encoding='utf-8')
    entorno.reanudar()
    c = entorno.memoria()['hipotesis']['H000']['corrida']
    assert c['variantes']['combinacion_ganadora'] == 7 and c['semilla']['parte_de_la_varianza'] == 0.1
    assert c['efecto_por_decision']['delta_h'][1]['opcion'] == 168.0
    assert c['confiabilidad']['ganadora']['confiabilidad'] == 0.519 and 'mejores' not in c


# ─── Errores técnicos ────────────────────────────────────────────────────────────────────────────

def test_los_errores_tecnicos_van_aparte_y_no_cuentan_como_resultado(entorno):
    entorno.escribir_hipotesis('H000')
    mem.registrar_formulada('BTCUSD', 'H000', entorno.destino, entorno.hipotesis)
    carpeta = entorno.destino / 'BTCUSD' / 'errores'
    carpeta.mkdir()
    (carpeta / 'H000_20261220T120000.json').write_text(json.dumps({
        'hipotesis': 'H000', 'fecha': '2026-12-20T12:00:00+00:00', 'tipo': 'RuntimeError', 'mensaje': 'se cayó',
        'ts_simulado': '2025-03-01 10:00:00', 'version_codigo': 'p', 'traza': []}), encoding='utf-8')
    r = entorno.reanudar()
    assert (r.siguiente, r.ultimo_confirmado) == ('correr', 'formulada') and any('falló 1 vez' in a for a in r.avisos)
    m = entorno.memoria()
    assert [x['tipo'] for x in m['errores']] == ['RuntimeError'] and m['hipotesis']['H000']['fallas'] == 1
    assert m['mejor'] is None and m['hipotesis']['H000']['corrida'] is None
    entorno.reanudar()   # no se cuenta dos veces
    assert len(entorno.memoria()['errores']) == 1 and entorno.memoria()['hipotesis']['H000']['fallas'] == 1


# ─── PA4: matar el proceso en cada paso ──────────────────────────────────────────────────────────

def iteracion(entorno, muere_en=None):
    """Una iteración como la haría la skill del loop, con un punto de muerte por nombre. Cada paso solo se da si
    `reanudar` dice que toca."""
    def punto(nombre):
        if muere_en == nombre:
            raise Muerto(nombre)

    r = entorno.reanudar()
    if r.siguiente == 'formular':
        entorno.escribir_hipotesis(r.hipotesis)
        punto('tras_escribir_archivo')
        mem.registrar_formulada('BTCUSD', r.hipotesis, entorno.destino, entorno.hipotesis)
        punto('tras_formular')
        r = entorno.reanudar()
    if r.siguiente == 'correr':
        entorno.empezar_corrida(r.hipotesis, -1.9, valor_final=1091.0, peor_caida=0.889)
        punto('corriendo')
        entorno.terminar_corrida(r.hipotesis)
        punto('tras_correr')
        mem.registrar_corrida('BTCUSD', r.hipotesis, entorno.destino)
        punto('tras_corrida')
        r = entorno.reanudar()
    if r.siguiente == 'analizar':
        mem.registrar_analisis('BTCUSD', r.hipotesis, 'Qué pasó en esta hipótesis.', 'Qué se aprendió de ella.', destino=entorno.destino)
        punto('tras_analisis')


def completar(entorno):
    """Reinicia la iteración las veces que haga falta hasta que H000 quede analizada (y no empieza otra)."""
    for _ in range(3):
        if mem.ruta_de('BTCUSD', entorno.destino).exists():
            hipotesis_ = entorno.memoria()['hipotesis']
            if hipotesis_ and all(e['paso'] == 'analizada' for e in hipotesis_.values()):
                return
        iteracion(entorno)


@contextlib.contextmanager
def morir_en_el_reemplazo(k: int):
    """El proceso muere en el k-ésimo `os.replace` (justo antes de que el archivo temporal reemplace a la memoria)."""
    real, cuenta = os.replace, [0]

    def replace(origen, destino, *a, **kw):
        cuenta[0] += 1
        if cuenta[0] == k:
            raise Muerto(f'replace {k}')
        return real(origen, destino, *a, **kw)

    os.replace = replace
    try:
        yield
    finally:
        os.replace = real


def comprobar_estado_final(entorno):
    m = entorno.memoria()
    assert list(m['hipotesis']) == ['H000'] and m['hipotesis']['H000']['paso'] == 'analizada'
    assert m['mejor']['hipotesis'] == 'H000' and m['mejor']['puntaje'] == -1.9 and len(m['mejores']) == 1
    assert [x['id'] for x in m['lecciones']] == ['L001', 'L002', 'L003']
    assert entorno.archivos_escritos == 1 and entorno.corridas_terminadas == 1   # ningún paso ya confirmado se repitió
    r = entorno.reanudar()
    assert (r.siguiente, r.hipotesis) == ('formular', 'H001')


# `punto` donde muere -> qué debe decir `reanudar` al volver
SIGUIENTE_TRAS_MORIR = {'tras_escribir_archivo': 'correr', 'tras_formular': 'correr', 'corriendo': 'correr',
                        'tras_correr': 'analizar', 'tras_corrida': 'analizar', 'tras_analisis': 'formular'}


@pytest.mark.parametrize('punto', list(SIGUIENTE_TRAS_MORIR))
def test_al_morir_entre_pasos_se_retoma_desde_el_ultimo_confirmado(entorno, punto):
    with pytest.raises(Muerto):
        iteracion(entorno, muere_en=punto)
    assert entorno.reanudar().siguiente == SIGUIENTE_TRAS_MORIR[punto]
    completar(entorno)
    comprobar_estado_final(entorno)


@pytest.mark.parametrize('k', range(1, 9))
def test_al_morir_escribiendo_la_memoria_queda_la_version_anterior_y_se_retoma(entorno, k):
    """Cada escritura de la memoria de una iteración, una por una: el archivo nunca queda roto y la iteración termina."""
    try:
        with morir_en_el_reemplazo(k):
            iteracion(entorno)
    except Muerto:
        if mem.ruta_de('BTCUSD', entorno.destino).exists():
            entorno.memoria()   # se puede leer entero
    completar(entorno)
    comprobar_estado_final(entorno)


def test_matar_de_verdad_a_mitad_de_la_escritura_deja_la_memoria_entera(entorno):
    mem.abrir('BTCUSD', entorno.destino)
    codigo = f'''
import os, signal, sys
sys.path.insert(0, {str(SCRIPTS)!r})
import X5V5_memoria as mem
from pathlib import Path
destino = Path({str(entorno.destino)!r})
mem.agregar_leccion('BTCUSD', 'Una lección escrita antes del corte.', 'prueba', destino)
os.replace = lambda *a, **k: os.kill(os.getpid(), signal.SIGKILL)
mem.agregar_leccion('BTCUSD', 'Esta lección se corta a medio escribir.', 'prueba', destino)
'''
    assert subprocess.run([sys.executable, '-c', codigo]).returncode == -signal.SIGKILL
    m = entorno.memoria()
    assert [x['id'] for x in m['lecciones']] == ['L001', 'L002', 'L003', 'L004']
    assert m['lecciones'][-1]['texto'] == 'Una lección escrita antes del corte.'
    assert list((entorno.destino / 'BTCUSD').glob('.memoria.json.*.tmp'))   # quedó el temporal del corte
    assert mem.agregar_leccion('BTCUSD', 'Esta se escribe después del corte.', 'prueba', entorno.destino) == 'L005'
    assert not list((entorno.destino / 'BTCUSD').glob('.memoria.json.*.tmp'))


def test_una_memoria_corrupta_no_se_reemplaza(entorno):
    ruta = mem.ruta_de('BTCUSD', entorno.destino)
    ruta.write_text('{"version": 1, "lecciones": [', encoding='utf-8')
    with pytest.raises(mem.MemoriaCorrupta):
        mem.abrir('BTCUSD', entorno.destino)
    assert ruta.read_text(encoding='utf-8') == '{"version": 1, "lecciones": ['


# ─── Retirar una hipótesis mal formulada (`[X5V5-F10b]`) ─────────────────────────────────────────

RAZON = 'Creí que el tope de OA actuaba y en esta corrida nunca llegó a actuar.'


def con_tres(entorno):
    """H000 de base (-1,9), H001 la mejor (-1,0) y H002 peor (-2,5)."""
    entorno.iteracion_completa('H000', -1.90, valor_final=1091.0, peor_caida=0.889)
    entorno.iteracion_completa('H001', -1.00, valor_final=2000.0, peor_caida=0.5)
    entorno.iteracion_completa('H002', -2.50, valor_final=900.0, peor_caida=0.9)


def test_una_retirada_sale_de_la_mejor_la_frontera_y_la_tabla_pero_su_carpeta_queda(entorno):
    con_tres(entorno)
    assert entorno.memoria()['mejor']['hipotesis'] == 'H001'
    r = mem.retirar('BTCUSD', 'H001', RAZON, destino=entorno.destino)
    assert (r['mejor'], r['era_la_mejor']) == ('H000', True)
    m = entorno.memoria()
    assert m['mejor']['hipotesis'] == 'H000' and 'H001' not in m['frontera'] and 'H001' not in m['quemadas']
    assert m['hipotesis']['H001']['retirada']['razon'] == RAZON and m['hipotesis']['H001']['retirada']['era_la_mejor']
    assert (entorno.destino / 'BTCUSD' / 'H001' / 'corrida.json').exists()   # no se borra nada
    texto = mem.texto_estado(m, entorno.reanudar())
    assert 'Mejor: H000' in texto and f'H001: {RAZON}' in texto and 'Retiradas' in texto
    tabla = [l for l in texto.splitlines() if l.startswith('H00')]
    assert [l.split()[0] for l in tabla] == ['H000', 'H002']   # la retirada no está en la tabla que ve el formulador


def test_reanudar_no_revive_una_retirada_ni_deja_que_bloquee_o_repita_su_id(entorno):
    con_tres(entorno)
    mem.retirar('BTCUSD', 'H001', RAZON, destino=entorno.destino)
    for _ in range(2):   # reanudar copia el disco a la memoria: dos veces no la trae de vuelta
        r = entorno.reanudar()
    assert (r.siguiente, r.hipotesis) == ('formular', 'H003')
    m = entorno.memoria()
    assert m['hipotesis']['H001'].get('retirada') and m['mejor']['hipotesis'] == 'H000'
    mem.recalcular('BTCUSD', destino=entorno.destino)   # volver a leer las corridas tampoco la trae de vuelta
    assert entorno.memoria()['mejor']['hipotesis'] == 'H000'


def test_una_hipotesis_abierta_que_se_retira_ya_no_bloquea_formular_otra(entorno):
    entorno.iteracion_completa('H000', -1.90, valor_final=1091.0, peor_caida=0.889)
    entorno.escribir_hipotesis('H001')
    mem.registrar_formulada('BTCUSD', 'H001', entorno.destino, entorno.hipotesis)
    assert entorno.reanudar().siguiente == 'correr'
    mem.retirar('BTCUSD', 'H001', RAZON, destino=entorno.destino)
    r = entorno.reanudar()
    assert (r.siguiente, r.hipotesis) == ('formular', 'H002')


def test_las_lecciones_que_nacieron_solo_de_la_retirada_dejan_de_verse(entorno):
    con_tres(entorno)
    solo = mem.agregar_leccion('BTCUSD', 'El tope de OA protege más de lo que cuesta.', 'BTCUSD H001', entorno.destino)
    mezcla = mem.agregar_leccion('BTCUSD', 'Δ de 7 días rinde más que 24 horas.', 'BTCUSD H001 y H002', entorno.destino)
    aparte = mem.agregar_leccion('BTCUSD', 'Con más semillas el puntaje es más estable.', 'BTCUSD H002', entorno.destino)
    r = mem.retirar('BTCUSD', 'H001', RAZON, destino=entorno.destino)
    assert r['lecciones'] == [solo] and r['revisar'] == [mezcla]
    texto = mem.texto_estado(entorno.memoria(), entorno.reanudar())
    assert 'tope de OA protege' not in texto
    assert 'Δ de 7 días rinde' in texto and 'Con más semillas' in texto and 'L001 (X5V4-P1)' in texto   # las demás siguen
    assert aparte in texto
    mem.reponer('BTCUSD', 'H001', entorno.destino)
    r = mem.retirar('BTCUSD', 'H001', RAZON, lecciones=(mezcla,), destino=entorno.destino)
    assert r['lecciones'] == [solo, mezcla] and r['revisar'] == []


def test_reponer_deja_todo_como_estaba(entorno):
    con_tres(entorno)
    leccion = mem.agregar_leccion('BTCUSD', 'El tope de OA protege más de lo que cuesta.', 'BTCUSD H001', entorno.destino)
    mem.retirar('BTCUSD', 'H001', RAZON, destino=entorno.destino)
    assert mem.reponer('BTCUSD', 'H001', entorno.destino) == 'H001'
    m = entorno.memoria()
    assert 'retirada' not in m['hipotesis']['H001'] and m['mejor']['hipotesis'] == 'H001'
    assert not any('retirada' in x for x in m['lecciones'])
    assert leccion in mem.texto_estado(m, entorno.reanudar())


def test_retirar_la_unica_hipotesis_deja_el_mapa_sin_mejor(entorno):
    entorno.iteracion_completa('H000', -1.90, valor_final=1091.0, peor_caida=0.889)
    mem.retirar('BTCUSD', 'H000', RAZON, destino=entorno.destino)
    m = entorno.memoria()
    assert m['mejor'] is None and m['frontera'] == []
    assert 'Mejor: ninguna' in mem.texto_estado(m, entorno.reanudar())


def test_no_se_retira_sin_razon_lo_que_no_existe_ni_dos_veces(entorno):
    con_tres(entorno)
    with pytest.raises(ValueError, match='razón es muy corta'):
        mem.retirar('BTCUSD', 'H001', 'ok', destino=entorno.destino)
    with pytest.raises(ValueError, match='no está en la memoria'):
        mem.retirar('BTCUSD', 'H099', RAZON, destino=entorno.destino)
    with pytest.raises(ValueError, match='no existen las lecciones'):
        mem.retirar('BTCUSD', 'H001', RAZON, lecciones=('L999',), destino=entorno.destino)
    assert 'retirada' not in entorno.memoria()['hipotesis']['H001']   # un error no deja nada a medias
    mem.retirar('BTCUSD', 'H001', RAZON, destino=entorno.destino)
    with pytest.raises(ValueError, match='ya está retirada'):
        mem.retirar('BTCUSD', 'H001', RAZON, destino=entorno.destino)
    with pytest.raises(ValueError, match='no está retirada'):
        mem.reponer('BTCUSD', 'H002', entorno.destino)


def test_lo_formulado_sobre_una_retirada_se_marca_para_reformular(entorno):
    con_tres(entorno)
    m = mem.abrir('BTCUSD', entorno.destino)
    m['hipotesis']['H002']['compara_con'] = 'H001'   # H002 se formuló copiando a H001
    mem._escribir(m, entorno.destino)
    assert mem.sobre_retirada(entorno.memoria()) == {}
    mem.retirar('BTCUSD', 'H001', RAZON, destino=entorno.destino)
    m = entorno.memoria()
    assert mem.sobre_retirada(m) == {'H002': 'H001'}   # H000 viene de nadie: no entra
    assert 'Formuladas sobre una retirada, a reformular: H002 (sobre H001)' in mem.texto_estado(m, entorno.reanudar())


def test_si_la_mejor_viene_de_una_retirada_el_estado_dice_que_se_reformula(entorno):
    entorno.iteracion_completa('H000', -1.90, valor_final=1091.0, peor_caida=0.889)
    entorno.iteracion_completa('H001', -2.50, valor_final=900.0, peor_caida=0.9)
    entorno.iteracion_completa('H002', -1.00, valor_final=2000.0, peor_caida=0.5)   # la mejor
    m = mem.abrir('BTCUSD', entorno.destino)
    m['hipotesis']['H002']['compara_con'] = 'H001'
    mem._escribir(m, entorno.destino)
    mem.retirar('BTCUSD', 'H001', RAZON, destino=entorno.destino)
    texto = mem.texto_estado(entorno.memoria(), entorno.reanudar())
    assert 'Reformular: la mejor (H002) se formuló sobre H001, que está retirada' in texto
    assert 'Formuladas sobre una retirada' not in texto   # la mejor no se repite en la otra línea


def test_las_corridas_en_disco_dejan_fuera_a_las_retiradas_salvo_que_se_pidan(entorno):
    con_tres(entorno)
    mem.retirar('BTCUSD', 'H002', RAZON, destino=entorno.destino)
    assert [c.name for c in mt.corridas('BTCUSD', entorno.destino)] == ['H000', 'H001']
    assert [c.name for c in mt.corridas('BTCUSD', entorno.destino, con_retiradas=True)] == ['H000', 'H001', 'H002']
    assert set(mt.retiradas('BTCUSD', entorno.destino)) == {'H002'}


# ─── Retirar las repetidas (`[X5V5-F12]`) ────────────────────────────────────────────────────────

def con_repetidas(entorno):
    """H000 y H001 idénticas, H002 distinta y H003 parecida a ellas (con peor puntaje)."""
    entorno.iteracion_completa('H000', -1.00, valor_final=2000.0, peor_caida=0.5)
    entorno.iteracion_completa('H001', -1.00, valor_final=2000.0, peor_caida=0.5)
    entorno.iteracion_completa('H002', -2.50, valor_final=900.0, peor_caida=0.9)
    entorno.iteracion_completa('H003', -1.01, valor_final=2010.0, peor_caida=0.503)


def test_entre_idénticas_queda_la_de_id_mas_reciente_y_entre_parecidas_la_de_mejor_puntaje(entorno):
    con_repetidas(entorno)
    # H000 y H001 son idénticas: queda H001, la última. H003 es parecida y peor: se va aunque sea la más nueva.
    assert mem.repetidas(entorno.memoria()) == {'H000': 'H001', 'H003': 'H001'}
    assert mem.repetidas(entorno.memoria(), solo='H002') == {}


def test_entre_parecidas_queda_la_de_mejor_puntaje_sea_la_vieja_o_la_nueva(entorno):
    entorno.iteracion_completa('H000', -1.00, valor_final=2000.0, peor_caida=0.5)
    entorno.iteracion_completa('H001', -0.99, valor_final=2005.0, peor_caida=0.5)   # parecida y un poco mejor
    entorno.iteracion_completa('H002', -1.00, valor_final=2000.0, peor_caida=0.5)   # idéntica a H000
    assert mem.repetidas(entorno.memoria()) == {'H000': 'H001', 'H002': 'H001'}
    m = mem.abrir('BTCUSD', entorno.destino)
    m['hipotesis']['H001']['corrida']['metricas']['puntaje'] = -1.01   # ahora la peor del grupo
    assert mem.repetidas(m) == {'H000': 'H002', 'H001': 'H002'}   # H000 y H002 siguen idénticas: queda la última


def test_una_cadena_de_parecidos_no_arrastra_a_la_que_ya_se_ve_distinta_de_la_que_queda(entorno):
    entorno.iteracion_completa('H000', -1.00, valor_final=2000.0, peor_caida=0.5)
    entorno.iteracion_completa('H001', -1.00, valor_final=2015.0, peor_caida=0.5)   # a menos de 1 % de H000 y de H002
    entorno.iteracion_completa('H002', -1.00, valor_final=2030.0, peor_caida=0.5)   # a 1,5 % de H000
    assert mem.repetidas(entorno.memoria()) == {'H001': 'H002'}   # H000 se ve distinta de la que queda y se queda


def test_dos_puntos_juntos_en_el_plano_pero_con_otro_puntaje_no_se_repiten(entorno):
    entorno.iteracion_completa('H000', -1.00, valor_final=2000.0, peor_caida=0.5)
    entorno.iteracion_completa('H001', -1.40, valor_final=2000.0, peor_caida=0.5)   # igual en el plano, otro error estándar
    assert mem.repetidas(entorno.memoria()) == {}


def test_una_quemada_no_repite_a_una_que_no_se_quemo(entorno):
    entorno.iteracion_completa('H000', -1.00, valor_final=2000.0, peor_caida=0.5)
    entorno.iteracion_completa('H001', -1.00, valor_final=2000.0, peor_caida=0.5, quemada=True)
    assert mem.repetidas(entorno.memoria()) == {}


def test_retirar_las_repetidas_deja_la_razon_borra_su_carpeta_y_no_marca_lecciones(entorno):
    con_repetidas(entorno)
    leccion = mem.agregar_leccion('BTCUSD', 'El tope de OA protege más de lo que cuesta.', 'BTCUSD H000', entorno.destino)
    assert mem.retirar_repetidas('BTCUSD', entorno.destino) == {'H000': 'H001', 'H003': 'H001'}
    m = entorno.memoria()
    r = m['hipotesis']['H000']['retirada']
    assert r['repetida_de'] == 'H001' and r['razon'].startswith('repetida de H001') and 'idénticas' in r['razon']
    assert r['lecciones'] == [] and 'parecidas' in m['hipotesis']['H003']['retirada']['razon']
    assert not any('retirada' in x for x in m['lecciones'])   # lo que enseñaba H000 sigue valiendo
    assert r['carpeta_borrada'] and not (entorno.destino / 'BTCUSD' / 'H000').exists()   # sin corrida; queda su .py y su línea
    assert not (entorno.destino / 'BTCUSD' / 'H003').exists() and (entorno.destino / 'BTCUSD' / 'H001' / 'corrida.json').exists()
    assert (entorno.hipotesis / 'BTCUSD' / 'H000.py').exists() and m['hipotesis']['H000']['corrida']['metricas']['valor_final']
    assert entorno.reanudar().avisos == []   # una repetida sin carpeta no es una corrida faltante
    assert m['mejor']['hipotesis'] == 'H001'   # la mejor era H000 o H001, idénticas: queda la última
    assert mem.repetidas(m) == {}   # una segunda pasada no encuentra nada
    texto = mem.texto_estado(m, entorno.reanudar())
    assert 'Repetidas (' in texto and 'H000 (de H001)' in texto and 'H003 (de H001)' in texto
    assert 'Retiradas (supuesto falso' not in texto and leccion in texto
    assert [l.split()[0] for l in texto.splitlines() if l.startswith('H00')] == ['H001', 'H002']


def test_simular_las_repetidas_no_escribe_nada(entorno):
    con_repetidas(entorno)
    antes = mem.ruta_de('BTCUSD', entorno.destino).read_bytes()
    assert mem.retirar_repetidas('BTCUSD', entorno.destino, simular=True) == {'H000': 'H001', 'H003': 'H001'}
    assert mem.ruta_de('BTCUSD', entorno.destino).read_bytes() == antes


def test_con_solo_se_retira_dentro_del_grupo_de_esa_hipotesis(entorno):
    entorno.iteracion_completa('H000', -1.00, valor_final=2000.0, peor_caida=0.5)
    entorno.iteracion_completa('H001', -1.00, valor_final=2000.0, peor_caida=0.5)
    entorno.iteracion_completa('H002', -2.50, valor_final=900.0, peor_caida=0.9)
    entorno.iteracion_completa('H003', -2.50, valor_final=900.0, peor_caida=0.9)
    assert mem.retirar_repetidas('BTCUSD', entorno.destino, solo='H003') == {'H002': 'H003'}
    assert set(mt.retiradas('BTCUSD', entorno.destino)) == {'H002'}   # el grupo de H000 y H001 espera el visto bueno
    assert mem.repetidas(entorno.memoria(), solo='H099') == {}


def test_con_solo_una_nueva_peor_que_una_parecida_se_retira_ella_y_no_las_viejas(entorno):
    entorno.iteracion_completa('H000', -1.00, valor_final=2000.0, peor_caida=0.5)
    entorno.iteracion_completa('H001', -1.00, valor_final=2000.0, peor_caida=0.5)   # grupo viejo, idéntico a H000
    entorno.iteracion_completa('H002', -1.01, valor_final=2010.0, peor_caida=0.5)   # la nueva: parecida y peor
    assert mem.repetidas(entorno.memoria(), solo='H002') == {'H002': 'H001'}   # H000 espera el visto bueno


def test_h000_no_esta_exenta_y_una_repetida_sin_carpeta_no_se_repone(entorno):
    entorno.iteracion_completa('H000', -1.00, valor_final=2000.0, peor_caida=0.5)
    entorno.iteracion_completa('H001', -1.00, valor_final=2000.0, peor_caida=0.5)
    mem.retirar_repetidas('BTCUSD', entorno.destino)
    assert set(mt.retiradas('BTCUSD', entorno.destino)) == {'H000'}
    with pytest.raises(ValueError, match='su carpeta de corrida se borró'):
        mem.reponer('BTCUSD', 'H000', entorno.destino)
    assert entorno.memoria()['hipotesis']['H000']['retirada']['repetida_de'] == 'H001'   # un error no deja nada a medias


def test_las_carpetas_de_repetidas_ya_retiradas_que_sobran_se_borran_en_la_proxima_pasada(entorno):
    con_repetidas(entorno)
    m = mem.abrir('BTCUSD', entorno.destino)   # como se retiraban antes de `[X5V5-F13]`: marca, pero la carpeta queda
    for h in ('H000', 'H003'):
        mem._retirar(m, h, f'repetida de H001 en la forma anterior.', repetida_de='H001')
    mem._decidir_mejor(m)
    mem._escribir(m, entorno.destino)
    assert mem.carpetas_de_repetidas(entorno.memoria(), 'BTCUSD', entorno.destino) == ['H000', 'H003']
    assert mem.retirar_repetidas('BTCUSD', entorno.destino, simular=True) == {}
    assert (entorno.destino / 'BTCUSD' / 'H000').exists()                       # simular no borra
    assert mem.retirar_repetidas('BTCUSD', entorno.destino) == {}               # nada nuevo que retirar...
    assert not (entorno.destino / 'BTCUSD' / 'H000').exists() and not (entorno.destino / 'BTCUSD' / 'H003').exists()
    assert (entorno.destino / 'BTCUSD' / 'H001').exists() and (entorno.destino / 'BTCUSD' / 'H002').exists()
    assert entorno.memoria()['hipotesis']['H003']['retirada']['carpeta_borrada'] and entorno.reanudar().avisos == []


def test_lo_formulado_sobre_una_repetida_no_se_marca_para_reformular(entorno):
    entorno.iteracion_completa('H000', -1.00, valor_final=2000.0, peor_caida=0.5)
    entorno.iteracion_completa('H001', -1.00, valor_final=2000.0, peor_caida=0.5)
    entorno.iteracion_completa('H002', -2.50, valor_final=900.0, peor_caida=0.9)
    m = mem.abrir('BTCUSD', entorno.destino)
    m['hipotesis']['H002']['compara_con'] = 'H000'
    mem._escribir(m, entorno.destino)
    mem.retirar_repetidas('BTCUSD', entorno.destino)   # H000 queda como repetida de H001
    m = entorno.memoria()
    assert mem.sobre_retirada(m) == {}
    assert 'Reformular' not in mem.texto_estado(m, entorno.reanudar())


def test_no_se_repite_a_una_hipotesis_que_no_esta_vigente_ni_a_si_misma(entorno):
    con_repetidas(entorno)
    m = mem.abrir('BTCUSD', entorno.destino)
    with pytest.raises(ValueError, match='no puede repetir'):
        mem._retirar(m, 'H000', 'repetida de H000 que no existe.', repetida_de='H000')
    with pytest.raises(ValueError, match='no puede repetir'):
        mem._retirar(m, 'H000', 'repetida de H099 que no existe.', repetida_de='H099')


def test_la_linea_de_comandos_simula_y_retira_las_repetidas(entorno, capsys):
    con_repetidas(entorno)
    assert mem.main(comando(entorno, 'repetidas', '--simular')) == 0
    salida = capsys.readouterr().out
    assert '2 repetidas (simulación, no se retiró nada) de 4 vigentes' in salida and 'H000 -> H001' in salida
    assert mt.retiradas('BTCUSD', entorno.destino) == {}
    assert mem.main(comando(entorno, 'repetidas')) == 0
    assert '2 repetidas retiradas de 4 vigentes' in capsys.readouterr().out
    assert set(mt.retiradas('BTCUSD', entorno.destino)) == {'H000', 'H003'}


# ─── Solo las 8 mejores (`[X5V5-F13]`) ───────────────────────────────────────────────────────────

def con_diez(entorno):
    """H000 a H009 con puntajes y valores finales distintos (H009 la mejor, H000 la peor): ninguna se repite."""
    for k in range(10):
        entorno.iteracion_completa(f'H{k:03d}', -2.0 + k * 0.3, valor_final=1000.0 + 500 * k, peor_caida=0.9 - 0.05 * k)


def test_las_que_quedan_fuera_de_las_8_pierden_la_carpeta_pero_no_su_archivo_ni_su_linea(entorno):
    con_diez(entorno)
    assert mem.fuera_de_las_8(entorno.memoria()) == {'H001': 9, 'H000': 10}
    assert mem.descartar_fuera_de_las_8('BTCUSD', entorno.destino) == {'H001': 9, 'H000': 10}
    m = entorno.memoria()
    for h in ('H000', 'H001'):
        assert not (entorno.destino / 'BTCUSD' / h).exists()                        # la corrida se borró
        assert (entorno.hipotesis / 'BTCUSD' / f'{h}.py').exists()                 # su archivo queda
        e = m['hipotesis'][h]
        assert e['descartada']['puesto'] in (9, 10) and e['corrida']['metricas']['valor_final'] and e['analisis']   # y su línea
    assert (entorno.destino / 'BTCUSD' / 'H002' / 'corrida.json').exists()
    assert m['mejor']['hipotesis'] == 'H009' and 'H000' not in m['frontera']
    assert [c.name for c in mt.corridas('BTCUSD', entorno.destino)] == [f'H{k:03d}' for k in range(2, 10)]
    assert set(mt.descartadas('BTCUSD', entorno.destino)) == {'H000', 'H001'}


def test_reanudar_no_da_por_faltantes_ni_revive_a_las_descartadas_ni_repite_su_id(entorno):
    con_diez(entorno)
    mem.descartar_fuera_de_las_8('BTCUSD', entorno.destino)
    for _ in range(2):
        r = entorno.reanudar()
    assert (r.siguiente, r.hipotesis, r.avisos) == ('formular', 'H010', [])
    assert entorno.memoria()['hipotesis']['H000'].get('descartada')
    mem.recalcular('BTCUSD', destino=entorno.destino)
    assert entorno.memoria()['mejor']['hipotesis'] == 'H009'


def test_el_estado_lista_las_8_en_la_tabla_y_las_demas_aparte_con_su_idea(entorno):
    con_diez(entorno)
    mem.descartar_fuera_de_las_8('BTCUSD', entorno.destino)
    texto = mem.texto_estado(entorno.memoria(), entorno.reanudar())
    tabla = [l.split()[0] for l in texto.splitlines() if l.startswith('H0') and 'puesto' not in l]
    assert tabla == [f'H{k:03d}' for k in range(2, 10)]
    assert 'Fuera de las 8 mejores' in texto and f'{"H000":<10}puesto 10' in texto and 'Cambio de prueba de H000.' in texto


def test_simular_el_descarte_no_borra_ni_escribe_nada(entorno):
    con_diez(entorno)
    antes = mem.ruta_de('BTCUSD', entorno.destino).read_bytes()
    assert mem.descartar_fuera_de_las_8('BTCUSD', entorno.destino, simular=True) == {'H001': 9, 'H000': 10}
    assert mem.ruta_de('BTCUSD', entorno.destino).read_bytes() == antes
    assert (entorno.destino / 'BTCUSD' / 'H000' / 'corrida.json').exists()


def test_con_8_o_menos_no_se_descarta_nada(entorno):
    for k in range(8):
        entorno.iteracion_completa(f'H{k:03d}', -2.0 + k * 0.3, valor_final=1000.0 + 500 * k, peor_caida=0.9 - 0.05 * k)
    assert mem.descartar_fuera_de_las_8('BTCUSD', entorno.destino) == {}
    assert len(mt.corridas('BTCUSD', entorno.destino)) == 8


def test_un_corte_entre_la_marca_y_el_borrado_deja_la_carpeta_fuera_de_todo_y_se_borra_la_proxima_vez(entorno, monkeypatch):
    con_diez(entorno)

    def cortar(*a, **k):
        raise Muerto()

    monkeypatch.setattr(mem, '_borrar_carpeta', cortar)
    with pytest.raises(Muerto):
        mem.descartar_fuera_de_las_8('BTCUSD', entorno.destino)
    assert (entorno.destino / 'BTCUSD' / 'H000' / 'corrida.json').exists()          # la carpeta sigue...
    assert [c.name for c in mt.corridas('BTCUSD', entorno.destino)] == [f'H{k:03d}' for k in range(2, 10)]   # ...pero no cuenta
    monkeypatch.undo()
    assert mem.descartar_fuera_de_las_8('BTCUSD', entorno.destino) == {}             # ya no hay nada nuevo que marcar
    assert not (entorno.destino / 'BTCUSD' / 'H000').exists() and not (entorno.destino / 'BTCUSD' / 'H001').exists()


def test_primero_se_retiran_las_repetidas_y_despues_se_eligen_las_8(entorno):
    for k in range(8):
        entorno.iteracion_completa(f'H{k:03d}', -2.0 + k * 0.3, valor_final=1000.0 + 500 * k, peor_caida=0.9 - 0.05 * k)
    entorno.iteracion_completa('H008', -2.0, valor_final=1000.0, peor_caida=0.9)   # idéntica a H000
    assert mem.fuera_de_las_8(entorno.memoria()) != {}                              # contada como 9.ª, H000 saldría
    mem.retirar_repetidas('BTCUSD', entorno.destino)
    assert set(mt.retiradas('BTCUSD', entorno.destino)) == {'H000'}
    assert mem.fuera_de_las_8(entorno.memoria()) == {}                              # sin la repetida, las 8 son las que quedan


def test_una_descartada_no_bloquea_formular_ni_cuenta_para_repetidas(entorno):
    con_diez(entorno)
    mem.descartar_fuera_de_las_8('BTCUSD', entorno.destino)
    entorno.iteracion_completa('H010', -2.0, valor_final=1000.0, peor_caida=0.9)    # igual que la descartada H000
    assert mem.repetidas(entorno.memoria()) == {}                                   # una descartada ya no está en el mapa


def test_la_linea_de_comandos_simula_y_descarta(entorno, capsys):
    con_diez(entorno)
    assert mem.main(comando(entorno, 'descartar', '--simular')) == 0
    salida = capsys.readouterr().out
    assert '2 saldrían de las 8 mejores (simulación, no se borró nada' in salida and 'H000: puesto 10' in salida
    assert (entorno.destino / 'BTCUSD' / 'H000').exists()
    assert mem.main(comando(entorno, 'descartar')) == 0
    assert '2 descartadas (carpeta borrada)' in capsys.readouterr().out
    assert not (entorno.destino / 'BTCUSD' / 'H000').exists()


def test_la_linea_de_comandos_retira_y_repone(entorno, capsys):
    con_tres(entorno)
    assert mem.main(comando(entorno, 'retirar', 'H001', '--razon', RAZON)) == 0
    salida = capsys.readouterr().out
    assert 'H001 retirada. Mejor ahora: H000 (la retirada era la mejor)' in salida and f'H001: {RAZON}' in salida
    assert mem.main(comando(entorno, 'retirar', 'H001', '--razon', RAZON)) == 1
    assert 'ya está retirada' in capsys.readouterr().err
    assert mem.main(comando(entorno, 'reponer', 'H001')) == 0
    assert 'H001 repuesta. Mejor ahora: H001' in capsys.readouterr().out


# ─── Línea de comandos ───────────────────────────────────────────────────────────────────────────

def comando(entorno, *args) -> list:
    return ['--activo', 'BTCUSD', '--destino', str(entorno.destino), '--hipotesis', str(entorno.hipotesis), *args]


def test_la_linea_de_comandos_muestra_el_estado_y_cierra_la_iteracion(entorno, capsys):
    entorno.escribir_hipotesis('H000')
    entorno.correr('H000', -1.9, valor_final=1091.0, peor_caida=0.889)
    assert mem.main(comando(entorno)) == 0
    texto = capsys.readouterr().out
    assert 'Mejor: H000' in texto and 'L001 (X5V4-P1)' in texto and 'Sigue: analizar H000' in texto
    assert mem.main(comando(entorno, 'analizar', 'H000', '--que-paso', 'Gana en los años que sube el precio.',
                            '--aprendizaje', 'Es la base de comparación.')) == 0
    assert 'Sigue: formular H001' in capsys.readouterr().out
    assert mem.main(comando(entorno, 'leccion', 'Una lección nueva con texto suficiente.', '--origen', 'H000')) == 0
    assert capsys.readouterr().out.strip() == 'L004'
    assert mem.main(comando(entorno, 'recalcular', '--criterio', '0')) == 0
    assert 'Mejor: H000' in capsys.readouterr().out


def test_la_linea_de_comandos_no_analiza_lo_que_no_esta_corrido(entorno, capsys):
    assert mem.main(comando(entorno, 'analizar', 'H000', '--que-paso', 'Un análisis largo.', '--aprendizaje', 'Un aprendizaje largo.')) == 1
    assert 'no tiene corrida registrada' in capsys.readouterr().err


# ─── Con una corrida de verdad ───────────────────────────────────────────────────────────────────

def test_con_una_corrida_real_lo_anotado_calza_y_no_se_abre_el_reservado(hipotesis, tmp_path, monkeypatch):
    salida = tmp_path / 'salida'
    final = correr(hipotesis, salida)
    abiertos = []
    original = pd.read_parquet
    monkeypatch.setattr(pd, 'read_parquet', lambda ruta, *a, **k: (abiertos.append(Path(ruta)), original(ruta, *a, **k))[1])
    r = mem.reanudar('BTCUSD', salida, hipotesis)
    assert (r.siguiente, r.hipotesis) == ('analizar', 'H000')
    assert abiertos and all('reservado' not in p.parts for p in abiertos)
    m = json.loads(mem.ruta_de('BTCUSD', salida).read_text(encoding='utf-8'))
    real = mt.de_corrida(final)
    anotado = m['hipotesis']['H000']['corrida']['metricas']
    assert anotado['puntaje'] == pytest.approx(real['puntaje']) and anotado['valor_final'] == pytest.approx(real['valor_final'])
    assert anotado['peor_caida'] == pytest.approx(real['peor_caida']) and anotado['por_anio'].keys() == {str(a) for a in real['por_anio']}
    assert m['hipotesis']['H000']['cambio'] == json.loads((final / 'corrida.json').read_text(encoding='utf-8'))['declaracion']['cambio']
    assert m['mejor']['hipotesis'] == 'H000' and m['frontera'] == ['H000']
