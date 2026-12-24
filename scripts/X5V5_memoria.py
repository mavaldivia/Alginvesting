"""
X5V5_memoria.py

Memoria de cada activo en X5 v5 (`[X5V5-D1]`): lo que el loop recuerda entre una iteración y la siguiente, y después de un
corte. Un archivo por activo, `resources/x5/v5/{ACTIVO}/memoria.json` (fuera de git, como lo demás de `resources/`).

    caffeinate -i python scripts/X5V5_memoria.py --activo BTCUSD
    python scripts/X5V5_memoria.py --activo BTCUSD analizar H001 --que-paso "..." --aprendizaje "..." [--sigue "..."]
    python scripts/X5V5_memoria.py --activo BTCUSD leccion "..." --origen "..."
    python scripts/X5V5_memoria.py --activo BTCUSD recalcular [--criterio 3]
    python scripts/X5V5_memoria.py --activo BTCUSD retirar H004 --razon "..." [--lecciones L005 L006]
    python scripts/X5V5_memoria.py --activo BTCUSD reponer H004
    python scripts/X5V5_memoria.py --activo BTCUSD repetidas [--simular]
    python scripts/X5V5_memoria.py --activo BTCUSD descartar [--simular]

Qué guarda:
  - `hipotesis`: todas las que se formularon, también las malas y las quemadas. Cada una con qué cambió, su paso, las
    métricas de su corrida (de principio a fin, como las saca `X5V5_metricas`),
    el resumen de sus variantes si las tenía (con el efecto de cada decisión, cuánto pesa la semilla y la confiabilidad
    de la ganadora, de `analisis.json`)
    y su análisis.
  - `mejor`: la de mayor puntaje según el criterio vigente (`mt.evaluar`), con la `frontera` al lado y la lista de
    `mejores` que hubo en el tiempo. Una corrida peor no la cambia: se vuelve a evaluar todo el historial y la mejor es la
    misma mientras nadie la supere.
  - `errores`: los errores técnicos (`errores/` de `X5V5_correr`), aparte de los resultados: una hipótesis que falló no
    tiene puntaje, y cada falla suma a su cuenta (`fallas`).
  - `lecciones`: lo aprendido, con su origen. Parte con las tres de X5_V4 (`P1`, `Q3`, `P3`) y el loop agrega las suyas.
  - `retirada` (dentro de una hipótesis, `[X5V5-F10b]`): la razón de Mauricio para sacarla del mapa. Una hipótesis con un
    supuesto falso en cómo se formuló o se midió no es concluyente: no cuenta para `mejor`, `frontera`, `quemadas`, el panel
    ni el resumen, no bloquea formular otra y no se le muestra al loop. Su carpeta y su archivo `H*.py` quedan en disco, y
    `reanudar` no la revive: la memoria manda sobre el disco en esto. Las lecciones que nacieron solo de ella quedan
    marcadas y dejan de verse. `reponer` deshace el retiro.
  - `retirada` con `repetida_de` (`[X5V5-F12]`): la hipótesis quedó en el mismo punto (valor final, peor caída y puntaje) que
    otra y se retira sola al cerrar la iteración (`retirar_repetidas`). Si son parecidas queda la de mejor puntaje; si son
    idénticas, la de ID más reciente. No tiene supuesto falso: sus lecciones valen y lo formulado sobre ella no se reformula.
    Se le borra la carpeta de corrida (`carpeta_borrada`; queda su `H###.py` y su línea aquí) y por eso `reponer` no la repone.
    Va siempre antes de elegir las mejores (`[X5V5-F13]`): las 8 mejores se eligen entre las que quedan.
  - `descartada` (`[X5V5-F13]`): una hipótesis vigente que quedó fuera de las 8 mejores. Se le borra la carpeta de corrida y
    queda su `H###.py` (en git) y su línea aquí, con la idea, el mecanismo, los números finales y el análisis, para que el loop
    no repita lo ya probado; se puede rehacer con `X5V5_correr.py --rehacer`. No cuenta para `mejor`, `frontera`, el panel ni
    el resumen (salvo para contar iteraciones) y `reanudar` no la da por faltante. Se aplica al cerrar cada iteración, después
    de retirar las repetidas; `descartar --simular` lista lo que sacaría sin tocar nada.

  - `variantes.pendientes` (dentro de la corrida, `[X5V5-R5]`): la corrida de una hipótesis cortada por el tope de 2 horas dice
    cuántos backtestings corrieron de los programados. `texto_estado` lo muestra bajo "Cortadas por el tope de tiempo" para que quien
    formula la siguiente lo vea sin pedirlo; el detalle (valores y semillas que faltaron) está en `pendientes.json` de su carpeta.

Pasos de una iteración y punto de reanudación. Una hipótesis pasa por tres pasos, y cada uno queda confirmado cuando existe
su resultado en disco:

    formulada  (el archivo `H00k.py` existe y la revisión lo acepta)
    corrida    (la carpeta de la corrida tiene su `corrida.json`: `X5V5_correr` la renombra recién al terminar)
    analizada  (hay `que_paso` y `aprendizaje`; cierra la iteración)

Solo puede haber una hipótesis abierta (sin analizar) por activo. `reanudar` mira la memoria y el disco, deja la memoria
al día con lo que haya y dice qué toca: formular una nueva, correr la abierta o analizarla. Si el proceso murió entre dos
pasos (la corrida terminó pero no alcanzó a anotarse, el archivo de la hipótesis se escribió y no se registró), el disco
manda: el paso se da por confirmado. Si murió a mitad de un paso, ese paso se repite (`X5V5_correr` no deja nada a medias).
La memoria se escribe entera y de una vez (archivo temporal más `os.replace`): un corte en cualquier momento deja la
versión anterior completa, nunca una mitad.

Criterio. La memoria guarda la versión del criterio con que decide la mejor (`mt.VERSION_CRITERIO` al crearla). Cambiar de
criterio o de pesos no repite corridas: `recalcular` vuelve a leer lo guardado y a decidir (`[X5V5-D5]`).
"""

import argparse
import json
import os
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import NamedTuple

import config as gc
import X5V5_hipotesis as hip
import X5V5_metricas as mt

VERSION = 1
NOMBRE = 'memoria.json'
PASOS = ('formulada', 'corrida', 'analizada')
ID_EN_TEXTO = re.compile(r'\bH\d{3}\b')
QUE_SIGUE = {'formulada': 'correr', 'corrida': 'analizar'}
CAMPOS_RESUMEN = ('puntaje', 'valor_final', 'resultado', 'peor_caida', 'caida_dias', 'recuperada', 'max_oa', 'compras',
                  'costo_spread_usd', 'nivel_riesgo', 'zona', 'quemada', 'compras_anio', 'opera')

# Lo aprendido en X5_V4 con el simulador de ese entonces (BTCUSD, 4 años). Con lo que el loop aprenda se agrega a esta lista.
LECCIONES_X5V4 = (
    ('X5V4-P1', 'El estado del mercado no ayudó: en BTCUSD la misma configuración rápida (pérdida máxima 233 a 300 con tope 0,50 a '
                '0,67) ganó en los 30 casos de 5 variables de estado por 2 horizontes, y la política que cambiaba la configuración '
                'según el estado perdió contra la mejor fija (el placebo, sin señal). Mover A, factor_B, pérdida máxima o tope '
                'según el estado exige mostrar primero señal en otro activo o con variables nuevas.'),
    ('X5V4-Q3', 'Bajar el tope cuando la cuenta cae protege pero cuesta: baja la casi quema entre 2 y 7 puntos y mejora el peor '
                '10 % entre 171 y 381 USD, y a cambio pierde entre 24 y 131 USD de ganancia media, porque deja de comprar justo '
                'cuando el precio está más bajo. No le ganó a la regla fija de la demo.'),
    ('X5V4-P3', 'La quema empieza sobre tope 1,0: hasta 1,0 es 0 %, entre 1,0 y 1,25 ya es 1,9 % y desde 2,5 se clava en ~19 %. '
                'Pasar de 1,0 suma ~220 USD de ganancia media a cambio de empezar a quemar. La pérdida máxima no mueve ese '
                'punto de quiebre: solo el colchón.'),
)


class MemoriaCorrupta(RuntimeError):
    """El archivo de memoria no se puede leer. No se reemplaza solo: se perdería lo anotado."""


class IteracionAbierta(RuntimeError):
    """Se quiere formular una hipótesis habiendo otra sin analizar."""


class SinCorrida(RuntimeError):
    """Se pide algo que necesita una corrida y no hay una completa guardada."""


class Registro(NamedTuple):
    hipotesis: str
    puntaje: float
    quemada: bool
    mejor: str | None        # la mejor tras este registro
    nueva_mejor: bool        # esta hipótesis pasó a ser la mejor
    entro_a_frontera: bool   # esta hipótesis no estaba en la frontera y ahora sí


class Reanudacion(NamedTuple):
    siguiente: str                  # 'formular', 'correr' o 'analizar'
    hipotesis: str | None           # la abierta; con 'formular', la que se sugiere formular (H00k siguiente)
    ultimo_confirmado: str | None   # paso confirmado de la abierta; con 'formular', None
    avisos: list


# ─── Archivo ──────────────────────────────────────────────────────────────────────────────────────

def ruta_de(activo: str, destino: Path = gc.CARPETA_X5_V5) -> Path:
    return Path(destino) / activo / NOMBRE


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def _json(obj) -> str:
    return json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True, default=str) + '\n'


def _nueva(activo: str) -> dict:
    ahora = _ahora()
    return {'version': VERSION, 'activo': activo, 'criterio': mt.VERSION_CRITERIO, 'creada': ahora, 'actualizada': ahora,
            'lecciones': [{'id': f'L{i:03d}', 'texto': t, 'origen': o, 'fecha': ahora}
                          for i, (o, t) in enumerate(LECCIONES_X5V4, 1)],
            'hipotesis': {}, 'errores': [], 'mejor': None, 'frontera': [], 'quemadas': [], 'mejores': []}


def _leer(activo: str, destino: Path) -> dict | None:
    ruta = ruta_de(activo, destino)
    if not ruta.exists():
        return None
    try:
        mem = json.loads(ruta.read_text(encoding='utf-8'))
    except (OSError, ValueError) as e:
        raise MemoriaCorrupta(f'{ruta} no se puede leer ({e}). No la reemplazo sola: revísala o restáurala.') from e
    if mem.get('version') != VERSION or mem.get('activo') != activo:
        raise MemoriaCorrupta(f'{ruta} no es la memoria versión {VERSION} de {activo}.')
    return mem


def _escribir(mem: dict, destino: Path) -> None:
    """Escribe todo en un archivo temporal y lo cambia por el definitivo de una vez: un corte deja la versión anterior."""
    mem['actualizada'] = _ahora()
    ruta = ruta_de(mem['activo'], destino)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    for viejo in ruta.parent.glob(f'.{NOMBRE}.*.tmp'):
        viejo.unlink(missing_ok=True)
    tmp = ruta.with_name(f'.{NOMBRE}.{os.getpid()}.tmp')
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(_json(mem))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, ruta)


def abrir(activo: str, destino: Path = gc.CARPETA_X5_V5) -> dict:
    """La memoria del activo; si no existe la crea con las lecciones de X5_V4."""
    mem = _leer(activo, destino)
    if mem is None:
        mem = _nueva(activo)
        _escribir(mem, destino)
    return mem


# ─── Cambios en el diccionario (sin tocar el disco) ───────────────────────────────────────────────

def _vigentes(mem: dict) -> dict:
    """Las hipótesis que no se retiraron."""
    return {h: e for h, e in mem['hipotesis'].items() if not e.get('retirada')}


def _en_juego(mem: dict) -> dict:
    """Las vigentes que siguen en el mapa: sin las retiradas ni las que quedaron fuera de las 8 mejores (`[X5V5-F13]`)."""
    return {h: e for h, e in _vigentes(mem).items() if not e.get('descartada')}


def _abiertas(mem: dict) -> list:
    return sorted(h for h, e in _vigentes(mem).items() if e['paso'] != 'analizada')


def _entrada(declaracion: dict) -> dict:
    return {'paso': 'formulada', 'formulada': _ahora(), 'cambio': declaracion['cambio'],
            'compara_con': declaracion.get('compara_con'), 'mecanismo': declaracion['mecanismo'],
            'comprobacion': declaracion['comprobacion'], 'fallas': 0, 'corrida': None, 'analisis': None}


def _formular(mem: dict, declaracion: dict) -> bool:
    """Anota la hipótesis como formulada. False si ya estaba. Con otra abierta no deja formular."""
    id_ = declaracion['id']
    if id_ in mem['hipotesis']:
        return False
    abiertas = _abiertas(mem)
    if abiertas:
        raise IteracionAbierta(f'{abiertas[0]} sigue abierta (paso {mem["hipotesis"][abiertas[0]]["paso"]}): '
                               f'hay que analizarla antes de formular {id_}.')
    mem['hipotesis'][id_] = _entrada(declaracion)
    return True


def _resumen(m: dict) -> dict:
    r = {k: m[k] for k in CAMPOS_RESUMEN}
    r.update({k: m[k] for k in ('f1', 'f2', 'f3', 'puntaje_v2') if k in m})
    r['hasta'] = str(m['hasta'])
    r['por_anio'] = {str(a): v for a, v in m['por_anio'].items()}
    return r


def _poner_corrida(mem: dict, id_: str, carpeta: Path) -> None:
    """Lee la corrida guardada y la anota. Si la hipótesis no estaba, la crea con su declaración."""
    corrida = json.loads((carpeta / 'corrida.json').read_text(encoding='utf-8'))
    e = mem['hipotesis'].get(id_) or _entrada(corrida['declaracion'])
    e['corrida'] = {'registrada': _ahora(), 'huella_hipotesis': corrida['huella_hipotesis'],
                    'version_codigo': corrida['version_codigo'], 'metricas': _resumen(mt.de_corrida(carpeta)),
                    'variantes': corrida.get('variantes'), 'efecto_por_decision': None, 'semilla': None,
                    'confiabilidad': None}
    if (carpeta / 'analisis.json').exists():   # lo que dejó una hipótesis con variantes: qué decisión mueve el puntaje y cuánto la semilla
        analisis = json.loads((carpeta / 'analisis.json').read_text(encoding='utf-8'))
        e['corrida'].update({k: analisis.get(k) for k in ('efecto_por_decision', 'semilla', 'confiabilidad')})
    if e['paso'] == 'formulada':
        e['paso'] = 'corrida'
    mem['hipotesis'][id_] = e


def _decidir_mejor(mem: dict) -> tuple:
    """Vuelve a evaluar todo el historial. Devuelve (nueva mejor o None, entraron a la frontera)."""
    metricas = {h: e['corrida']['metricas'] for h, e in _en_juego(mem).items() if e['corrida']}
    if not metricas:   # sin hipótesis en juego con corrida (p. ej. se retiró la única): no queda mejor
        mem['mejor'], mem['frontera'], mem['quemadas'] = None, [], []
        return None, set()
    ev = mt.evaluar(metricas, mem['criterio'])
    antes = mem['mejor']['hipotesis'] if mem['mejor'] else None
    entraron = set(ev.frontera) - set(mem['frontera'])
    mem['frontera'], mem['quemadas'] = list(ev.frontera), list(ev.quemadas)
    nueva = None
    if ev.mejor != antes:
        mem['mejor'] = ({'hipotesis': ev.mejor, 'puntaje': metricas[ev.mejor]['puntaje'], 'criterio': mem['criterio'],
                         'desde': _ahora()} if ev.mejor else None)
        if ev.mejor:
            mem['mejores'].append(dict(mem['mejor']))
            nueva = ev.mejor
    elif ev.mejor:
        mem['mejor']['puntaje'] = metricas[ev.mejor]['puntaje']
    return nueva, entraron


def _registro(mem: dict, id_: str) -> Registro:
    nueva, entraron = _decidir_mejor(mem)
    m = mem['hipotesis'][id_]['corrida']['metricas']
    return Registro(id_, m['puntaje'], m['quemada'], mem['mejor']['hipotesis'] if mem['mejor'] else None,
                    nueva == id_, id_ in entraron)


def _errores_nuevos(mem: dict, carpeta_activo: Path, avisos: list) -> None:
    ya = {x['archivo'] for x in mem['errores']}
    for ruta in sorted((carpeta_activo / 'errores').glob('*.json')) if (carpeta_activo / 'errores').exists() else []:
        if ruta.name in ya:
            continue
        try:
            d = json.loads(ruta.read_text(encoding='utf-8'))
            mem['errores'].append({'hipotesis': d['hipotesis'], 'fecha': d['fecha'], 'tipo': d['tipo'],
                                   'mensaje': d['mensaje'], 'ts_simulado': d.get('ts_simulado'), 'archivo': ruta.name})
        except (OSError, ValueError, KeyError) as e:
            avisos.append(f'no pude leer el error {ruta.name} ({e})')
            continue
        h = mem['hipotesis'].get(d['hipotesis'])
        if h is not None and h['paso'] == 'formulada':
            h['fallas'] += 1


def _siguiente_id(mem: dict, activo: str, destino: Path, carpeta_hipotesis: Path) -> str:
    ids = set(mem['hipotesis']) | {c.name for c in mt.corridas(activo, destino, con_retiradas=True)}
    raiz = Path(carpeta_hipotesis) / activo
    ids |= {p.stem for p in raiz.glob('H*.py')} if raiz.exists() else set()
    numeros = [int(hip.ID.match(i).group(1)) for i in ids if hip.ID.match(i)]
    return f'H{max(numeros, default=-1) + 1:03d}'


# ─── Pasos (cada uno lee, cambia y escribe de una vez) ────────────────────────────────────────────

def registrar_formulada(activo: str, id_: str, destino: Path = gc.CARPETA_X5_V5,
                        carpeta_hipotesis: Path = gc.CARPETA_X5_V5_HIPOTESIS) -> str:
    """Confirma el paso `formulada` si el archivo de la hipótesis pasa la revisión. Devuelve su paso."""
    cargada = hip.cargar(activo, id_, carpeta_hipotesis)
    mem = abrir(activo, destino)
    if _formular(mem, cargada.declaracion):
        _escribir(mem, destino)
    return mem['hipotesis'][id_]['paso']


def registrar_corrida(activo: str, id_: str, destino: Path = gc.CARPETA_X5_V5) -> Registro:
    """Confirma el paso `corrida` con lo guardado en `{destino}/{activo}/{id_}/` y vuelve a decidir la mejor."""
    carpeta = Path(destino) / activo / id_
    if not (carpeta / 'corrida.json').exists():
        raise SinCorrida(f'{activo} {id_}: no hay una corrida completa en {carpeta}.')
    mem = abrir(activo, destino)
    _poner_corrida(mem, id_, carpeta)
    registro = _registro(mem, id_)
    _escribir(mem, destino)
    return registro


def registrar_analisis(activo: str, id_: str, que_paso: str, aprendizaje: str, sigue: str | None = None,
                       destino: Path = gc.CARPETA_X5_V5) -> None:
    """Confirma el paso `analizada` y cierra la iteración. `que_paso`: qué cambió y en qué periodos funcionó o falló, contra
    H_0, la mejor y el historial; `aprendizaje`: qué se concluye; `sigue`: qué se prueba después."""
    for nombre, texto in (('que_paso', que_paso), ('aprendizaje', aprendizaje)):
        if len((texto or '').strip()) < hip.MIN_TEXTO:
            raise ValueError(f'{nombre} es muy corto: dilo en al menos {hip.MIN_TEXTO} caracteres.')
    mem = abrir(activo, destino)
    e = mem['hipotesis'].get(id_)
    if e is None or e['corrida'] is None:
        raise SinCorrida(f'{activo} {id_}: no tiene corrida registrada, no se puede analizar.')
    e['analisis'] = {'fecha': _ahora(), 'que_paso': que_paso.strip(), 'aprendizaje': aprendizaje.strip(),
                     'sigue': sigue.strip() if sigue else None}
    e['paso'] = 'analizada'
    _escribir(mem, destino)


def agregar_leccion(activo: str, texto: str, origen: str, destino: Path = gc.CARPETA_X5_V5) -> str:
    """Anota una lección y devuelve su id (`L004`, ...). `origen`: de dónde sale (una hipótesis, un informe)."""
    if len((texto or '').strip()) < hip.MIN_TEXTO or not (origen or '').strip():
        raise ValueError(f'la lección necesita un texto de al menos {hip.MIN_TEXTO} caracteres y su origen.')
    mem = abrir(activo, destino)
    id_ = f'L{len(mem["lecciones"]) + 1:03d}'
    mem['lecciones'].append({'id': id_, 'texto': texto.strip(), 'origen': origen.strip(), 'fecha': _ahora()})
    _escribir(mem, destino)
    return id_


def recalcular(activo: str, criterio: int | None = None, destino: Path = gc.CARPETA_X5_V5) -> str | None:
    """Vuelve a leer las corridas guardadas (por si cambiaron los pesos de la ficha) y decide la mejor con el criterio
    pedido, o con el vigente. No repite ninguna corrida. Devuelve la mejor."""
    if criterio is not None and criterio not in mt.CRITERIOS:
        raise ValueError(f'el criterio {criterio} no existe (hay {sorted(mt.CRITERIOS)}).')
    mem = abrir(activo, destino)
    if criterio is not None and criterio != mem['criterio']:
        mem['criterio'] = criterio
        mem['mejor'] = None   # con otro criterio la decisión es nueva y queda anotada, aunque salga la misma hipótesis
    for h, e in mem['hipotesis'].items():
        carpeta = Path(destino) / activo / h
        if e['corrida'] is not None and (carpeta / 'corrida.json').exists():
            _poner_corrida(mem, h, carpeta)
    _decidir_mejor(mem)
    _escribir(mem, destino)
    return mem['mejor']['hipotesis'] if mem['mejor'] else None


# ─── Retirar ──────────────────────────────────────────────────────────────────────────────────────

def _ids_de(texto: str) -> set:
    return {m.group(0) for m in ID_EN_TEXTO.finditer(texto or '')}


def _retirar(mem: dict, id_: str, razon: str, lecciones: tuple = (), repetida_de: str | None = None) -> tuple:
    """Marca `id_` como retirada en el diccionario (sin tocar el disco ni decidir la mejor). Con `repetida_de` (`[X5V5-F12]`)
    no marca lecciones: lo que se aprendió de ella vale, es lo mismo que enseña la que queda. Devuelve
    `(era_la_mejor, lecciones marcadas, lecciones por revisar)`."""
    if len((razon or '').strip()) < hip.MIN_TEXTO:
        raise ValueError(f'la razón es muy corta: dila en al menos {hip.MIN_TEXTO} caracteres.')
    e = mem['hipotesis'].get(id_)
    if e is None:
        raise ValueError(f'{mem["activo"]} {id_}: no está en la memoria.')
    if e.get('retirada'):
        raise ValueError(f'{mem["activo"]} {id_}: ya está retirada ({e["retirada"]["razon"]}).')
    if repetida_de is not None and (repetida_de == id_ or repetida_de not in _en_juego(mem)):
        raise ValueError(f'{mem["activo"]} {id_}: no puede repetir a {repetida_de}, que no es una hipótesis vigente distinta.')
    por_id = {x['id']: x for x in mem['lecciones']}
    desconocidas = [x for x in lecciones if x not in por_id]
    if desconocidas:
        raise ValueError(f'no existen las lecciones {", ".join(desconocidas)}.')
    marcadas, revisar = set(lecciones), []
    for x in mem['lecciones'] if repetida_de is None else []:
        nombradas = _ids_de(x['origen'])
        if id_ in nombradas and not x.get('retirada'):
            (marcadas.add(x['id']) if nombradas == {id_} else revisar.append(x['id']))
    ahora = _ahora()
    for x_id in marcadas:
        por_id[x_id]['retirada'] = {'por': id_, 'fecha': ahora}
    era_la_mejor = bool(mem['mejor'] and mem['mejor']['hipotesis'] == id_)
    e['retirada'] = {'razon': razon.strip(), 'fecha': ahora, 'era_la_mejor': era_la_mejor, 'lecciones': sorted(marcadas)}
    if repetida_de is not None:
        e['retirada']['repetida_de'] = repetida_de
    return era_la_mejor, sorted(marcadas), [x for x in revisar if x not in marcadas]


def retirar(activo: str, id_: str, razon: str, lecciones: tuple = (), destino: Path = gc.CARPETA_X5_V5) -> dict:
    """Saca `id_` del mapa (`[X5V5-F10b]`): una hipótesis con un supuesto falso en cómo se formuló o se midió no es
    concluyente. No borra su carpeta. Marca como retiradas las lecciones cuyo origen nombra solo a `id_` y las de `lecciones`;
    las que nombran a `id_` y a otra hipótesis no se tocan y se devuelven en `revisar`, para que Mauricio decida.
    Devuelve `{'mejor': la mejor tras el retiro, 'era_la_mejor': bool, 'lecciones': [...], 'revisar': [...]}`."""
    mem = abrir(activo, destino)
    era_la_mejor, marcadas, revisar = _retirar(mem, id_, razon, lecciones)
    _decidir_mejor(mem)
    _escribir(mem, destino)
    return {'mejor': mem['mejor']['hipotesis'] if mem['mejor'] else None, 'era_la_mejor': era_la_mejor,
            'lecciones': marcadas, 'revisar': revisar}


# ─── Repetidas (`[X5V5-F12]`) ─────────────────────────────────────────────────────────────────────

# Dos hipótesis del mismo activo se repiten si en valor final, peor caída y puntaje quedan en el mismo punto: en el panel se
# ven una encima de la otra. Entre parecidas queda la de mejor puntaje; entre idénticas, la última (Mauricio, 2026-12-24). El puntaje se mira porque con los dos primeros iguales lo único que lo mueve es el error estándar
# entre semillas (`F3`): dos puntos juntos pueden diferir en puntaje hasta en 0,4, y retirar la de mayor puntaje cambiaría la
# mejor sin que nada lo justifique. Los umbrales se afinan mirando el panel.
TOL_VALOR = 0.01      # valor final: diferencia relativa
TOL_CAIDA = 0.005     # peor caída: 0,5 puntos
TOL_PUNTAJE = 0.02    # puntaje: en unidades de puntaje (cada término pesa 1 en promedio, por los pesos de la ficha)


def _numero(id_: str) -> int:
    return int(id_[1:])


def _se_repiten(a: dict, b: dict) -> bool:
    return (a['quemada'] == b['quemada']
            and abs(a['valor_final'] - b['valor_final']) <= TOL_VALOR * max(abs(a['valor_final']), abs(b['valor_final']))
            and abs(a['peor_caida'] - b['peor_caida']) <= TOL_CAIDA
            and abs(a['puntaje'] - b['puntaje']) <= TOL_PUNTAJE)


def _orden(m: dict, h: str) -> tuple:
    """Quién va primero al elegir la que queda: el mayor puntaje y, si empatan (idénticas: mismo valor final, peor caída y
    puntaje), el ID más reciente. El puntaje se redondea a 6 decimales para que el ruido de los números no rompa el empate."""
    return round(m['puntaje'], 6), _numero(h)


def repetidas(mem: dict, solo: str | None = None) -> dict:
    """`{retirada: la que queda}` entre las hipótesis vigentes con iteración cerrada. Si son parecidas (dentro de los umbrales)
    queda la de mejor puntaje; si son idénticas, la de ID más reciente. Nadie está exento: ni H000 ni la mejor. Se recorre de la
    de mejor puntaje a la peor y cada una se compara solo con las que quedan, así una cadena de parecidos no arrastra a las que
    ya se ven distintas de la que queda. Con `solo` (el chequeo de cada iteración), únicamente los retiros que involucran a esa
    hipótesis: o ella se retira, o es la que queda. Las repetidas que ya existían entre otras no se tocan solas."""
    cerradas = {h: e['corrida']['metricas'] for h, e in _en_juego(mem).items() if e['paso'] == 'analizada' and e['corrida']}
    if solo is not None:
        if solo not in cerradas:
            return {}
        cerradas = {h: m for h, m in cerradas.items() if h == solo or _se_repiten(m, cerradas[solo])}
    quedan, retiradas = [], {}
    for h in sorted(cerradas, key=lambda h: _orden(cerradas[h], h), reverse=True):
        q = next((q for q in quedan if _se_repiten(cerradas[h], cerradas[q])), None)
        if q is None:
            quedan.append(h)
        else:
            retiradas[h] = q
    return {h: q for h, q in retiradas.items() if solo is None or solo in (h, q)}


def _razon_repetida(mem: dict, h: str, q: str) -> str:
    a, b = (mem['hipotesis'][x]['corrida']['metricas'] for x in (h, q))
    queda = ('son idénticas: queda la de ID más reciente' if round(a['puntaje'], 6) == round(b['puntaje'], 6)
             else 'son parecidas: queda la de mejor puntaje')
    return (f'repetida de {q}: valor final {a["valor_final"]:,.2f} contra {b["valor_final"]:,.2f}, peor caída {a["peor_caida"]:.1%} '
            f'contra {b["peor_caida"]:.1%}, puntaje {a["puntaje"]:.3f} contra {b["puntaje"]:.3f}; {queda}.')


def carpetas_de_repetidas(mem: dict, activo: str, destino: Path = gc.CARPETA_X5_V5) -> list:
    """Hipótesis ya retiradas por repetidas cuya carpeta de corrida sigue en disco (`[X5V5-F13]`: de lo retirado por repetido
    no se guarda la corrida)."""
    return sorted(h for h, e in mem['hipotesis'].items()
                  if (e.get('retirada') or {}).get('repetida_de') and (Path(destino) / activo / h).exists())


def retirar_repetidas(activo: str, destino: Path = gc.CARPETA_X5_V5, solo: str | None = None, simular: bool = False) -> dict:
    """Retira las repetidas (`repetidas`) con su razón y su `repetida_de` y les borra la carpeta de corrida: queda su `H###.py`
    y su línea en la memoria, y el sistema guarda solo las 8 mejores (`[X5V5-F13]`). También borra las carpetas de repetidas
    ya retiradas que hayan quedado en disco. Primero se escribe la marca (`carpeta_borrada`) y después se borra: un corte
    entre las dos cosas se arregla en la próxima pasada. `simular` solo calcula la lista. Devuelve `{retirada: la que queda}`."""
    mem = abrir(activo, destino)
    grupos = repetidas(mem, solo)
    if simular:
        return grupos
    sobras = carpetas_de_repetidas(mem, activo, destino)
    if not grupos and not sobras:
        return grupos
    for h, q in grupos.items():
        _retirar(mem, h, _razon_repetida(mem, h, q), repetida_de=q)
    for h in [*grupos, *sobras]:
        mem['hipotesis'][h]['retirada']['carpeta_borrada'] = True
    _decidir_mejor(mem)
    _escribir(mem, destino)
    for h in [*grupos, *sobras]:
        _borrar_carpeta(destino, activo, h)
    return grupos


def reponer(activo: str, id_: str, destino: Path = gc.CARPETA_X5_V5) -> str | None:
    """Deshace `retirar`: la hipótesis y las lecciones que ese retiro marcó vuelven al mapa. Devuelve la mejor."""
    mem = abrir(activo, destino)
    e = mem['hipotesis'].get(id_)
    if e is None or not e.get('retirada'):
        raise ValueError(f'{activo} {id_}: no está retirada.')
    if e['retirada'].get('carpeta_borrada'):
        raise ValueError(f'{activo} {id_}: su carpeta de corrida se borró al retirarla por repetida de '
                         f'{e["retirada"].get("repetida_de")}; reponerla la dejaría sin corrida. Se rehace desde su .py.')
    del e['retirada']
    for x in mem['lecciones']:
        if (x.get('retirada') or {}).get('por') == id_:
            del x['retirada']
    _decidir_mejor(mem)
    _escribir(mem, destino)
    return mem['mejor']['hipotesis'] if mem['mejor'] else None


# ─── Solo las 8 mejores (`[X5V5-F13]`) ────────────────────────────────────────────────────────────

MEJORES_EN_DISCO = 8   # por activo; igual a `X5V5_panel.PUESTOS_COLOR`


def fuera_de_las_8(mem: dict) -> dict:
    """`{hipótesis: puesto}` de las que están en juego, con iteración cerrada y corrida, y no quedan entre las
    `MEJORES_EN_DISCO` mejores según el criterio de la memoria (puesto 9 en adelante; las quemadas van al final del orden).
    Se llama después de retirar las repetidas: las 8 se eligen entre las que quedan."""
    cerradas = {h: e['corrida']['metricas'] for h, e in _en_juego(mem).items() if e['paso'] == 'analizada' and e['corrida']}
    orden = mt.ordenar(cerradas, mem['criterio'])
    return {h: i for i, h in enumerate(orden, 1) if i > MEJORES_EN_DISCO}


def _borrar_carpeta(destino: Path, activo: str, id_: str) -> None:
    carpeta = Path(destino) / activo / id_
    if not hip.ID.match(id_) or carpeta.parent != Path(destino) / activo:
        raise ValueError(f'{carpeta}: no es la carpeta de una hipótesis.')
    shutil.rmtree(carpeta, ignore_errors=True)


def descartar_fuera_de_las_8(activo: str, destino: Path = gc.CARPETA_X5_V5, simular: bool = False) -> dict:
    """Marca como `descartada` a las que quedan fuera de las 8 mejores y les borra la carpeta de corrida; queda su
    `H###.py` y su línea en la memoria (idea, números finales, análisis). Primero se escribe la marca y después se borra: un
    corte entre los dos deja la carpeta fuera de todo (`mt.corridas`) y la próxima vez se borra. `simular` solo lista.
    Devuelve `{descartada: puesto}`."""
    mem = abrir(activo, destino)
    fuera = fuera_de_las_8(mem)
    if simular:
        return fuera
    sobras = [h for h, e in mem['hipotesis'].items() if e.get('descartada') and (Path(destino) / activo / h).exists()]
    if fuera:
        ahora = _ahora()
        for h, puesto in fuera.items():
            mem['hipotesis'][h]['descartada'] = {'fecha': ahora, 'puesto': puesto,
                                                 'razon': f'quedó en el puesto {puesto}, fuera de las {MEJORES_EN_DISCO} mejores'}
        _decidir_mejor(mem)
        _escribir(mem, destino)
    for h in [*fuera, *sobras]:
        _borrar_carpeta(destino, activo, h)
    return fuera


def sobre_retirada(mem: dict) -> dict:
    """{hipótesis vigente: la retirada de la que viene}: sigue `compara_con` (la hipótesis base) hasta dar con una retirada.
    Una hipótesis formulada sobre una retirada hereda su supuesto falso: hay que reformularla desde las vigentes. Una retirada
    por repetida (`[X5V5-F12]`) no tiene supuesto falso: se sigue de largo por su `compara_con`."""
    salida = {}
    for h, e in _en_juego(mem).items():
        visto, base = set(), e.get('compara_con')
        while base and base not in visto:
            visto.add(base)
            retirada = (mem['hipotesis'].get(base) or {}).get('retirada')
            if retirada and not retirada.get('repetida_de'):
                salida[h] = base
                break
            base = (mem['hipotesis'].get(base) or {}).get('compara_con')
    return salida


# ─── Reanudar ─────────────────────────────────────────────────────────────────────────────────────

def _sincronizar(mem: dict, activo: str, destino: Path, carpeta_hipotesis: Path) -> list:
    """Pone la memoria al día con el disco: corridas terminadas, archivos de hipótesis y errores que no estaban anotados."""
    avisos = []
    for carpeta in mt.corridas(activo, destino):
        e = mem['hipotesis'].get(carpeta.name)
        if e is None or e['corrida'] is None:
            try:
                _poner_corrida(mem, carpeta.name, carpeta)
            except Exception as ex:   # noqa: BLE001 -- una corrida rota no debe impedir retomar las demás
                avisos.append(f'no pude leer la corrida {carpeta.name} ({type(ex).__name__}: {ex})')
    raiz = Path(carpeta_hipotesis) / activo
    for ruta in sorted(raiz.glob('H*.py')) if raiz.exists() else []:
        if not hip.ID.match(ruta.stem) or ruta.stem in mem['hipotesis']:
            continue
        try:
            _formular(mem, hip.cargar(activo, ruta.stem, carpeta_hipotesis).declaracion)
        except hip.HipotesisInvalida as ex:
            avisos.append(f'{ruta.name} no pasa la revisión (¿se cortó mientras se escribía?): {"; ".join(map(str, ex.args[0]))}')
        except IteracionAbierta as ex:
            avisos.append(f'{ruta.name} no se anotó: {ex}')
    _errores_nuevos(mem, Path(destino) / activo, avisos)
    for h, e in mem['hipotesis'].items():
        if e['corrida'] is not None and not e.get('descartada') and not (e.get('retirada') or {}).get('carpeta_borrada') \
                and not (Path(destino) / activo / h / 'corrida.json').exists():
            avisos.append(f'{h} tiene corrida anotada pero su carpeta ya no está en {Path(destino) / activo}')
    _decidir_mejor(mem)
    return avisos


def reanudar(activo: str, destino: Path = gc.CARPETA_X5_V5, carpeta_hipotesis: Path = gc.CARPETA_X5_V5_HIPOTESIS) -> Reanudacion:
    """Deja la memoria al día con el disco y dice qué toca. Es lo primero que hace cada iteración del loop."""
    mem = abrir(activo, destino)
    avisos = _sincronizar(mem, activo, destino, carpeta_hipotesis)
    _escribir(mem, destino)
    abiertas = _abiertas(mem)
    if len(abiertas) > 1:
        avisos.append(f'hay más de una hipótesis abierta ({", ".join(abiertas)}): sigo con la más antigua.')
    if not abiertas:
        return Reanudacion('formular', _siguiente_id(mem, activo, destino, carpeta_hipotesis), None, avisos)
    e = mem['hipotesis'][abiertas[0]]
    if e['fallas']:
        avisos.append(f'{abiertas[0]} ya falló {e["fallas"]} {"vez" if e["fallas"] == 1 else "veces"} al correr (ver `errores`).')
    return Reanudacion(QUE_SIGUE[e['paso']], abiertas[0], e['paso'], avisos)


# ─── Línea de comandos ────────────────────────────────────────────────────────────────────────────

def pendientes_de(e: dict) -> dict | None:
    """Lo que no alcanzó a correr una hipótesis cortada por el tope de tiempo (`[X5V5-R5]`), tal como lo dejó su corrida; None
    si corrió todo."""
    return ((e.get('corrida') or {}).get('variantes') or {}).get('pendientes')


def _cortadas_por_tiempo(mem: dict) -> list:
    """El mensaje para quien formula la hipótesis siguiente: qué hipótesis en juego no corrieron todo lo programado y cuánto
    faltó. Sale solo, sin que nadie lo pida; el detalle (qué valores y qué semillas) está en `pendientes.json` de su corrida."""
    cortadas = {h: pendientes_de(e) for h, e in sorted(_en_juego(mem).items()) if pendientes_de(e)}
    if not cortadas:
        return []
    lineas = ['Cortadas por el tope de tiempo (no corrieron todo lo programado; el análisis solo usa las combinaciones que '
              'terminaron todas sus semillas):']
    for h, p in cortadas.items():
        lineas.append(f'  {h}: corrieron {p["hechas"]:,} de {p["programadas"]:,} backtestings en {p["segundos"] / 3600:.1f} horas '
                      f'({p["completas"]:,} de {p["combinaciones"]:,} combinaciones completas'
                      + (f', {p["a_medias"]} a medias' if p['a_medias'] else '') + f'). Faltaron {p["faltan"]:,}; '
                      f'el detalle está en {p["archivo"]}, en la carpeta de {h}.')
    lineas.append('  La siguiente puede correr lo que faltó, achicar lo que tenía de más o sumar lo que salga de lo que sí corrió: '
                  'lo decide quien la formula, mirando ese detalle.')
    return lineas


def texto_estado(mem: dict, r: Reanudacion) -> str:
    lineas = [f'{mem["activo"]}: memoria (criterio v{mem["criterio"]})']
    if mem['mejor']:
        m = mem['hipotesis'][mem['mejor']['hipotesis']]['corrida']['metricas']
        lineas.append(f'Mejor: {mem["mejor"]["hipotesis"]}, puntaje {m["puntaje"]:.3f} (valor final {m["valor_final"]:,.2f}, '
                      f'peor caída {m["peor_caida"]:.1%}). Frontera: {", ".join(mem["frontera"])}.')
    else:
        lineas.append('Mejor: ninguna' + (' (criterio sin una sola mejor: ver la frontera: ' + ', '.join(mem['frontera']) + ')'
                                           if mem['frontera'] else '') + '.')
    if mem['quemadas']:
        lineas.append(f'Quemadas: {", ".join(mem["quemadas"])}.')
    lineas.append(f'{"hipótesis":<10}{"paso":<11}{"puntaje":>9}{"valor final":>13}{"peor caída":>12}  qué cambió')
    for h, e in sorted(_en_juego(mem).items()):
        m = (e['corrida'] or {}).get('metricas')
        cifras = f'{m["puntaje"]:>9.3f}{m["valor_final"]:>13,.2f}{m["peor_caida"]:>11.1%}' if m else f'{"-":>9}{"-":>13}{"-":>12}'
        lineas.append(f'{h:<10}{e["paso"]:<11}{cifras}  {e["cambio"]}')
    fuera = {h: e for h, e in sorted(_vigentes(mem).items()) if e.get('descartada')}
    if fuera:
        lineas.append('Fuera de las 8 mejores (su corrida se borró; su idea y sus números siguen aquí, no se repite lo ya probado):')
        for h, e in fuera.items():
            m = e['corrida']['metricas']
            lineas.append(f'{h:<10}{"puesto " + str(e["descartada"]["puesto"]):<11}{m["puntaje"]:>9.3f}{m["valor_final"]:>13,.2f}'
                          f'{m["peor_caida"]:>11.1%}  {e["cambio"]}')
    lineas += _cortadas_por_tiempo(mem)
    retiradas = {h: e['retirada'] for h, e in sorted(mem['hipotesis'].items()) if e.get('retirada')}
    falsas = {h: r for h, r in retiradas.items() if not r.get('repetida_de')}
    if falsas:
        lineas.append('Retiradas (supuesto falso: no son concluyentes y no cuentan; no se parte de ellas):')
        lineas += [f'  {h}: {r["razon"]}' for h, r in falsas.items()]
    if len(falsas) < len(retiradas):
        lineas.append('Repetidas (quedaron en el mismo punto que otra, que es la que cuenta; lo que enseñan sigue valiendo): '
                      + ', '.join(f'{h} (de {r["repetida_de"]})' for h, r in retiradas.items() if r.get('repetida_de')) + '.')
    heredan = sobre_retirada(mem)
    mejor = mem['mejor']['hipotesis'] if mem['mejor'] else None
    if mejor in heredan:
        lineas.append(f'Reformular: la mejor ({mejor}) se formuló sobre {heredan[mejor]}, que está retirada. No se la sigue '
                      f'ajustando: la siguiente se formula desde las vigentes, mirando todo su mapa.')
    otras = sorted(h for h in heredan if h != mejor)
    if otras:
        lineas.append(f'Formuladas sobre una retirada, a reformular: {", ".join(f"{h} (sobre {heredan[h]})" for h in otras)}.')
    if mem['errores']:
        lineas.append(f'Errores técnicos: {len(mem["errores"])} (el último: {mem["errores"][-1]["hipotesis"]}, '
                      f'{mem["errores"][-1]["tipo"]}).')
    lineas.append('Lecciones:')
    lineas += [f'  {x["id"]} ({x["origen"]}): {x["texto"]}' for x in mem['lecciones'] if not x.get('retirada')]
    lineas += [f'Aviso: {a}' for a in r.avisos]
    lineas.append(f'Sigue: {r.siguiente} {r.hipotesis}' + (f' (último paso confirmado: {r.ultimo_confirmado})'
                                                          if r.ultimo_confirmado else ''))
    return '\n'.join(lineas)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Memoria del loop de un activo: historial, mejor, lecciones y qué sigue.')
    ap.add_argument('--activo', default='BTCUSD')
    ap.add_argument('--destino', type=Path, default=gc.CARPETA_X5_V5)
    ap.add_argument('--hipotesis', type=Path, default=gc.CARPETA_X5_V5_HIPOTESIS, help='carpeta de los archivos de hipótesis')
    sub = ap.add_subparsers(dest='orden')
    sub.add_parser('estado', help='deja la memoria al día con el disco y muestra qué sigue (por defecto)')
    an = sub.add_parser('analizar', help='anota el análisis de una hipótesis corrida y cierra su iteración')
    an.add_argument('id')
    an.add_argument('--que-paso', required=True)
    an.add_argument('--aprendizaje', required=True)
    an.add_argument('--sigue')
    le = sub.add_parser('leccion', help='agrega una lección')
    le.add_argument('texto')
    le.add_argument('--origen', required=True)
    rc = sub.add_parser('recalcular', help='vuelve a decidir la mejor sobre lo guardado, sin repetir corridas')
    rc.add_argument('--criterio', type=int)
    rt = sub.add_parser('retirar', help='saca una hipótesis mal formulada del mapa (la carpeta queda en disco)')
    rt.add_argument('id')
    rt.add_argument('--razon', required=True, help='el supuesto falso, con las palabras de quien la retira')
    rt.add_argument('--lecciones', nargs='*', default=[], help='lecciones que nacieron de ella y no se deducen del origen')
    rp = sub.add_parser('reponer', help='deshace un retiro')
    rp.add_argument('id')
    rr = sub.add_parser('repetidas', help='retira las hipótesis repetidas: entre parecidas queda la de mejor puntaje, entre idénticas la de ID más reciente')
    rr.add_argument('--simular', action='store_true', help='solo lista lo que retiraría, sin tocar nada')
    ds = sub.add_parser('descartar', help='borra la corrida de las que quedan fuera de las 8 mejores (queda su .py y su línea aquí)')
    ds.add_argument('--simular', action='store_true', help='solo lista lo que sacaría, sin tocar nada')
    a = ap.parse_args(argv)

    try:
        if a.orden == 'analizar':
            reanudar(a.activo, a.destino, a.hipotesis)
            registrar_analisis(a.activo, a.id, a.que_paso, a.aprendizaje, a.sigue, a.destino)
        elif a.orden == 'leccion':
            print(agregar_leccion(a.activo, a.texto, a.origen, a.destino))
            return 0
        elif a.orden == 'retirar':
            reanudar(a.activo, a.destino, a.hipotesis)
            r = retirar(a.activo, a.id, a.razon, tuple(a.lecciones), a.destino)
            print(f'{a.id} retirada. Mejor ahora: {r["mejor"]}' + (' (la retirada era la mejor)' if r['era_la_mejor'] else '') + '.')
            if r['lecciones']:
                print(f'Lecciones marcadas: {", ".join(r["lecciones"])}.')
            if r['revisar']:
                print(f'Lecciones que la nombran junto a otra hipótesis, sin tocar: {", ".join(r["revisar"])}. Si también '
                      f'nacieron de ella: reponer y retirar de nuevo con --lecciones {" ".join(r["revisar"])}.')
        elif a.orden == 'reponer':
            reanudar(a.activo, a.destino, a.hipotesis)
            print(f'{a.id} repuesta. Mejor ahora: {reponer(a.activo, a.id, a.destino)}')
        elif a.orden == 'descartar':
            if not a.simular:
                reanudar(a.activo, a.destino, a.hipotesis)
            m = abrir(a.activo, a.destino)
            peso = lambda h: sum(f.stat().st_size for f in (Path(a.destino) / a.activo / h).rglob('*') if f.is_file())   # noqa: E731
            fuera = descartar_fuera_de_las_8(a.activo, a.destino, simular=a.simular)
            mib = sum(peso(h) for h in fuera) / 2 ** 20 if a.simular else None
            print(f'{a.activo}: {len(fuera)} ' + ('saldrían de las 8 mejores (simulación, no se borró nada' + f', {mib:,.1f} MiB)'
                                                  if a.simular else 'descartadas (carpeta borrada)') + f' de {len(_en_juego(m))} en juego.')
            for h, puesto in sorted(fuera.items()):
                x = m['hipotesis'][h]['corrida']['metricas']
                print(f'  {h}: puesto {puesto}, puntaje {x["puntaje"]:.3f}, valor final {x["valor_final"]:,.2f}, peor caída {x["peor_caida"]:.1%}')
            if a.simular:
                return 0
        elif a.orden == 'repetidas':
            if not a.simular:
                reanudar(a.activo, a.destino, a.hipotesis)
            m = abrir(a.activo, a.destino)
            sobras = carpetas_de_repetidas(m, a.activo, a.destino)   # antes de aplicar: después ya no están
            grupos = retirar_repetidas(a.activo, a.destino, simular=a.simular)
            print(f'{a.activo}: {len(grupos)} repetidas ' + ('(simulación, no se retiró nada)' if a.simular else 'retiradas')
                  + f' de {len(_en_juego(m))} vigentes. Entre parecidas queda la de mejor puntaje; entre idénticas, la de ID más reciente.')
            for h, q in grupos.items():
                print(f'  {h} -> {q}: {_razon_repetida(m, h, q)}')
            if sobras:
                print(f'  Carpetas de repetidas ya retiradas que siguen en disco: {", ".join(sobras)}'
                      + (' (se borrarían).' if a.simular else ' (borradas).'))
            if a.simular:
                return 0
        elif a.orden == 'recalcular':
            reanudar(a.activo, a.destino, a.hipotesis)
            print(f'Mejor: {recalcular(a.activo, a.criterio, a.destino)}')
        r = reanudar(a.activo, a.destino, a.hipotesis)
        print(texto_estado(abrir(a.activo, a.destino), r))
    except (MemoriaCorrupta, IteracionAbierta, SinCorrida, ValueError) as e:
        print(f'Error: {e}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
