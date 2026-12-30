"""
X5V5_panel.py

Datos del panel de X5 v5 (`[X5V5-C1]`) y qué falta publicar (`[X5V5-C2]`).

    caffeinate -i python scripts/X5V5_panel.py              # arma los datos y dice qué hay que publicar
    python scripts/X5V5_panel.py pendiente                  # solo lo segundo
    python scripts/X5V5_panel.py publicado --version V      # anota lo que se acaba de publicar

Arma los archivos que lee la página `X5/v5/panel/` y los deja en `resources/x5/v5/panel/datos/` (fuera de git):
  - `meta.json`: por activo, el capital, las fechas (`desde` y `hasta`: la primera y la última vela de las corridas), el criterio vigente (versión, fórmula y, por cada término, su peso, su promedio y de dónde salió; `[X5V5-C6]`),
    la mejor, la frontera, las quemadas y los avisos; y la lista de `COMPONENTES`.
  - `hipotesis.json`: una fila por hipótesis y activo, con las métricas de `X5V5_metricas` (`f1`, `f2`, `f3` y `aportes`, lo
    que suma cada `w_i · F_i`), su `puesto` según el criterio vigente (1 = la mejor; `[X5V5-C5]`) y su `color` (de 1 a 8 las
    8 mejores, `null` el resto, que el panel pone en gris), lo que dice la memoria
    (qué cambió, qué pasó, qué se aprendió, qué sigue), si es la mejor, está en la frontera o se quemó, y su `confiabilidad`
    (`[X5V5-C3]`): la de su combinación ganadora con la cuenta de cada número (de `analisis.json`), o `una_corrida` si no tuvo
    semillas con qué medirla. Si una hipótesis profundiza la combinación de otra (mismos valores en las seis decisiones,
    mismo modo de niveles y misma regla de `d`), lleva en `antes` lo que esa combinación tenía en la otra.
  - `curvas.json`: una fila por hipótesis y activo, con cada componente por día (el valor de la cuenta y la caída desde
    el máximo; un componente nuevo en `COMPONENTES` se suma solo). Los días parten en `desde` y no tienen huecos.
  - `parametros.json` (`[X5V5-C8]`): una fila por hipótesis y activo con la evolución de cada parámetro C1 como lista de
    cambios `[hora, valor]` (la primera hora y cada hora en que el valor cambia; el valor rige hasta el cambio siguiente):
    `a`, `factor_b`, `perdida_max`, `tope`, `cupo_oa` (OA_max, por día) y `n` (niveles). `hasta` es la última hora de la
    corrida. `declarado` y `calculado` dicen qué no se guardó hora a hora: las corridas hechas antes de `[X5V5-C8]` no
    traen `tope` ni `cupo_oa` en su curva; su tope es el que declara la corrida (constante) y su `cupo_oa` sale de la fórmula
    con el valor de la cuenta al cierre de cada hora (puede diferir en una OA del que usó el motor).

Todo va de principio a fin: no hay tramo apartado (`[X5V5-R1]`).

Publicar: la sesión de Claude que corre el loop (no hay forma de publicar desde Python) hace, tras cada corrida:
  1. `python scripts/X5V5_panel.py`. Una corrida ilegible no detiene el panel: queda en `avisos` y se vuelve a intentar con
     la siguiente. Si el script falla por completo, se anota y el loop sigue; el panel queda con lo anterior.
  2. Si dice qué hay pendiente, una llamada a `publish_files` con `mode: patch` y los archivos que imprime. Si responde con
     un conflicto de versión (409: no publica nada y trae la versión viva en `live`), volver a correr el paso 1 y
     reintentar una vez con `base_version` = `live`.
  3. `python scripts/X5V5_panel.py publicado --version V` con la versión que devolvió `publish_files`.
Un archivo cuyo contenido no cambió no se reescribe ni se vuelve a publicar. Si una publicación falla, no se anota como
publicada y la siguiente vez vuelve a aparecer como pendiente.
"""

import argparse
import fcntl
import hashlib
import json
import math
import os
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import pandas as pd

import config as gc
import X5V5_activos as activos
import X5V5_hipotesis as hip
import X5V5_metricas as mt

SALIDA = gc.CARPETA_X5_V5 / 'panel'
PAGINA = gc.BASE_DIR / 'X5' / 'v5' / 'panel'
SLUG_PANEL = 'dd135c21-62d3-4093-939a-7f2b709e694a'   # el panel privado en claude.ai
ARCHIVOS_PAGINA = ('index.html', 'panel.css', 'panel.js')
DECIMALES = {'USD': 2}   # el resto de las unidades (fracción, OA) va con 4
# Los tres términos del puntaje v3 (`X5V5_metricas.objetivos`): clave de la métrica, signo en el puntaje, símbolo, qué mide
# y el peso que lleva en la ficha del activo. La página lee todo esto de `meta.json`: un criterio nuevo se cambia aquí.
OBJETIVOS_V3 = (
    ('f1', 1, 'F1', 'valor final / capital', 'peso_valor'),
    ('f2', -1, 'F2', 'peor caída de la cuenta', 'peso_caida'),
    ('f3', -1, 'F3', 'error estándar entre semillas del puntaje; 0 si hubo una sola corrida', 'peso_error'),
)
FORMULA_V3 = 'puntaje = w1 · F1 − w2 · F2 − w3 · F3'
REGLA_PESOS_V3 = 'Cada peso es w_i = α_i / el promedio de su F: sin α (todos en 1) los tres términos quedan al mismo nivel, y α dice cuánto pesa cada uno respecto de ese nivel.'


def _regla_validez() -> str:
    return (f'Solo cuenta como mejor la que opera al menos {mt.MIN_COMPRAS_ANIO} compras al año; las que operan menos siguen '
            'en la tabla, marcadas "sin operar", detrás de las que operan.')


PARAMETROS = ('a', 'factor_b', 'perdida_max', 'tope', 'cupo_oa', 'n')   # `[X5V5-C8]`; la página pone sus etiquetas
PUESTOS_COLOR = 8   # las mejores que van en color; el resto, gris (`[X5V5-C5]`)
CARPETA_REPARTOS = gc.CARPETA_X5_V5_HIPOTESIS   # {activo}/repartos.json: el reparto escrito de las que se sellaron sin `d.reparto`
ARCHIVO_COLORES = 'colores.json'   # {activo: {hipótesis: color}} de la última vez; solo lo lee este script


def _criterio(version: int, ficha: activos.Ficha) -> dict:
    """El criterio vigente con sus pesos y el promedio con que se fijó cada uno, para el bloque del panel (`[X5V5-C6]`)."""
    objetivos = [{'clave': c, 'signo': s, 'simbolo': simbolo, 'peso_simbolo': f'w{i + 1}', 'mide': mide,
                  'alpha_simbolo': f'α{i + 1}', 'alpha': ficha.alphas[i],
                  'peso': getattr(ficha, peso), 'promedio': ficha.promedios_criterio[i] if i < len(ficha.promedios_criterio) else None}
                 for i, (c, s, simbolo, mide, peso) in enumerate(OBJETIVOS_V3)]
    return {'version': version, 'formula': FORMULA_V3, 'objetivos': objetivos, 'regla_pesos': REGLA_PESOS_V3,
            'validez': _regla_validez() if version >= 4 else None, 'minimo_compras_anio': mt.MIN_COMPRAS_ANIO,
            'origen_pesos': ficha.origen_pesos or None}


def _aportes(metricas: dict, ficha: activos.Ficha) -> dict:
    """Lo que suma cada término al puntaje (`w_i · F_i`, siempre positivo; el signo está en el criterio)."""
    return {c: getattr(ficha, peso) * metricas[c] for c, _, _, _, peso in OBJETIVOS_V3}


def asignar_colores(mejores: list, previo: dict) -> dict:
    """{hipótesis: color de 1 a `PUESTOS_COLOR`} para las `mejores` (de la mejor a la peor, hasta `PUESTOS_COLOR`). La que ya
    tenía color en `previo` lo conserva mientras siga entre las mejores; las que entran toman los colores que dejaron las que
    salieron (por orden de puesto), para que un color no salte de una hipótesis a otra entre una corrida y la siguiente."""
    rango = range(1, PUESTOS_COLOR + 1)
    conservan = {h: previo[h] for h in mejores if previo.get(h) in rango}
    libres = [k for k in rango if k not in conservan.values()]
    entran = [h for h in mejores if h not in conservan]
    return {**conservan, **dict(zip(entran, libres))}


def _fecha(valor) -> str | None:
    return None if valor is None or pd.isna(valor) else pd.Timestamp(valor).strftime('%Y-%m-%d')


def _limpiar(o):
    """Lo que `json` no entiende (numpy, Timestamp, NaN) pasa a texto, número o null."""
    if isinstance(o, dict):
        return {str(k): _limpiar(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_limpiar(v) for v in o]
    if isinstance(o, pd.Timestamp):
        return _fecha(o)
    if hasattr(o, 'item'):
        o = o.item()
    if isinstance(o, float) and not math.isfinite(o):
        return None
    return o


def _escribir(ruta: Path, texto: str) -> None:
    """Archivo temporal y reemplazo: un corte no deja un archivo a medias. El temporal es propio de cada llamada: dos
    procesos que escriben el mismo archivo no se pisan el temporal."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=ruta.parent, prefix=f'.{ruta.name}.', suffix='.tmp')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(texto)
        os.replace(tmp, ruta)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


@contextmanager
def _bloqueo(salida: Path):
    """Un solo `armar` a la vez por carpeta de salida: dos cierres de iteración casi simultáneos (un activo cada uno)
    se turnan en vez de leer lo mismo y pisarse al escribir. El candado se suelta solo si el proceso muere."""
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    with open(salida / '.panel.lock', 'w') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def _escribir_si_cambia(ruta: Path, texto: str) -> None:
    if not (ruta.exists() and ruta.read_text(encoding='utf-8') == texto):
        _escribir(ruta, texto)


def _json(o) -> str:
    return json.dumps(_limpiar(o), ensure_ascii=False, allow_nan=False, separators=(',', ':')) + '\n'


def _json_lineas(registros: list) -> str:
    """Un arreglo con un registro por línea (la página lo lee entero; quien lo cambie lee línea a línea)."""
    return '[\n' + ',\n'.join(json.dumps(_limpiar(r), ensure_ascii=False, allow_nan=False, separators=(',', ':'))
                              for r in registros) + '\n]\n'


def _serie_diaria(k: mt.Componente, curva: pd.DataFrame, capital: float) -> pd.Series:
    """El componente por día: el último valor del día, o el peor del día si menos es mejor. Sin huecos."""
    s = k.serie(curva, capital)
    s = s.resample('D').max() if k.sentido == 'min' else s.resample('D').last()
    return s.ffill()


def _lista(clave: str, s: pd.Series, inicio: pd.Timestamp) -> list:
    """La serie diaria como lista desde `inicio`, redondeada según la unidad del componente."""
    s = s.reindex(pd.date_range(inicio, s.index[-1], freq='D')).ffill()
    dec = DECIMALES.get(mt.COMPONENTES[clave].unidad, 4)
    return [None if pd.isna(v) else round(float(v), dec) for v in s]


def _hora(t: pd.Timestamp) -> str:
    return t.strftime('%Y-%m-%dT%H')


def _cambios(ts: pd.Series, valores: pd.Series) -> list:
    """[hora, valor] de la primera fila y de cada fila cuyo valor es distinto del anterior."""
    v = valores.reset_index(drop=True).astype(float)
    t = pd.to_datetime(ts).reset_index(drop=True)
    cambia = v.ne(v.shift())
    return [[_hora(t[i]), round(float(v[i]), 6)] for i in v.index[cambia & v.notna()]]


def _parametros(activo: str, hipotesis: str, corrida: dict, curva: pd.DataFrame, actualizaciones: pd.DataFrame | None) -> dict:
    """La evolución de cada parámetro C1 de una corrida, como lista de cambios (`[X5V5-C8]`). Lo que la curva no guarda
    queda en `declarado` (el tope de la corrida, constante) o `calculado` (`cupo_oa` desde la fórmula del motor); un
    parámetro sin ningún dato no aparece."""
    ts, series, declarado, calculado = curva['ts'], {}, [], []
    for k in ('a', 'factor_b', 'perdida_max'):
        if k in curva:
            series[k] = _cambios(ts, curva[k])
    tope = curva['tope'] if 'tope' in curva else None
    if tope is None and corrida['partida'].get('tope') is not None:
        tope = pd.Series(float(corrida['partida']['tope']), index=curva.index)
        declarado.append('tope')
    if tope is not None and tope.notna().any():
        series['tope'] = _cambios(ts, tope)
        cupo = curva['cupo_oa'] if 'cupo_oa' in curva else None
        if cupo is None and 'perdida_max' in curva:
            ratio = gc.LOTAJES[activo] / gc.MIN_LOTAJES[activo]
            cupo = np.floor((tope * curva['valor'] / (curva['perdida_max'] * ratio)).clip(lower=0))
            calculado.append('cupo_oa')
        if cupo is not None:
            por_dia = pd.Series(cupo.astype('float64').to_numpy(), index=pd.to_datetime(ts)).resample('D').last().dropna()
            series['cupo_oa'] = _cambios(por_dia.index.to_series(), por_dia)
    if actualizaciones is not None and len(actualizaciones):
        series['n'] = _cambios(actualizaciones['ts_efectiva'], actualizaciones['n_niveles'].astype(float))
    return {'activo': activo, 'hipotesis': hipotesis, 'hasta': _hora(pd.to_datetime(ts).iloc[-1]), 'series': series,
            'declarado': declarado, 'calculado': calculado}


def _coma(x: float) -> str:
    return f'{x:g}'.replace('.', ',')


def _parametros_c1(corrida: dict, fila_parametros: dict) -> list:
    """Los seis parámetros C1 de la ficha de una hipótesis (`[X5V5-C10]`): `[{clave, valor, regla}]` en el orden A, factor_B,
    PERDIDA_MAX, tope, N y OA_max. `valor` es con el que parte la corrida (en la combinación ganadora, si hubo variantes) y
    `regla` cómo lo decide la hipótesis: la que ella declara para A, factor_B, PERDIDA_MAX y N; el tope y OA_max no la
    traen y su texto se arma con el nivel de riesgo y con la fórmula del motor. La página pone nombre y unidad."""
    reglas, valores = corrida['declaracion']['reglas'], _combinacion(corrida)['valores']
    nivel, tope = corrida['partida']['nivel_riesgo'], corrida['partida'].get('tope')
    cupo = fila_parametros['series'].get('cupo_oa')
    return [
        *({'clave': k, 'valor': valores[k], 'regla': reglas[k].get('regla')} for k in ('a', 'factor_b', 'perdida_max')),
        {'clave': 'tope', 'valor': tope, 'regla': f'Nivel de riesgo {nivel}' + ('' if tope is None else f': tope {_coma(tope)} de la cuenta')},
        {'clave': 'n', 'valor': valores['n'], 'regla': reglas['n'].get('regla')},
        {'clave': 'cupo_oa', 'valor': cupo[0][1] if cupo else None, 'regla': 'piso(tope × valor de la cuenta / PERDIDA_MAX)'},
    ]


def _leer_actualizaciones(carpeta: Path) -> pd.DataFrame | None:
    ruta = carpeta / 'actualizaciones.parquet'
    return pd.read_parquet(ruta, columns=['ts_efectiva', 'n_niveles']) if ruta.exists() else None


def _leer_curva(ruta: Path) -> pd.DataFrame:
    curva = pd.read_parquet(ruta)
    ts = pd.to_datetime(curva['ts'])
    curva['ts'] = ts.dt.tz_convert(None) if ts.dt.tz is not None else ts
    return curva


def _curva(carpeta: Path) -> tuple:
    corrida = json.loads((carpeta / 'corrida.json').read_text(encoding='utf-8'))
    return corrida, _leer_curva(carpeta / 'curva.parquet')


def _memoria(activo: str, origen: Path) -> dict:
    ruta = Path(origen) / activo / 'memoria.json'
    return json.loads(ruta.read_text(encoding='utf-8')) if ruta.exists() else {}


def _repartos(activo: str) -> dict:
    """{hipótesis: texto} de las hipótesis selladas antes de que `d.reparto` fuera obligatorio: su archivo no se puede tocar."""
    ruta = Path(CARPETA_REPARTOS) / activo / 'repartos.json'
    return json.loads(ruta.read_text(encoding='utf-8')) if ruta.exists() else {}


def _analisis(carpeta: Path) -> dict | None:
    ruta = carpeta / 'analisis.json'
    return json.loads(ruta.read_text(encoding='utf-8')) if ruta.exists() else None


def _combinacion(corrida: dict) -> dict:
    """Qué es una "misma combinación" entre hipótesis: los valores de las seis decisiones de la corrida (la ganadora, si
    había variantes), si los niveles van al azar y la regla escrita de `d` (el nombre de la distribución no alcanza: `d` sin
    opciones es None en todas las hipótesis y lo que cambia está en su política)."""
    reglas = corrida['declaracion']['reglas']
    valores = (corrida.get('variantes') or {}).get('opciones') or {**{k: reglas[k]['inicial'] for k in hip.NUMERICAS}, 'd': None}
    return {'valores': {k: valores[k] for k in hip.DECISIONES}, 'azar': bool(reglas['d']['azar']), 'regla_d': reglas['d'].get('regla')}


def _confiabilidad(analisis: dict | None, previas: list, combinacion: dict) -> dict | None:
    """El KPI de la hipótesis para su ficha. `previas` = [(hipótesis, combinación, resumen)] de las que vienen antes."""
    if analisis is None or ('confiabilidad' in analisis and analisis['confiabilidad'] is None):
        return {'una_corrida': True}
    if 'confiabilidad' not in analisis:   # un análisis anterior al KPI: se recalcula con `X5V5_correr.reanalizar`
        return None
    antes = [{'hipotesis': h, **r} for h, c, r in previas if c == combinacion]
    return {**analisis['confiabilidad'], 'una_corrida': False, 'antes': antes}


def _resumen_previo(analisis: dict | None, puntaje: float) -> dict:
    """Lo que una hipótesis midió de su combinación, para ponerlo junto al de la que la profundiza."""
    k = (analisis or {}).get('confiabilidad')
    if k:
        g = k['ganadora']
        return {'n': g['n'], 'promedio': g['promedio'], 'desvio': g['desvio'], 'ee': g['ee'], 'confiabilidad': g['confiabilidad']}
    return {'n': 1, 'promedio': puntaje, 'desvio': None, 'ee': None, 'confiabilidad': None}


def armar_activo(activo: str, origen: Path = gc.CARPETA_X5_V5, colores_previos: dict = None) -> dict | None:
    """{meta, hipotesis, curvas, colores} de un activo con lo que haya guardado; None si no tiene corridas legibles.
    Una corrida que no se puede leer queda en `meta['avisos']` y no frena a las demás. `colores_previos`: los colores que
    tenían las hipótesis la última vez (`colores` de este mismo resultado), para que las que siguen entre las mejores los
    conserven."""
    carpetas = mt.corridas(activo, origen)
    legibles, avisos = [], []
    for c in carpetas:
        try:
            legibles.append((c, mt.de_corrida(c), *_curva(c)))
        except Exception as e:   # una corrida rota no debe dejar sin panel a las otras; se reintenta en la próxima vuelta
            avisos.append({'hipotesis': c.name, 'error': f'{type(e).__name__}: {e}'})
            print(f'AVISO {activo} {c.name}: {type(e).__name__}: {e}', file=sys.stderr)
    if not legibles:
        return None
    memoria = _memoria(activo, origen)
    metricas = {c.name: m for c, m, _, _ in legibles}
    version = memoria.get('criterio', mt.VERSION_CRITERIO)
    version = version if version in mt.CRITERIOS else mt.VERSION_CRITERIO
    ficha = activos.ficha_de(activo)
    orden = mt.ordenar(metricas, version)
    # Solo las 8 mejores (`[X5V5-F13]`): lo demás no se dibuja ni entra a la tabla, la frontera ni la meta. Las anteriores
    # siguen contando como `previas` de la confiabilidad (más abajo).
    visibles = set(orden[:PUESTOS_COLOR])
    metricas = {h: m for h, m in metricas.items() if h in visibles}
    ev = mt.evaluar(metricas, version)
    colores = asignar_colores(orden[:PUESTOS_COLOR], colores_previos or {})
    hipotesis, curvas, parametros, previas = [], [], [], []
    repartos = _repartos(activo)
    capital = None
    for c, m, corrida, curva in legibles:
        h = c.name
        capital = corrida['partida']['capital']
        mem = memoria.get('hipotesis', {}).get(h, {})
        analisis = mem.get('analisis') or {}
        analisis_corrida, combinacion = _analisis(c), _combinacion(corrida)
        if h in visibles:
            declarado = corrida.get('declaracion', {})
            fila_parametros = _parametros(activo, h, corrida, curva, _leer_actualizaciones(c))
            hipotesis.append({
                'activo': activo, 'hipotesis': h, **m, 'aportes': _aportes(m, ficha),
                'mejor': h == ev.mejor, 'en_frontera': h in ev.frontera, 'puesto': orden.index(h) + 1, 'color': colores.get(h),
                'cambio': mem.get('cambio') or declarado.get('cambio'),
                'mecanismo': mem.get('mecanismo') or declarado.get('mecanismo'),
                'comprobacion': mem.get('comprobacion') or declarado.get('comprobacion'),
                'compara_con': mem.get('compara_con'), 'paso': mem.get('paso'),
                'que_paso': analisis.get('que_paso'), 'aprendizaje': analisis.get('aprendizaje'), 'sigue': analisis.get('sigue'),
                'confiabilidad': _confiabilidad(analisis_corrida, previas, combinacion),
                'parametros_c1': _parametros_c1(corrida, fila_parametros),
                'reparto': declarado.get('reglas', {}).get('d', {}).get('reparto') or repartos.get(h),
            })
            series = {clave: _serie_diaria(k, curva, capital) for clave, k in mt.COMPONENTES.items() if k.serie is not None}
            inicio = min(s.index[0] for s in series.values())
            curvas.append({'activo': activo, 'hipotesis': h, 'desde': _fecha(inicio),
                           **{clave: _lista(clave, s, inicio) for clave, s in series.items()}})
            parametros.append(fila_parametros)
        previas.append((h, combinacion, _resumen_previo(analisis_corrida, m['puntaje'])))
    meta = {
        'activo': activo, 'capital': capital,
        'desde': min(c['desde'] for c in curvas), 'hasta': _fecha(max(m['hasta'] for m in metricas.values())),
        'criterio': _criterio(ev.version, ficha),
        'mejor': ev.mejor, 'frontera': ev.frontera, 'quemadas': ev.quemadas, 'sin_operar': list(ev.sin_operar), 'avisos': avisos,
        'referencias': {c: k.referencia(capital) for c, k in mt.COMPONENTES.items() if k.referencia is not None},
    }
    return {'meta': meta, 'hipotesis': hipotesis, 'curvas': curvas, 'parametros': parametros, 'colores': colores}


def _previo(carpeta: Path) -> dict:
    """Lo último que se escribió, por activo: {meta: {activo: meta}, hipotesis, curvas y parametros: {activo: [...]}}."""
    def leer(nombre):
        ruta = carpeta / nombre
        try:
            return json.loads(ruta.read_text(encoding='utf-8')) if ruta.exists() else None
        except (OSError, ValueError):
            return None
    meta, hipotesis, curvas, parametros = leer('meta.json'), leer('hipotesis.json'), leer('curvas.json'), leer('parametros.json')
    por_activo = lambda filas: {a: [f for f in filas if f.get('activo') == a] for a in {f.get('activo') for f in filas or []}}   # noqa: E731
    return {'meta': {a['activo']: a for a in (meta or {}).get('activos', [])},
            'hipotesis': por_activo(hipotesis or []), 'curvas': por_activo(curvas or []), 'parametros': por_activo(parametros or [])}


# Entrada de `avisos` que lleva el activo cuyo panel es el de la vuelta anterior. La página ya muestra los `avisos` del
# activo; es fija a propósito para no cambiar entre vueltas (lo que no cambió no se reescribe ni queda por publicar).
MARCA_CONSERVADO = 'todas (el panel muestra lo de la vuelta anterior)'


def _conservar(activo: str, previo: dict, colores: dict, motivo: str) -> dict | None:
    """El activo como lo dejó la vuelta anterior, marcado en sus `avisos` y con un aviso por pantalla; None si no había
    nada escrito (queda fuera del panel). Un `meta` sin filas o sin curvas cuenta como "nada escrito"."""
    hipotesis, curvas = previo['hipotesis'].get(activo), previo['curvas'].get(activo)
    if activo not in previo['meta'] or not hipotesis or not curvas:
        print(f'AVISO {activo}: {motivo}; sin datos previos, queda fuera del panel', file=sys.stderr)
        return None
    print(f'AVISO {activo}: {motivo}; queda con lo anterior', file=sys.stderr)
    meta = dict(previo['meta'][activo])
    avisos = list(meta.get('avisos') or [])
    if not any(a.get('hipotesis') == MARCA_CONSERVADO for a in avisos):
        avisos.append({'hipotesis': MARCA_CONSERVADO, 'error': motivo})
    meta['avisos'] = avisos
    return {'meta': meta, 'colores': colores.get(activo, {}), 'hipotesis': hipotesis, 'curvas': curvas,
            'parametros': previo['parametros'].get(activo, [])}


def activos_conservados(salida: Path = SALIDA) -> list:
    """Los activos cuyo panel publicable es el de la vuelta anterior porque no se pudo armar el nuevo (corridas ilegibles,
    memoria rota o ficha ausente)."""
    return [a for a, m in _previo(Path(salida) / 'datos')['meta'].items()
            if any(x.get('hipotesis') == MARCA_CONSERVADO for x in m.get('avisos') or [])]


def armar(origen: Path = gc.CARPETA_X5_V5, lista: list = None, salida: Path = SALIDA) -> list:
    """Escribe los tres archivos con los activos pedidos (por defecto, todos los que tienen corridas); devuelve sus rutas.
    Con `lista`, los activos con corridas que no nombra quedan como estaban en el panel (se rearma solo lo pedido).
    Lo que no cambió no se reescribe: así no aparece como pendiente de publicar. Un activo que falla (excepción o ninguna
    corrida legible) queda con lo que tenía escrito y no frena a los demás; sin datos previos queda fuera. Un activo sin
    ninguna corrida se descarta. Un solo `armar` a la vez por carpeta de salida (`_bloqueo`)."""
    with _bloqueo(salida):
        return _armar(Path(origen), lista, Path(salida))


def _armar(origen: Path, lista: list | None, salida: Path) -> list:
    con_corridas = [p.name for p in sorted(origen.iterdir()) if p.is_dir() and mt.corridas(p.name, origen, con_retiradas=True)]
    nombres = lista or con_corridas
    ruta_colores = Path(salida) / ARCHIVO_COLORES
    colores = json.loads(ruta_colores.read_text(encoding='utf-8')) if ruta_colores.exists() else {}
    carpeta = Path(salida) / 'datos'
    previo = _previo(carpeta)
    partes = []
    for a in nombres:
        try:
            parte = armar_activo(a, origen, colores.get(a))
        except Exception as e:   # noqa: BLE001 -- un activo roto no deja sin panel a los demás
            parte = _conservar(a, previo, colores, f'no se pudo armar su panel ({type(e).__name__}: {e})')
        else:
            # `None` es "ninguna corrida legible" o "ninguna corrida": solo el primer caso es una falla.
            if parte is None and mt.corridas(a, origen):
                parte = _conservar(a, previo, colores, 'ninguna de sus corridas se pudo leer')
        if parte:
            partes.append(parte)
    if not partes:
        return []
    # Los que `lista` no nombra siguen en el panel tal como estaban: rearmar un activo no borra a los otros.
    resto = [a for a in con_corridas if a not in nombres and a in previo['meta']]
    partes += [{'meta': previo['meta'][a], 'colores': colores.get(a, {}),
                'hipotesis': previo['hipotesis'].get(a, []), 'curvas': previo['curvas'].get(a, []),
                'parametros': previo['parametros'].get(a, [])} for a in resto]
    partes.sort(key=lambda p: p['meta']['activo'])
    _escribir_si_cambia(ruta_colores, _json({**colores, **{p['meta']['activo']: p['colores'] for p in partes}}))
    meta = {
        'generado': pd.Timestamp.now('UTC').strftime('%Y-%m-%dT%H:%M:%SZ'),
        'activos': [p['meta'] for p in partes],
        'componentes': [{'clave': c, 'etiqueta': k.etiqueta, 'unidad': k.unidad, 'sentido': k.sentido}
                        for c, k in mt.COMPONENTES.items()],
    }
    rutas = [carpeta / 'meta.json', carpeta / 'hipotesis.json', carpeta / 'curvas.json', carpeta / 'parametros.json']
    anterior = json.loads(rutas[0].read_text(encoding='utf-8')) if rutas[0].exists() else {}
    if {k: v for k, v in anterior.items() if k != 'generado'} == {k: v for k, v in _limpiar(meta).items() if k != 'generado'}:
        meta['generado'] = anterior['generado']
    _escribir_si_cambia(rutas[0], _json(meta))
    _escribir_si_cambia(rutas[1], _json_lineas([h for p in partes for h in p['hipotesis']]))
    _escribir_si_cambia(rutas[2], _json_lineas([c for p in partes for c in p['curvas']]))
    _escribir_si_cambia(rutas[3], _json_lineas([x for p in partes for x in p['parametros']]))
    return rutas


# ─── Qué falta publicar ──────────────────────────────────────────────────────────────────────────

def archivos_panel(salida: Path = SALIDA, pagina: Path = PAGINA) -> dict:
    """{ruta en el artefacto: archivo en disco} de lo que publica la sesión del loop: la página y sus datos."""
    d = Path(salida) / 'datos'
    return {**{n: Path(pagina) / n for n in ARCHIVOS_PAGINA}, **{f'datos/{n}.json': d / f'{n}.json' for n in ('meta', 'hipotesis', 'curvas', 'parametros')}}


def _huella(ruta: Path) -> str:
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()[:16]


def _publicado(estado: Path) -> dict:
    return json.loads(estado.read_text(encoding='utf-8')).get('publicado', {}) if estado.exists() else {}


def pendientes(archivos: dict, estado: Path) -> list:
    """Archivos que existen y cuyo contenido no es el último que se anotó como publicado."""
    publicado = _publicado(estado)
    return [a for a, ruta in archivos.items() if Path(ruta).exists() and publicado.get(a) != _huella(ruta)]


def marcar_publicado(archivos: dict, estado: Path, version: str) -> None:
    """Anota el contenido actual de `archivos` como lo último publicado (se llama solo después de que `publish_files` respondió bien)."""
    publicado = _publicado(estado)
    publicado.update({a: _huella(r) for a, r in archivos.items() if Path(r).exists()})
    _escribir(Path(estado), _json({'slug': SLUG_PANEL, 'version': version,
                                   'cuando': pd.Timestamp.now('UTC').strftime('%Y-%m-%dT%H:%M:%SZ'), 'publicado': publicado}))


def cli(descripcion: str, construir, archivos_de, nombre_estado: str, argv=None) -> int:
    """Línea de comandos del panel: armar, ver qué falta publicar y anotar lo publicado."""
    ap = argparse.ArgumentParser(description=descripcion)
    ap.add_argument('orden', nargs='?', default='construir', choices=('construir', 'pendiente', 'publicado'),
                    help='construir (por defecto): arma los datos y dice qué falta publicar; pendiente: solo lo segundo; '
                         'publicado: anota lo que se acaba de publicar')
    ap.add_argument('--activo', nargs='+', metavar='ACTIVO', help='solo estos activos (por defecto, todos los que tienen corridas)')
    ap.add_argument('--origen', type=Path, default=gc.CARPETA_X5_V5)
    ap.add_argument('--salida', type=Path, default=SALIDA)
    ap.add_argument('--version', help='versión que devolvió publish_files (con `publicado`)')
    args = ap.parse_args(argv)
    archivos, estado = archivos_de(args.salida), args.salida / nombre_estado
    if args.orden == 'publicado':
        if not args.version:
            print('Falta --version con la que devolvió publish_files', file=sys.stderr)
            return 1
        marcar_publicado(archivos, estado, args.version)
        print(f'Anotado como publicado (versión {args.version}); {len(archivos)} archivos mirados.')
        return 0
    if args.orden == 'construir':
        rutas = construir(args)
        if not rutas:
            print(f'No hay corridas en {args.origen}')
        for r in rutas:
            print(f'{r}  ({r.stat().st_size / 1024:,.1f} KB)')
    pend = pendientes(archivos, estado)
    if not pend:
        print('Nada que publicar: lo último que existe ya está publicado.')
        return 0
    print(f'Falta publicar {len(pend)} archivo(s) en el panel {SLUG_PANEL}.')
    print('publish_files con slug, base_version (get_artifact), mode "patch" y estos files:')
    print(json.dumps([{'as': a, 'path': str(archivos[a])} for a in pend], ensure_ascii=False, indent=1))
    print(f'Después: python scripts/{ap.prog} publicado --version <la versión que devuelva>')
    return 0


def _construir(args) -> list:
    rutas = armar(args.origen, args.activo, args.salida)
    meta = args.salida / 'datos' / 'meta.json'
    if rutas and meta.exists():
        for a in json.loads(meta.read_text(encoding='utf-8'))['activos']:
            for av in a.get('avisos', []):
                print(f'AVISO {a["activo"]} {av["hipotesis"]}: no se pudo leer ({av["error"]}); se reintenta con la próxima corrida')
    return rutas


def main(argv=None) -> int:
    return cli('Arma los datos del panel de X5 v5 y dice qué falta publicar.', _construir,
               archivos_panel, 'publicacion.json', argv)


if __name__ == '__main__':
    sys.exit(main())
