"""
[X5V5-C1] Datos del panel (scripts/X5V5_panel.py).

Corridas guardadas a mano (curva, eventos, corrida.json y memoria.json) con el resultado conocido: los archivos del panel
traen las mismas cifras que `X5V5_metricas`, una curva por día sin huecos y el texto de la memoria, todo de principio
a fin (`[X5V5-R1]`: no hay tramo apartado); un componente nuevo en `COMPONENTES` aparece solo.

    conda run -n revenAI python -m pytest tests/test_x5v5_panel.py -q
"""

import fcntl
import json
import sys
import threading
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import config as gc  # noqa: E402
import X5V5_activos as activos  # noqa: E402
import X5V5_metricas as mt  # noqa: E402
import X5V5_panel as pn  # noqa: E402

HORAS = 24 * 40


@pytest.fixture(autouse=True)
def sin_minimo_de_compras(monkeypatch):
    """Las cuentas de estas pruebas no tienen compras: el mínimo de compras al año (`[X5V5-F16]`) se prueba aparte."""
    monkeypatch.setattr(mt, 'MIN_COMPRAS_ANIO', 0)


def reglas(a=3.0, azar=False) -> dict:
    return {'n': {'inicial': 180, 'regla': 'Siempre 180 niveles'}, 'a': {'inicial': a, 'regla': f'Siempre {a:g} USD'},
            'factor_b': {'inicial': 0.5, 'regla': 'Siempre 0,5'}, 'perdida_max': {'inicial': 250.0, 'regla': 'Siempre 250 USD'},
            'delta_h': {'inicial': 168.0}, 'd': {'azar': azar, 'regla': 'Uniforme al azar' if azar else 'Grilla pareja'}}


def guardar(raiz: Path, hipotesis: str, valores, activo='BTCUSD', a=3.0, azar=False, variantes=None, analisis=None,
            columnas=None, partida=None, niveles=None) -> None:
    """Una corrida con la forma de lo que deja `X5V5_correr`, solo lo que leen las métricas y el panel."""
    carpeta = raiz / activo / hipotesis
    carpeta.mkdir(parents=True)
    valores = np.asarray(valores, float)
    ts = pd.date_range('2022-01-01', periods=len(valores), freq='h')
    pd.DataFrame({'ts': ts, 'valor': valores, 'n_oa': 1, 'perdida_max': 250.0, **(columnas or {})}).to_parquet(carpeta / 'curva.parquet')
    if niveles is not None:   # [(índice de hora, n_niveles)]
        pd.DataFrame({'ts_efectiva': [ts[i] for i, _ in niveles], 'n_niveles': [n for _, n in niveles]}).to_parquet(
            carpeta / 'actualizaciones.parquet')
    pd.DataFrame({'ts': ts[:1], 'evento': ['compra']}).to_parquet(carpeta / 'eventos.parquet')
    (carpeta / 'corrida.json').write_text(json.dumps({
        'activo': activo, 'partida': {'capital': 3000.0, 'nivel_riesgo': 10, **(partida or {})}, 'ts_quemado': None,
        'datos': {'corte': '2022-03-01 00:00:00'},
        'declaracion': {'cambio': f'cambio de {hipotesis}', 'mecanismo': 'm', 'comprobacion': 'c', 'reglas': reglas(a, azar)},
        **({'variantes': variantes} if variantes else {})}), encoding='utf-8')
    if analisis is not None:
        (carpeta / 'analisis.json').write_text(json.dumps(analisis), encoding='utf-8')


@pytest.fixture
def origen(tmp_path) -> Path:
    t = np.arange(HORAS)
    guardar(tmp_path, 'H000', 3000 + 2 * t - 600 * (t > 600) * (t < 800))     # sube, con una caída de ~20 %
    guardar(tmp_path, 'H001', 3000 + 1 * t)                                      # sube menos, sin caída
    guardar(tmp_path, 'H002', 3000 + 0.5 * t - 1500 * (t > 300))                 # peor que H001 en las dos medidas
    (tmp_path / 'BTCUSD' / 'memoria.json').write_text(json.dumps({
        'criterio': 4,
        'hipotesis': {'H000': {'cambio': 'la base', 'mecanismo': 'por qué', 'comprobacion': 'cómo', 'compara_con': None,
                               'paso': 'analizada', 'analisis': {'que_paso': 'subió', 'aprendizaje': 'base', 'sigue': 'H001'}},
                      'H001': {'cambio': 'solo Δ', 'compara_con': 'H000', 'paso': 'corrida'}}}), encoding='utf-8')
    return tmp_path


def leer(salida: Path, nombre: str):
    return json.loads((salida / 'datos' / nombre).read_text(encoding='utf-8'))


def test_salen_los_cuatro_archivos_y_son_json_valido(origen, tmp_path):
    salida = tmp_path / 'panel'
    rutas = pn.armar(origen, salida=salida)
    assert sorted(p.name for p in rutas) == ['curvas.json', 'hipotesis.json', 'meta.json', 'parametros.json']
    assert not list((salida / 'datos').glob('.*.tmp'))
    for nombre in ('meta.json', 'hipotesis.json', 'curvas.json', 'parametros.json'):
        leer(salida, nombre)


def test_las_cifras_calzan_con_las_metricas(origen, tmp_path):
    salida = tmp_path / 'panel'
    pn.armar(origen, salida=salida)
    filas = {h['hipotesis']: h for h in leer(salida, 'hipotesis.json')}
    m = mt.historial('BTCUSD', origen)
    assert list(filas) == ['H000', 'H001', 'H002']
    for h, fila in filas.items():
        for clave in ('valor_final', 'resultado', 'peor_caida', 'puntaje', 'caida_dias', 'max_oa', 'compras', 'costo_spread_usd'):
            assert fila[clave] == pytest.approx(m[h][clave])
        assert fila['recuperada'] == m[h]['recuperada'] and fila['quemada'] == m[h]['quemada']
        assert fila['por_anio'] == {str(a): pytest.approx(v) for a, v in m[h]['por_anio'].items()}
        assert fila['hasta'] == m[h]['hasta'].strftime('%Y-%m-%d')


def test_mejor_frontera_y_texto_de_la_memoria(origen, tmp_path):
    salida = tmp_path / 'panel'
    pn.armar(origen, salida=salida)
    meta = leer(salida, 'meta.json')['activos'][0]
    ev = mt.evaluar(mt.historial('BTCUSD', origen))
    assert meta['mejor'] == ev.mejor and meta['frontera'] == ev.frontera and meta['quemadas'] == []
    assert meta['capital'] == 3000.0 and meta['referencias'] == {'valor_final': 3000.0}
    assert meta['criterio']['version'] == 4
    filas = {h['hipotesis']: h for h in leer(salida, 'hipotesis.json')}
    assert filas['H000']['mejor'] == (ev.mejor == 'H000') and sum(h['mejor'] for h in filas.values()) == 1
    assert [h for h, f in filas.items() if f['en_frontera']] == [h for h in filas if h in ev.frontera]
    assert filas['H000']['que_paso'] == 'subió' and filas['H000']['sigue'] == 'H001'
    assert filas['H001']['compara_con'] == 'H000' and filas['H001']['cambio'] == 'solo Δ'
    assert filas['H002']['cambio'] == 'cambio de H002'      # sin memoria, sale lo declarado en la corrida
    assert filas['H002']['que_paso'] is None


def test_una_hipotesis_retirada_no_sale_en_el_panel_y_deja_de_poder_ser_la_mejor(origen, tmp_path):
    """`[X5V5-F10b]`: la marca está en `memoria.json`; su carpeta sigue en disco."""
    antes = tmp_path / 'antes'
    pn.armar(origen, salida=antes)
    mejor_antes = leer(antes, 'meta.json')['activos'][0]['mejor']
    assert mejor_antes in ('H000', 'H001')
    ruta = origen / 'BTCUSD' / 'memoria.json'
    memoria = json.loads(ruta.read_text(encoding='utf-8'))
    memoria['hipotesis'][mejor_antes] = {**memoria['hipotesis'][mejor_antes],
                                         'retirada': {'razon': 'supuesto falso', 'fecha': 'x', 'era_la_mejor': True, 'lecciones': []}}
    ruta.write_text(json.dumps(memoria), encoding='utf-8')
    salida = tmp_path / 'panel'
    pn.armar(origen, salida=salida)
    meta = leer(salida, 'meta.json')['activos'][0]
    assert mejor_antes not in {h['hipotesis'] for h in leer(salida, 'hipotesis.json')}
    assert mejor_antes not in {c['hipotesis'] for c in leer(salida, 'curvas.json')}
    assert meta['mejor'] != mejor_antes and mejor_antes not in meta['frontera'] + meta['quemadas']
    assert sorted(h['puesto'] for h in leer(salida, 'hipotesis.json')) == [1, 2]   # el orden se rehace sin ella
    assert (origen / 'BTCUSD' / mejor_antes / 'corrida.json').exists()


def test_las_curvas_son_diarias_sin_huecos_y_calzan_con_la_cuenta(origen, tmp_path):
    salida = tmp_path / 'panel'
    pn.armar(origen, salida=salida)
    curvas = {c['hipotesis']: c for c in leer(salida, 'curvas.json')}
    assert curvas['H000']['desde'] == '2022-01-01'
    h0 = pd.read_parquet(origen / 'BTCUSD' / 'H000' / 'curva.parquet').set_index('ts')['valor']
    dia = h0.resample('D').last()
    assert len(curvas['H000']['valor_final']) == len(dia) == 40
    assert curvas['H000']['valor_final'] == pytest.approx(dia.round(2).tolist())
    assert curvas['H000']['peor_caida'][-1] == pytest.approx(
        mt.COMPONENTES['peor_caida'].serie(h0.reset_index(), 3000.0).resample('D').max().iloc[-1], abs=1e-4)
    assert max(curvas['H001']['peor_caida']) == 0 and max(curvas['H000']['peor_caida']) > 0.1


def test_los_datos_traen_las_fechas_de_la_primera_a_la_ultima_vela(origen, tmp_path):
    salida = tmp_path / 'panel'
    pn.armar(origen, salida=salida)
    meta = leer(salida, 'meta.json')['activos'][0]
    assert meta['desde'] == '2022-01-01' and meta['hasta'] == '2022-02-09'
    assert not {'reservado_desde', 'corte', 'aprendizaje_hasta'} & set(meta)
    assert max(len(c['valor_final']) for c in leer(salida, 'curvas.json')) == 40


def test_el_panel_no_lee_una_carpeta_reservado_aunque_quede_de_una_corrida_anterior(origen, tmp_path, monkeypatch):
    (origen / 'BTCUSD' / 'H000' / 'reservado').mkdir()
    abiertos = []
    original = pd.read_parquet
    monkeypatch.setattr(pd, 'read_parquet', lambda ruta, *a, **k: (abiertos.append(Path(ruta)), original(ruta, *a, **k))[1])
    pn.armar(origen, salida=tmp_path / 'panel')
    assert abiertos and all('reservado' not in p.parts for p in abiertos)


def test_con_un_componente_nuevo_salen_su_serie_y_su_definicion(origen, tmp_path, monkeypatch):
    nuevo = mt.Componente('Máximo de OA', 'OA', 'min', lambda cv, capital: cv.set_index('ts')['valor'] * 0 + 1)
    monkeypatch.setitem(mt.COMPONENTES, 'max_oa', nuevo)
    salida = tmp_path / 'panel'
    pn.armar(origen, salida=salida)
    assert [c['clave'] for c in leer(salida, 'meta.json')['componentes']] == ['valor_final', 'peor_caida', 'max_oa']
    assert all('max_oa' in c and len(c['max_oa']) == 40 for c in leer(salida, 'curvas.json'))


def test_una_cuenta_quemada_termina_su_curva_y_queda_marcada(tmp_path):
    t = np.arange(HORAS)
    guardar(tmp_path, 'H000', 3000 + t)
    guardar(tmp_path, 'H001', np.maximum(3000 - 40 * t, 0)[:300])
    corrida = tmp_path / 'BTCUSD' / 'H001' / 'corrida.json'
    datos = json.loads(corrida.read_text(encoding='utf-8'))
    datos['ts_quemado'] = '2022-01-08 00:00:00'
    corrida.write_text(json.dumps(datos), encoding='utf-8')
    pn.armar(tmp_path, salida=tmp_path / 'panel')
    filas = {h['hipotesis']: h for h in leer(tmp_path / 'panel', 'hipotesis.json')}
    assert filas['H001']['quemada'] and not filas['H000']['quemada']
    assert leer(tmp_path / 'panel', 'meta.json')['activos'][0]['quemadas'] == ['H001']
    assert [c for c in leer(tmp_path / 'panel', 'curvas.json') if c['hipotesis'] == 'H001'][0]['valor_final'][-1] == 0


def test_sin_corridas_no_escribe_nada(tmp_path):
    assert pn.armar(tmp_path, salida=tmp_path / 'panel') == []
    assert not (tmp_path / 'panel' / 'datos').exists()   # el candado (`.panel.lock`) no es un dato


def test_con_la_corrida_real_de_la_mejor_calza_con_las_metricas():
    if not (pn.gc.CARPETA_X5_V5 / 'BTCUSD').exists():
        pytest.skip('BTCUSD no está corrido en este equipo')
    p = pn.armar_activo('BTCUSD')   # H000 ya no sale si no está entre las 8 mejores (`[X5V5-F13]`): se usa la mejor
    mejor = p['meta']['mejor']
    carpeta = pn.gc.CARPETA_X5_V5 / 'BTCUSD' / mejor
    fila = next(h for h in p['hipotesis'] if h['hipotesis'] == mejor)
    m = mt.de_corrida(carpeta)
    assert fila['valor_final'] == pytest.approx(m['valor_final']) and fila['peor_caida'] == pytest.approx(m['peor_caida'])
    curva = next(c for c in p['curvas'] if c['hipotesis'] == mejor)
    assert curva['valor_final'][-1] == pytest.approx(m['valor_final'], abs=0.01)
    assert p['meta']['hasta'] == m['hasta'].strftime('%Y-%m-%d')


# ─── [X5V5-C2] Qué falta publicar y una corrida que no se puede leer ─────────────────────────────

def pagina_de_prueba(tmp_path) -> Path:
    pagina = tmp_path / 'pagina'
    pagina.mkdir()
    for n in pn.ARCHIVOS_PAGINA:
        (pagina / n).write_text(f'contenido de {n}', encoding='utf-8')
    return pagina


def test_una_corrida_ilegible_queda_en_avisos_y_no_frena_a_las_demas(origen, tmp_path):
    (origen / 'BTCUSD' / 'H002' / 'corrida.json').write_text('{ esto no es json', encoding='utf-8')
    salida = tmp_path / 'panel'
    assert pn.main(['--origen', str(origen), '--salida', str(salida)]) == 0
    assert [h['hipotesis'] for h in leer(salida, 'hipotesis.json')] == ['H000', 'H001']
    assert [c['hipotesis'] for c in leer(salida, 'curvas.json')] == ['H000', 'H001']
    avisos = leer(salida, 'meta.json')['activos'][0]['avisos']
    assert [a['hipotesis'] for a in avisos] == ['H002'] and 'JSONDecodeError' in avisos[0]['error']


def test_arreglada_la_corrida_vuelve_a_entrar_en_la_siguiente_vuelta(origen, tmp_path):
    corrida = origen / 'BTCUSD' / 'H002' / 'corrida.json'
    bueno = corrida.read_text(encoding='utf-8')
    corrida.write_text('roto', encoding='utf-8')
    salida = tmp_path / 'panel'
    pn.armar(origen, salida=salida)
    corrida.write_text(bueno, encoding='utf-8')
    pn.armar(origen, salida=salida)
    assert [h['hipotesis'] for h in leer(salida, 'hipotesis.json')] == ['H000', 'H001', 'H002']
    assert leer(salida, 'meta.json')['activos'][0]['avisos'] == []


def test_si_todas_las_corridas_fallan_no_escribe_nada(origen, tmp_path):
    for h in ('H000', 'H001', 'H002'):
        (origen / 'BTCUSD' / h / 'corrida.json').write_text('roto', encoding='utf-8')
    assert pn.armar(origen, salida=tmp_path / 'panel') == []


def test_lo_que_no_cambio_no_se_reescribe_y_no_queda_pendiente(origen, tmp_path):
    salida, pagina = tmp_path / 'panel', pagina_de_prueba(tmp_path)
    archivos, estado = pn.archivos_panel(salida, pagina), salida / 'publicacion.json'
    pn.armar(origen, salida=salida)
    assert sorted(pn.pendientes(archivos, estado)) == sorted(archivos)     # nunca se publicó nada
    pn.marcar_publicado(archivos, estado, 'v1')
    antes = {a: r.stat().st_mtime_ns for a, r in archivos.items()}
    pn.armar(origen, salida=salida)                                         # mismos datos: ni siquiera se reescriben
    assert pn.pendientes(archivos, estado) == []
    assert {a: r.stat().st_mtime_ns for a, r in archivos.items()} == antes


def test_una_corrida_nueva_deja_pendientes_solo_los_datos_y_la_publicacion_los_limpia(origen, tmp_path):
    salida, pagina = tmp_path / 'panel', pagina_de_prueba(tmp_path)
    archivos, estado = pn.archivos_panel(salida, pagina), salida / 'publicacion.json'
    pn.armar(origen, salida=salida)
    pn.marcar_publicado(archivos, estado, 'v1')
    guardar(origen, 'H003', 3000 + 3 * np.arange(HORAS))                   # termina otra corrida
    pn.armar(origen, salida=salida)
    pendiente = pn.pendientes(archivos, estado)
    assert set(pendiente) >= {'datos/hipotesis.json', 'datos/curvas.json'}
    assert not set(pendiente) & set(pn.ARCHIVOS_PAGINA)
    assert 'H003' in {h['hipotesis'] for h in leer(salida, 'hipotesis.json')}
    pn.armar(origen, salida=salida)                                         # si la publicación falló, no se anotó: sigue pendiente
    assert set(pn.pendientes(archivos, estado)) == set(pendiente)
    pn.marcar_publicado(archivos, estado, 'v2')
    assert pn.pendientes(archivos, estado) == []
    assert json.loads(estado.read_text(encoding='utf-8'))['version'] == 'v2'


def test_la_pagina_cambiada_tambien_queda_pendiente(origen, tmp_path):
    salida, pagina = tmp_path / 'panel', pagina_de_prueba(tmp_path)
    archivos, estado = pn.archivos_panel(salida, pagina), salida / 'publicacion.json'
    pn.armar(origen, salida=salida)
    pn.marcar_publicado(archivos, estado, 'v1')
    (pagina / 'panel.js').write_text('otro', encoding='utf-8')
    assert pn.pendientes(archivos, estado) == ['panel.js']


def test_la_linea_de_comandos_dice_que_publicar_y_anota_lo_publicado(origen, tmp_path, capsys):
    salida = tmp_path / 'panel'
    assert pn.main(['--origen', str(origen), '--salida', str(salida)]) == 0
    texto = capsys.readouterr().out
    assert 'publish_files' in texto and '"as": "datos/curvas.json"' in texto and pn.SLUG_PANEL in texto
    assert pn.main(['publicado', '--salida', str(salida)]) == 1                 # sin versión no anota nada
    assert pn.main(['publicado', '--version', 'v9', '--salida', str(salida)]) == 0
    capsys.readouterr()
    assert pn.main(['pendiente', '--salida', str(salida)]) == 0
    assert 'Nada que publicar' in capsys.readouterr().out


# ─── Confiabilidad de la ganadora ([X5V5-C3]) ────────────────────────────────────────────────────

def kpi(promedio, desvio, n, a=3.0, tol=0.10) -> dict:
    """El bloque `confiabilidad` de `analisis.json` de una hipótesis que corrió `n` semillas de una combinación."""
    ee = desvio / n ** 0.5
    ganadora = mt.confiabilidad(np.linspace(-1, 1, n) / np.linspace(-1, 1, n).std(ddof=1) * desvio + promedio, tol)
    assert ganadora['ee'] == pytest.approx(ee)
    return {'tol': tol, 'combinacion': 0, 'segunda': None,
            'opciones': {'n': 180, 'a': a, 'factor_b': 0.5, 'perdida_max': 250.0, 'delta_h': 168.0, 'd': None},
            'ganadora': {**ganadora, 'valor_final': {'promedio': 2400.0, 'desvio': 900.0}, 'peor_caida': {'promedio': 0.8, 'desvio': 0.05}}}


def con_semillas(raiz, h, valores, a=3.0, azar=True, n=20, desvio=0.6, promedio=-1.1, **extra):
    k = kpi(promedio, desvio, n, a)
    guardar(raiz, h, valores, a=a, azar=azar, variantes={'semillas_por_combinacion': n, 'opciones': k['opciones'], 'puntaje_promedio': promedio},
            analisis={'semillas_por_combinacion': n, 'confiabilidad': k, **extra})


def hipotesis_de(tmp_path, origen):
    pn.armar(origen, salida=tmp_path / 'panel')
    return {h['hipotesis']: h for h in leer(tmp_path / 'panel', 'hipotesis.json')}


def test_sin_semillas_el_panel_dice_una_sola_corrida(origen, tmp_path):
    filas = hipotesis_de(tmp_path, origen)
    assert filas['H000']['confiabilidad'] == {'una_corrida': True}
    assert filas['H002']['confiabilidad'] == {'una_corrida': True}


def test_una_hipotesis_con_variantes_sin_semillas_tambien_es_una_sola_corrida(tmp_path):
    t = np.arange(HORAS)
    guardar(tmp_path, 'H000', 3000 + t, variantes={'semillas_por_combinacion': 1, 'puntaje_promedio': -0.5},
            analisis={'semillas_por_combinacion': 1, 'confiabilidad': None})
    assert hipotesis_de(tmp_path, tmp_path)['H000']['confiabilidad'] == {'una_corrida': True}


def test_con_semillas_trae_el_kpi_con_la_cuenta_de_cada_numero(tmp_path):
    t = np.arange(HORAS)
    con_semillas(tmp_path, 'H000', 3000 + t)
    c = hipotesis_de(tmp_path, tmp_path)['H000']['confiabilidad']
    g = c['ganadora']
    assert c['una_corrida'] is False and c['tol'] == 0.10 and c['antes'] == []
    assert g['n'] == 20 and g['promedio'] == pytest.approx(-1.1) and g['desvio'] == pytest.approx(0.6)
    assert g['ee'] == pytest.approx(0.6 / 20 ** 0.5) and g['t'] == pytest.approx(0.10 / g['ee']) and g['grados_libertad'] == 19
    assert g['suma'] == pytest.approx(-22.0) and g['suma_cuadrados'] == pytest.approx(0.36 * 19)
    assert 0 < g['confiabilidad'] < 1 and g['semillas_para_confiable'] > 20


def test_si_profundiza_la_combinacion_de_otra_va_junto_a_lo_que_esa_tenia(tmp_path):
    t = np.arange(HORAS)
    guardar(tmp_path, 'H000', 3000 + t, azar=False)                             # misma combinación, pero con grilla
    con_semillas(tmp_path, 'H001', 3000 + t, n=20, desvio=0.6, promedio=-1.1)
    con_semillas(tmp_path, 'H002', 3000 + t, a=4.0, n=20)                       # otra decisión
    con_semillas(tmp_path, 'H003', 3000 + t, n=150, desvio=0.6, promedio=-1.2)  # profundiza H001
    filas = hipotesis_de(tmp_path, tmp_path)
    assert filas['H001']['confiabilidad']['antes'] == [], 'H000 tiene los mismos valores pero sin azar: no es la misma combinación'
    assert filas['H002']['confiabilidad']['antes'] == []
    antes = filas['H003']['confiabilidad']['antes']
    assert [a['hipotesis'] for a in antes] == ['H001']
    assert antes[0]['n'] == 20 and antes[0]['promedio'] == pytest.approx(-1.1) and antes[0]['confiabilidad'] == pytest.approx(
        filas['H001']['confiabilidad']['ganadora']['confiabilidad'])
    assert filas['H003']['confiabilidad']['ganadora']['n'] == 150


def test_lo_que_se_profundiza_de_una_corrida_sin_semillas_trae_su_puntaje_y_sin_desvio(tmp_path):
    t = np.arange(HORAS)
    guardar(tmp_path, 'H000', 3000 + t, azar=True)
    con_semillas(tmp_path, 'H001', 3000 + t, n=20)
    antes = hipotesis_de(tmp_path, tmp_path)['H001']['confiabilidad']['antes']
    assert len(antes) == 1 and antes[0]['hipotesis'] == 'H000' and antes[0]['n'] == 1 and antes[0]['desvio'] is None
    assert antes[0]['promedio'] == pytest.approx(mt.historial('BTCUSD', tmp_path)['H000']['puntaje'])


def test_un_analisis_de_antes_del_kpi_queda_sin_calcular(tmp_path):
    t = np.arange(HORAS)
    guardar(tmp_path, 'H000', 3000 + t, azar=True, variantes={'semillas_por_combinacion': 20, 'puntaje_promedio': -0.5},
            analisis={'semillas_por_combinacion': 20})
    assert hipotesis_de(tmp_path, tmp_path)['H000']['confiabilidad'] is None


# ─── Pesos y tres objetivos de cada hipótesis ([X5V5-C6]) ────────────────────────────────────────

def test_el_criterio_trae_la_formula_los_pesos_y_los_promedios_de_la_ficha(origen, tmp_path):
    salida = tmp_path / 'panel'
    pn.armar(origen, salida=salida)
    c = leer(salida, 'meta.json')['activos'][0]['criterio']
    ficha = activos.ficha_de('BTCUSD')
    assert c['version'] == 4 and c['formula'] == 'puntaje = w1 · F1 − w2 · F2 − w3 · F3'
    assert [o['clave'] for o in c['objetivos']] == ['f1', 'f2', 'f3'] and [o['signo'] for o in c['objetivos']] == [1, -1, -1]
    assert [o['peso_simbolo'] for o in c['objetivos']] == ['w1', 'w2', 'w3']
    assert [o['peso'] for o in c['objetivos']] == pytest.approx([ficha.peso_valor, ficha.peso_caida, ficha.peso_error])
    assert [o['promedio'] for o in c['objetivos']] == pytest.approx(list(ficha.promedios_criterio))
    assert all(o['peso'] == pytest.approx(o['alpha'] / o['promedio']) for o in c['objetivos']), 'w_i = α_i / promedio(F_i)'
    assert [o['alpha_simbolo'] for o in c['objetivos']] == ['α1', 'α2', 'α3'] and [o['alpha'] for o in c['objetivos']] == [1.0, 0.5, 1.0]
    assert 'α' in c['regla_pesos'] and str(mt.MIN_COMPRAS_ANIO) in c['validez']
    assert c['origen_pesos'] == ficha.origen_pesos and 'H000 a H019' in c['origen_pesos'] and c['regla_pesos']


def test_cada_hipotesis_trae_f_y_sus_aportes_y_la_cuenta_da_el_puntaje(origen, tmp_path):
    salida = tmp_path / 'panel'
    pn.armar(origen, salida=salida)
    c = leer(salida, 'meta.json')['activos'][0]['criterio']
    for fila in leer(salida, 'hipotesis.json'):
        for o in c['objetivos']:
            assert fila['aportes'][o['clave']] == pytest.approx(o['peso'] * fila[o['clave']])
        assert sum(o['signo'] * fila['aportes'][o['clave']] for o in c['objetivos']) == pytest.approx(fila['puntaje'])


def test_una_hipotesis_que_opera_menos_del_minimo_sale_marcada_y_no_es_la_mejor(tmp_path, monkeypatch):
    monkeypatch.setattr(mt, 'MIN_COMPRAS_ANIO', 1000)
    guardar(tmp_path, 'H000', 3000 + np.arange(HORAS))
    pn.armar(tmp_path, salida=tmp_path / 'panel')
    meta = leer(tmp_path / 'panel', 'meta.json')['activos'][0]
    fila = leer(tmp_path / 'panel', 'hipotesis.json')[0]
    assert fila['opera'] is False and 0 < fila['compras_anio'] < 1000
    assert meta['sin_operar'] == ['H000'] and meta['mejor'] is None and meta['frontera'] == []


def test_con_semillas_f3_se_mide_y_la_cuenta_sigue_dando_el_puntaje(tmp_path):
    t = np.arange(HORAS)
    guardar(tmp_path, 'H000', 3000 + t, variantes={'semillas_por_combinacion': 4, 'puntaje_promedio': 0.0})
    pd.DataFrame({'combinacion': [0] * 4 + [1] * 4,
                  'valor_final': [3000, 6000, 4500, 9000, 2000, 2500, 2200, 2100],
                  'peor_caida': [0.2, 0.5, 0.3, 0.6, 0.9, 0.8, 0.85, 0.95],
                  'compras': [100] * 8}).to_parquet(tmp_path / 'BTCUSD' / 'H000' / 'corridas.parquet')
    pn.armar(tmp_path, salida=tmp_path / 'panel')
    fila = leer(tmp_path / 'panel', 'hipotesis.json')[0]
    c = leer(tmp_path / 'panel', 'meta.json')['activos'][0]['criterio']
    assert fila['f3'] > 0 and fila['aportes']['f3'] == pytest.approx(c['objetivos'][2]['peso'] * fila['f3'])
    assert sum(o['signo'] * fila['aportes'][o['clave']] for o in c['objetivos']) == pytest.approx(fila['puntaje'])


# ─── Las 8 mejores en color y el resto en gris ([X5V5-C5]) ───────────────────────────────────────

def muchas(raiz: Path, n: int, pendiente=lambda k: 1.0) -> None:
    """`n` hipótesis que suben cada una a su ritmo: a más número, más pendiente (= mejor puntaje), salvo `pendiente`."""
    t = np.arange(HORAS)
    for k in range(n):
        guardar(raiz, f'H{k:03d}', 3000 + pendiente(k) * k * t)


def filas_por_hipotesis(salida: Path) -> dict:
    return {h['hipotesis']: h for h in leer(salida, 'hipotesis.json')}


def test_el_puesto_sigue_al_criterio_y_la_mejor_es_la_primera(tmp_path):
    muchas(tmp_path, 12)
    pn.armar(tmp_path, salida=tmp_path / 'panel')
    filas = filas_por_hipotesis(tmp_path / 'panel')
    meta = leer(tmp_path / 'panel', 'meta.json')['activos'][0]
    assert sorted(f['puesto'] for f in filas.values()) == list(range(1, 9))   # solo las 8 mejores (`[X5V5-F13]`)
    assert filas[meta['mejor']]['puesto'] == 1
    por_puesto = sorted(filas.values(), key=lambda f: f['puesto'])
    assert [f['hipotesis'] for f in por_puesto] == mt.ordenar(mt.historial('BTCUSD', tmp_path))[:8]
    assert [f['puntaje'] for f in por_puesto] == sorted((f['puntaje'] for f in por_puesto), reverse=True)


def test_el_panel_muestra_solo_las_8_mejores_cada_una_con_un_color_distinto(tmp_path):
    muchas(tmp_path, 20)
    pn.armar(tmp_path, salida=tmp_path / 'panel')
    filas = sorted(filas_por_hipotesis(tmp_path / 'panel').values(), key=lambda f: f['puesto'])
    assert [f['hipotesis'] for f in filas] == mt.ordenar(mt.historial('BTCUSD', tmp_path))[:8]
    assert sorted(f['color'] for f in filas) == list(range(1, 9))   # sin grises ni "Otros"
    salida = tmp_path / 'panel'
    assert {c['hipotesis'] for c in leer(salida, 'curvas.json')} == {f['hipotesis'] for f in filas}
    meta = leer(salida, 'meta.json')['activos'][0]
    assert set(meta['frontera']) <= {f['hipotesis'] for f in filas}   # la frontera es entre las que se ven


def test_con_menos_de_8_todas_llevan_color(tmp_path):
    muchas(tmp_path, 3)
    pn.armar(tmp_path, salida=tmp_path / 'panel')
    assert sorted(f['color'] for f in filas_por_hipotesis(tmp_path / 'panel').values()) == [1, 2, 3]


def test_si_entra_una_mejor_que_la_8a_la_8a_sale_del_panel_y_la_nueva_toma_su_color(tmp_path):
    muchas(tmp_path, 10)
    salida = tmp_path / 'panel'
    pn.armar(tmp_path, salida=salida)
    antes = filas_por_hipotesis(salida)
    octava = next(h for h, f in antes.items() if f['puesto'] == 8)
    guardar(tmp_path, 'H010', 3000 + 4.5 * 10 * np.arange(HORAS))   # entre la 6.ª y la 5.ª: mejor que la 8.ª
    pn.armar(tmp_path, salida=salida)
    despues = filas_por_hipotesis(salida)
    assert despues['H010']['puesto'] < antes[octava]['puesto'] and despues['H010']['puesto'] <= 8
    assert octava not in despues and despues['H010']['color'] == antes[octava]['color']
    for h, f in antes.items():
        if h != octava and f['color']:
            assert despues[h]['color'] == f['color'], f'{h} conserva su color aunque cambie su puesto'
    assert sorted(f['color'] for f in despues.values()) == list(range(1, 9)) and len(despues) == 8


def test_los_colores_no_saltan_cuando_cambia_el_orden_entre_las_8(tmp_path):
    muchas(tmp_path, 8)
    salida = tmp_path / 'panel'
    pn.armar(tmp_path, salida=salida)
    antes = {h: f['color'] for h, f in filas_por_hipotesis(salida).items()}
    guardar(tmp_path, 'H008', 3000 + 100 * np.arange(HORAS))   # la mejor de todas: la 8.ª de antes sale
    pn.armar(tmp_path, salida=salida)
    despues = filas_por_hipotesis(salida)
    assert despues['H008']['puesto'] == 1 and len(despues) == 8
    assert all(despues[h]['color'] == c for h, c in antes.items() if h in despues)


def test_una_cuenta_quemada_va_al_final_y_no_sale_si_hay_8_mejores(tmp_path):
    muchas(tmp_path, 9)
    guardar(tmp_path, 'H009', np.maximum(3000 - 40 * np.arange(HORAS), 0)[:300])
    corrida = tmp_path / 'BTCUSD' / 'H009' / 'corrida.json'
    datos = json.loads(corrida.read_text(encoding='utf-8'))
    datos['ts_quemado'] = '2022-01-08 00:00:00'
    corrida.write_text(json.dumps(datos), encoding='utf-8')
    pn.armar(tmp_path, salida=tmp_path / 'panel')
    filas = filas_por_hipotesis(tmp_path / 'panel')
    assert 'H009' not in filas and len(filas) == 8   # la quemada queda detrás de las 8 mejores


def test_los_colores_se_guardan_por_activo_y_no_se_pisan(tmp_path, monkeypatch):
    monkeypatch.setitem(activos.FICHAS, 'ETHUSD', activos.FICHAS['BTCUSD'])
    muchas(tmp_path, 3)
    t = np.arange(HORAS)
    guardar(tmp_path, 'H000', 3000 + t, activo='ETHUSD')
    (tmp_path / 'ETHUSD' / 'memoria.json').write_text(json.dumps({'criterio': 3, 'hipotesis': {}}), encoding='utf-8')
    salida = tmp_path / 'panel'
    pn.armar(tmp_path, salida=salida)
    estado = json.loads((salida / pn.ARCHIVO_COLORES).read_text(encoding='utf-8'))
    assert set(estado) == {'BTCUSD', 'ETHUSD'} and estado['ETHUSD'] == {'H000': 1}
    pn.armar(tmp_path, lista=['ETHUSD'], salida=salida)
    assert json.loads((salida / pn.ARCHIVO_COLORES).read_text(encoding='utf-8')) == estado


def test_asignar_colores_conserva_lo_previo_y_reparte_los_libres_por_puesto():
    previo = {'A': 3, 'B': 1, 'X': 2}
    nuevo = pn.asignar_colores(['A', 'N', 'B', 'M'], previo)
    assert nuevo == {'A': 3, 'B': 1, 'N': 2, 'M': 4}
    assert pn.asignar_colores(['A', 'B'], {}) == {'A': 1, 'B': 2}
    assert len(pn.asignar_colores([f'H{i}' for i in range(12)], {})) == 8


# ─── [X5V5-F1] Un activo roto no toca a los demás (PA5) ───────────────────────────

@pytest.fixture
def dos_activos(tmp_path, monkeypatch):
    """BTCUSD y ETHUSD con corridas guardadas; ETHUSD usa la ficha de BTCUSD para no depender de la del repositorio."""
    monkeypatch.setitem(activos.FICHAS, 'ETHUSD', activos.FICHAS['BTCUSD'])
    t = np.arange(HORAS)
    origen = tmp_path / 'origen'
    guardar(origen, 'H000', 3000 + 2 * t, activo='BTCUSD')
    guardar(origen, 'H000', 3000 + 1 * t, activo='ETHUSD')
    return origen, tmp_path / 'panel'


def _sin_avisos(meta: dict) -> dict:
    return {k: v for k, v in meta.items() if k != 'avisos'}


def _filas(salida: Path, activo: str) -> list:
    return [h['hipotesis'] for h in leer(salida, 'hipotesis.json') if h['activo'] == activo]


def test_un_activo_con_la_memoria_rota_no_frena_el_panel_de_los_otros(dos_activos, capsys):
    origen, salida = dos_activos
    pn.armar(origen, salida=salida)
    guardar(origen, 'H001', 3000 + 3 * np.arange(HORAS), activo='BTCUSD')
    (origen / 'ETHUSD' / 'memoria.json').write_text('{ no es json', encoding='utf-8')
    pn.armar(origen, salida=salida)
    assert _filas(salida, 'BTCUSD') == ['H000', 'H001']
    assert 'AVISO ETHUSD' in capsys.readouterr().err


def test_el_activo_roto_queda_con_lo_anterior_y_no_desaparece_del_panel(dos_activos):
    origen, salida = dos_activos
    pn.armar(origen, salida=salida)
    antes = {k: [x for x in (leer(salida, 'hipotesis.json') if k == 'h' else leer(salida, 'curvas.json')) if x['activo'] == 'ETHUSD']
             for k in ('h', 'c')}
    meta_antes = next(a for a in leer(salida, 'meta.json')['activos'] if a['activo'] == 'ETHUSD')
    guardar(origen, 'H001', 3000 + 3 * np.arange(HORAS), activo='BTCUSD')
    (origen / 'ETHUSD' / 'memoria.json').write_text('{ no es json', encoding='utf-8')
    pn.armar(origen, salida=salida)
    assert [a['activo'] for a in leer(salida, 'meta.json')['activos']] == ['BTCUSD', 'ETHUSD']
    meta_ahora = next(a for a in leer(salida, 'meta.json')['activos'] if a['activo'] == 'ETHUSD')
    assert _sin_avisos(meta_ahora) == _sin_avisos(meta_antes)
    assert [x['hipotesis'] for x in meta_ahora['avisos']] == [pn.MARCA_CONSERVADO]
    assert [h for h in leer(salida, 'hipotesis.json') if h['activo'] == 'ETHUSD'] == antes['h']
    assert [c for c in leer(salida, 'curvas.json') if c['activo'] == 'ETHUSD'] == antes['c']


def test_un_activo_sin_ficha_tampoco_frena_a_los_otros(dos_activos, monkeypatch):
    origen, salida = dos_activos
    monkeypatch.delitem(activos.FICHAS, 'ETHUSD')
    monkeypatch.setattr(activos.gc, 'CARPETA_X5_V5_FICHAS', salida / 'sin_fichas')
    pn.armar(origen, salida=salida)
    assert _filas(salida, 'BTCUSD') == ['H000'] and _filas(salida, 'ETHUSD') == []


def test_arreglado_el_activo_vuelve_a_entrar_en_la_siguiente_vuelta(dos_activos):
    origen, salida = dos_activos
    pn.armar(origen, salida=salida)
    (origen / 'ETHUSD' / 'memoria.json').write_text('{ no es json', encoding='utf-8')
    pn.armar(origen, salida=salida)
    guardar(origen, 'H001', 3000 + 5 * np.arange(HORAS), activo='ETHUSD')
    (origen / 'ETHUSD' / 'memoria.json').write_text('{}', encoding='utf-8')
    pn.armar(origen, salida=salida)
    assert _filas(salida, 'ETHUSD') == ['H000', 'H001']


# ─── [X5V5-F1b] Un activo sin corridas legibles queda con lo anterior ──────────────

def _romper_corridas(origen: Path, activo: str) -> None:
    for curva in (origen / activo).glob('H*/curva.parquet'):
        curva.write_bytes(b'basura')


def test_si_todas_las_corridas_de_un_activo_son_ilegibles_queda_con_lo_anterior_y_avisa(dos_activos, capsys):
    origen, salida = dos_activos
    pn.armar(origen, salida=salida)
    meta_antes = next(a for a in leer(salida, 'meta.json')['activos'] if a['activo'] == 'ETHUSD')
    filas_antes = [h for h in leer(salida, 'hipotesis.json') if h['activo'] == 'ETHUSD']
    curvas_antes = [c for c in leer(salida, 'curvas.json') if c['activo'] == 'ETHUSD']
    guardar(origen, 'H001', 3000 + 3 * np.arange(HORAS), activo='BTCUSD')
    _romper_corridas(origen, 'ETHUSD')
    capsys.readouterr()
    pn.armar(origen, salida=salida)
    assert [a['activo'] for a in leer(salida, 'meta.json')['activos']] == ['BTCUSD', 'ETHUSD']
    meta_ahora = next(a for a in leer(salida, 'meta.json')['activos'] if a['activo'] == 'ETHUSD')
    assert _sin_avisos(meta_ahora) == _sin_avisos(meta_antes)
    assert [x['hipotesis'] for x in meta_ahora['avisos']] == [pn.MARCA_CONSERVADO]
    assert [h for h in leer(salida, 'hipotesis.json') if h['activo'] == 'ETHUSD'] == filas_antes
    assert [c for c in leer(salida, 'curvas.json') if c['activo'] == 'ETHUSD'] == curvas_antes
    assert _filas(salida, 'BTCUSD') == ['H000', 'H001']
    err = capsys.readouterr().err
    assert 'AVISO ETHUSD: ninguna de sus corridas se pudo leer; queda con lo anterior' in err


def test_un_activo_sin_ninguna_corrida_se_descarta_aunque_tuviera_datos_previos(dos_activos, capsys):
    import shutil
    origen, salida = dos_activos
    pn.armar(origen, salida=salida)
    shutil.rmtree(origen / 'ETHUSD')
    capsys.readouterr()
    pn.armar(origen, lista=['BTCUSD', 'ETHUSD'], salida=salida)
    assert [a['activo'] for a in leer(salida, 'meta.json')['activos']] == ['BTCUSD']
    assert _filas(salida, 'ETHUSD') == []
    assert 'queda con lo anterior' not in capsys.readouterr().err


def test_un_activo_con_corridas_ilegibles_desde_la_primera_vuelta_queda_fuera_del_panel(dos_activos, capsys):
    origen, salida = dos_activos
    _romper_corridas(origen, 'ETHUSD')
    pn.armar(origen, salida=salida)
    assert [a['activo'] for a in leer(salida, 'meta.json')['activos']] == ['BTCUSD']
    assert 'AVISO ETHUSD: ninguna de sus corridas se pudo leer; sin datos previos, queda fuera del panel' in capsys.readouterr().err


def test_el_aviso_de_una_excepcion_dice_si_queda_con_lo_anterior_o_fuera(dos_activos, capsys):
    origen, salida = dos_activos
    memoria = origen / 'ETHUSD' / 'memoria.json'
    memoria.write_text('{ no es json', encoding='utf-8')
    pn.armar(origen, salida=salida)
    assert 'sin datos previos, queda fuera del panel' in capsys.readouterr().err
    memoria.write_text('{}', encoding='utf-8')
    pn.armar(origen, salida=salida)
    assert _filas(salida, 'ETHUSD') == ['H000']
    memoria.write_text('{ no es json', encoding='utf-8')
    capsys.readouterr()
    pn.armar(origen, salida=salida)
    assert 'queda con lo anterior' in capsys.readouterr().err


def test_el_activo_conservado_queda_marcado_una_sola_vez_y_la_marca_sale_al_recuperarse(dos_activos):
    import shutil
    origen, salida = dos_activos
    pn.armar(origen, salida=salida)
    assert pn.activos_conservados(salida) == []
    _romper_corridas(origen, 'ETHUSD')
    pn.armar(origen, salida=salida)
    primera = (salida / 'datos' / 'meta.json').read_bytes()
    pn.armar(origen, salida=salida)
    pn.armar(origen, salida=salida)
    meta = next(a for a in leer(salida, 'meta.json')['activos'] if a['activo'] == 'ETHUSD')
    assert [x['hipotesis'] for x in meta['avisos']] == [pn.MARCA_CONSERVADO]
    assert pn.activos_conservados(salida) == ['ETHUSD']
    assert (salida / 'datos' / 'meta.json').read_bytes() == primera    # estable: no se reescribe ni queda por publicar
    shutil.rmtree(origen / 'ETHUSD' / 'H000')
    guardar(origen, 'H000', 3000 + 1 * np.arange(HORAS), activo='ETHUSD')
    pn.armar(origen, salida=salida)
    assert pn.activos_conservados(salida) == []
    assert next(a for a in leer(salida, 'meta.json')['activos'] if a['activo'] == 'ETHUSD')['avisos'] == []


def test_con_las_filas_anteriores_ilegibles_el_activo_roto_cuenta_como_sin_datos_previos(dos_activos, capsys):
    origen, salida = dos_activos
    pn.armar(origen, salida=salida)
    (salida / 'datos' / 'hipotesis.json').write_text('{ no es json', encoding='utf-8')
    _romper_corridas(origen, 'ETHUSD')
    capsys.readouterr()
    pn.armar(origen, salida=salida)
    assert [a['activo'] for a in leer(salida, 'meta.json')['activos']] == ['BTCUSD']
    assert 'sin datos previos, queda fuera del panel' in capsys.readouterr().err


def test_con_las_curvas_anteriores_ilegibles_el_activo_roto_cuenta_como_sin_datos_previos(dos_activos, capsys):
    origen, salida = dos_activos
    pn.armar(origen, salida=salida)
    (salida / 'datos' / 'curvas.json').write_text('{ no es json', encoding='utf-8')
    _romper_corridas(origen, 'ETHUSD')
    capsys.readouterr()
    pn.armar(origen, salida=salida)
    assert [a['activo'] for a in leer(salida, 'meta.json')['activos']] == ['BTCUSD']
    assert 'sin datos previos, queda fuera del panel' in capsys.readouterr().err


def test_el_activo_conservado_no_pierde_sus_colores(dos_activos):
    origen, salida = dos_activos
    pn.armar(origen, salida=salida)
    colores = json.loads((salida / pn.ARCHIVO_COLORES).read_text(encoding='utf-8'))
    assert colores['ETHUSD']
    _romper_corridas(origen, 'ETHUSD')
    pn.armar(origen, salida=salida)
    assert json.loads((salida / pn.ARCHIVO_COLORES).read_text(encoding='utf-8')) == colores


# ─── [X5V5-G1] Dos cierres de iteración a la vez y rearmar un solo activo ──────────────

def _hash_datos(salida: Path) -> dict:
    return {n: (salida / 'datos' / n).read_bytes() for n in ('meta.json', 'hipotesis.json', 'curvas.json', 'parametros.json')}


def test_rearmar_un_activo_deja_a_los_otros_como_estaban(dos_activos):
    origen, salida = dos_activos
    pn.armar(origen, salida=salida)
    btc = [a for a in leer(salida, 'meta.json')['activos'] if a['activo'] == 'BTCUSD']
    colores = json.loads((salida / pn.ARCHIVO_COLORES).read_text(encoding='utf-8'))
    guardar(origen, 'H001', 3000 + 3 * np.arange(HORAS), activo='ETHUSD')
    pn.armar(origen, lista=['ETHUSD'], salida=salida)
    assert [a['activo'] for a in leer(salida, 'meta.json')['activos']] == ['BTCUSD', 'ETHUSD']
    assert [a for a in leer(salida, 'meta.json')['activos'] if a['activo'] == 'BTCUSD'] == btc
    assert _filas(salida, 'BTCUSD') == ['H000'] and _filas(salida, 'ETHUSD') == ['H000', 'H001']
    assert {c['activo'] for c in leer(salida, 'curvas.json')} == {'BTCUSD', 'ETHUSD'}
    assert json.loads((salida / pn.ARCHIVO_COLORES).read_text(encoding='utf-8'))['BTCUSD'] == colores['BTCUSD']


def test_rearmar_con_los_mismos_datos_no_reescribe_nada(dos_activos):
    origen, salida = dos_activos
    pn.armar(origen, salida=salida)
    antes = _hash_datos(salida)
    pn.armar(origen, lista=['ETHUSD'], salida=salida)
    pn.armar(origen, lista=['BTCUSD'], salida=salida)
    assert _hash_datos(salida) == antes


def test_lo_que_lista_no_nombra_y_nunca_estuvo_en_el_panel_no_entra(dos_activos):
    origen, salida = dos_activos
    pn.armar(origen, lista=['BTCUSD'], salida=salida)
    assert [a['activo'] for a in leer(salida, 'meta.json')['activos']] == ['BTCUSD']


def activos_conservados_de(salida: Path) -> list:
    return pn.activos_conservados(salida)


def test_un_activo_pedido_que_falla_deja_a_los_otros_y_a_si_mismo_como_estaban(dos_activos):
    origen, salida = dos_activos
    pn.armar(origen, salida=salida)
    filas, curvas = leer(salida, 'hipotesis.json'), leer(salida, 'curvas.json')
    _romper_corridas(origen, 'ETHUSD')
    pn.armar(origen, lista=['ETHUSD'], salida=salida)
    assert leer(salida, 'hipotesis.json') == filas and leer(salida, 'curvas.json') == curvas
    assert activos_conservados_de(salida) == ['ETHUSD']


def test_la_linea_de_comandos_con_activo_conserva_los_demas(dos_activos):
    origen, salida = dos_activos
    pn.armar(origen, salida=salida)
    guardar(origen, 'H001', 3000 + 3 * np.arange(HORAS), activo='ETHUSD')
    assert pn.main(['--activo', 'ETHUSD', '--origen', str(origen), '--salida', str(salida)]) == 0
    assert _filas(salida, 'BTCUSD') == ['H000'] and _filas(salida, 'ETHUSD') == ['H000', 'H001']


def test_escribir_no_deja_temporales_ni_con_un_error(tmp_path, monkeypatch):
    pn._escribir(tmp_path / 'a.json', 'uno')
    assert (tmp_path / 'a.json').read_text(encoding='utf-8') == 'uno'
    monkeypatch.setattr(pn.os, 'replace', lambda *a: (_ for _ in ()).throw(OSError('disco')))
    with pytest.raises(OSError):
        pn._escribir(tmp_path / 'a.json', 'dos')
    assert [p.name for p in tmp_path.iterdir()] == ['a.json']
    assert (tmp_path / 'a.json').read_text(encoding='utf-8') == 'uno'


def test_dos_escrituras_del_mismo_archivo_usan_temporales_distintos(tmp_path, monkeypatch):
    usados = []
    real = pn.os.replace
    monkeypatch.setattr(pn.os, 'replace', lambda a, b: (usados.append(Path(a).name), real(a, b)))
    pn._escribir(tmp_path / 'a.json', 'uno')
    pn._escribir(tmp_path / 'a.json', 'dos')
    assert len(set(usados)) == 2 and all(u.startswith('.a.json.') for u in usados)


def test_armar_espera_mientras_otro_proceso_tiene_el_candado(dos_activos):
    origen, salida = dos_activos
    salida.mkdir(parents=True)
    hilo = threading.Thread(target=pn.armar, args=(origen, None, salida))
    with open(salida / '.panel.lock', 'w') as candado:
        fcntl.flock(candado, fcntl.LOCK_EX)
        hilo.start()
        hilo.join(0.5)
        assert hilo.is_alive() and not (salida / 'datos' / 'meta.json').exists()
    hilo.join(30)
    assert not hilo.is_alive() and (salida / 'datos' / 'meta.json').exists()


def test_dos_cierres_a_la_vez_no_se_pierden_ni_dejan_basura(dos_activos):
    origen, salida = dos_activos
    pn.armar(origen, salida=salida)
    errores = []

    def cierre(activo, hipotesis, pendiente):
        try:
            guardar(origen, hipotesis, 3000 + pendiente * np.arange(HORAS), activo=activo)
            for _ in range(15):
                pn.armar(origen, lista=[activo], salida=salida)
        except Exception as e:   # noqa: BLE001
            errores.append(e)

    hilos = [threading.Thread(target=cierre, args=('BTCUSD', 'H001', 3)), threading.Thread(target=cierre, args=('ETHUSD', 'H001', 4))]
    [h.start() for h in hilos]
    [h.join(120) for h in hilos]
    assert errores == []
    assert _filas(salida, 'BTCUSD') == ['H000', 'H001'] and _filas(salida, 'ETHUSD') == ['H000', 'H001']
    assert [a['activo'] for a in leer(salida, 'meta.json')['activos']] == ['BTCUSD', 'ETHUSD']
    assert not list((salida / 'datos').glob('.*.tmp'))


# ─── [X5V5-C8] Evolución de los parámetros C1 ──────────────────────────────────────────

def _fila_parametros(salida: Path, hipotesis: str, activo='BTCUSD') -> dict:
    return next(p for p in leer(salida, 'parametros.json') if p['activo'] == activo and p['hipotesis'] == hipotesis)


def test_los_parametros_son_listas_de_cambios_con_su_hora(tmp_path):
    t = np.arange(HORAS)
    a = np.where(t < 100, 3.0, 4.0)                     # A cambia en la hora 100
    cupo = np.where(t < 30, 10, 11)                     # el cupo cambia en la hora 30 (día 2) y se queda
    guardar(tmp_path, 'H000', 3000 + t, columnas={'a': a, 'factor_b': 0.5, 'tope': 0.85, 'cupo_oa': pd.array(cupo, dtype='Int64')},
            niveles=[(0, 180), (24, 180), (48, 120)])
    pn.armar(tmp_path, salida=tmp_path / 'panel')
    fila = _fila_parametros(tmp_path / 'panel', 'H000')
    s = fila['series']
    assert s['a'] == [['2022-01-01T00', 3.0], ['2022-01-05T04', 4.0]]
    assert s['factor_b'] == [['2022-01-01T00', 0.5]] and s['perdida_max'] == [['2022-01-01T00', 250.0]]
    assert s['tope'] == [['2022-01-01T00', 0.85]]
    assert s['cupo_oa'] == [['2022-01-01T00', 10.0], ['2022-01-02T00', 11.0]]
    assert s['n'] == [['2022-01-01T00', 180.0], ['2022-01-03T00', 120.0]]
    assert fila['hasta'] == '2022-02-09T23' and fila['declarado'] == [] and fila['calculado'] == []


def test_una_corrida_anterior_declara_su_tope_y_calcula_el_cupo(tmp_path):
    t = np.arange(HORAS)
    guardar(tmp_path, 'H000', 3000 + 2 * t, partida={'tope': 0.85})           # sin `tope` ni `cupo_oa` en la curva
    pn.armar(tmp_path, salida=tmp_path / 'panel')
    fila = _fila_parametros(tmp_path / 'panel', 'H000')
    assert fila['declarado'] == ['tope'] and fila['calculado'] == ['cupo_oa']
    assert fila['series']['tope'] == [['2022-01-01T00', 0.85]]
    ratio = gc.LOTAJES['BTCUSD'] / gc.MIN_LOTAJES['BTCUSD']
    dias = pd.Series(3000 + 2.0 * t, index=pd.date_range('2022-01-01', periods=HORAS, freq='h')).resample('D').last()
    esperado = np.floor(0.85 * dias / (250.0 * ratio))
    cambios = fila['series']['cupo_oa']
    por_dia = pd.Series({pd.Timestamp(c[0] + ':00'): c[1] for c in cambios}).reindex(dias.index).ffill()
    np.testing.assert_array_equal(por_dia.to_numpy(), esperado.to_numpy())
    assert len(cambios) < len(dias), 'solo van los días en que cambia'


def test_sin_tope_conocido_no_hay_cupo_ni_tope(origen, tmp_path):
    pn.armar(origen, salida=tmp_path / 'panel')
    s = _fila_parametros(tmp_path / 'panel', 'H000')['series']
    assert 'tope' not in s and 'cupo_oa' not in s and 'n' not in s and 'a' not in s
    assert s['perdida_max'] == [['2022-01-01T00', 250.0]]


def test_rearmar_un_activo_deja_los_parametros_del_otro(dos_activos):
    origen, salida = dos_activos
    pn.armar(origen, salida=salida)
    antes = [p for p in leer(salida, 'parametros.json') if p['activo'] == 'BTCUSD']
    assert antes
    guardar(origen, 'H001', 3000 + 3 * np.arange(HORAS), activo='ETHUSD')
    pn.armar(origen, lista=['ETHUSD'], salida=salida)
    assert [p for p in leer(salida, 'parametros.json') if p['activo'] == 'BTCUSD'] == antes
    assert {p['hipotesis'] for p in leer(salida, 'parametros.json') if p['activo'] == 'ETHUSD'} == {'H000', 'H001'}


def test_los_parametros_entran_a_lo_que_se_publica(origen, tmp_path):
    salida, pagina = tmp_path / 'panel', pagina_de_prueba(tmp_path)
    assert 'datos/parametros.json' in pn.archivos_panel(salida, pagina)


# ─── [X5V5-C9] Título del gráfico de caída ─────────────────────────────────────────────────

def test_el_grafico_de_caida_tiene_su_titulo_y_los_demas_siguen_con_la_etiqueta():
    js = (pn.PAGINA / 'panel.js').read_text(encoding='utf-8')
    assert "peor_caida: 'DrawDown (Caída desde el máximo)'" in js
    assert "tarjeta((TITULOS[c.clave] || c.etiqueta) + ' (' + (c.unidad === 'fracción' ? '%' : c.unidad) + ')'" in js
    assert mt.COMPONENTES['peor_caida'].etiqueta == 'Caída desde el máximo', 'el plano y la tabla siguen con la etiqueta de COMPONENTES'


# ─── [X5V5-C10] Parámetros C1 en la ficha ──────────────────────────────────────────────────

def _fila_hipotesis(salida: Path, hipotesis: str, activo='BTCUSD') -> dict:
    return next(h for h in leer(salida, 'hipotesis.json') if h['activo'] == activo and h['hipotesis'] == hipotesis)


def test_la_ficha_trae_los_seis_parametros_con_su_valor_y_su_regla(tmp_path):
    t = np.arange(HORAS)
    guardar(tmp_path, 'H000', 3000 + t, partida={'tope': 0.85}, a=6.0)
    pn.armar(tmp_path, salida=tmp_path / 'panel')
    filas = _fila_hipotesis(tmp_path / 'panel', 'H000')['parametros_c1']
    assert [f['clave'] for f in filas] == ['a', 'factor_b', 'perdida_max', 'tope', 'n', 'cupo_oa']
    por_clave = {f['clave']: f for f in filas}
    assert (por_clave['a']['valor'], por_clave['a']['regla']) == (6.0, 'Siempre 6 USD')
    assert (por_clave['factor_b']['valor'], por_clave['factor_b']['regla']) == (0.5, 'Siempre 0,5')
    assert (por_clave['perdida_max']['valor'], por_clave['perdida_max']['regla']) == (250.0, 'Siempre 250 USD')
    assert (por_clave['n']['valor'], por_clave['n']['regla']) == (180, 'Siempre 180 niveles')
    assert (por_clave['tope']['valor'], por_clave['tope']['regla']) == (0.85, 'Nivel de riesgo 10: tope 0,85 de la cuenta')
    primero = _fila_parametros(tmp_path / 'panel', 'H000')['series']['cupo_oa'][0][1]
    assert por_clave['cupo_oa']['valor'] == primero == np.floor(0.85 * 3000 / 250.0)
    assert por_clave['cupo_oa']['regla'] == 'piso(tope × valor de la cuenta / PERDIDA_MAX)'


def test_una_hipotesis_con_variantes_muestra_los_valores_de_su_combinacion_ganadora(tmp_path):
    ganadora = {'n': 180, 'a': 12.0, 'factor_b': 0.5, 'perdida_max': 60.0, 'delta_h': 168.0, 'd': None}
    guardar(tmp_path, 'H000', 3000 + np.arange(HORAS), a=3.0, partida={'tope': 0.85},
            variantes={'semillas_por_combinacion': 1, 'opciones': ganadora, 'puntaje_promedio': 0.5})
    pn.armar(tmp_path, salida=tmp_path / 'panel')
    por_clave = {f['clave']: f for f in _fila_hipotesis(tmp_path / 'panel', 'H000')['parametros_c1']}
    assert por_clave['a']['valor'] == 12.0 and por_clave['perdida_max']['valor'] == 60.0


def test_sin_tope_conocido_la_fila_del_tope_queda_sin_valor(origen, tmp_path):
    pn.armar(origen, salida=tmp_path / 'panel')
    por_clave = {f['clave']: f for f in _fila_hipotesis(tmp_path / 'panel', 'H000')['parametros_c1']}
    assert por_clave['tope'] == {'clave': 'tope', 'valor': None, 'regla': 'Nivel de riesgo 10'}
    assert por_clave['cupo_oa']['valor'] is None


def test_la_pagina_pinta_el_bloque_de_parametros_al_final_de_la_ficha():
    js = (pn.PAGINA / 'panel.js').read_text(encoding='utf-8')
    assert 'wrap.appendChild(bloqueConfiabilidad(h)); wrap.appendChild(bloqueParametros(h));' in js
    assert "tit.textContent = 'Parámetros C1'" in js


def test_el_reparto_escrito_de_una_hipotesis_sellada_sale_de_repartos_json(tmp_path, monkeypatch):
    (tmp_path / 'BTCUSD').mkdir()
    (tmp_path / 'BTCUSD' / 'repartos.json').write_text('{"H000": "uniforme"}', encoding='utf-8')
    monkeypatch.setattr(pn, 'CARPETA_REPARTOS', tmp_path)
    assert pn._repartos('BTCUSD') == {'H000': 'uniforme'}
    assert pn._repartos('ETHUSD') == {}
