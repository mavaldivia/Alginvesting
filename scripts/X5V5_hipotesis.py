"""
X5V5_hipotesis.py

Formato de una hipótesis de X5 v5 (`[X5V5-B1]`), su revisor y su sello.

Una hipótesis es un archivo `X5/v5/hipotesis/{ACTIVO}/H000.py` con dos cosas:

  - `HIPOTESIS`: lo que se declara antes de correr (un diccionario con solo literales).
  - `politica(estado) -> Ajuste | None`: la política que corre el motor (`X5V5_motor.Politica`). `N`, `A`, `factor_B`,
    `PERDIDA_MAX`, `D` y `Δ` son funciones del tiempo y del estado; una constante es el caso más simple.

    HIPOTESIS = {
        'id': 'H001',                      # igual al nombre del archivo
        'activo': 'BTCUSD',                # igual a la carpeta
        'compara_con': 'H000',             # contra cuál se compara; None solo en H000 (la referencia)
        'cambio': 'Δ de 7 días en vez de 24 horas; lo demás igual a H000.',
        'mecanismo': 'Regenerar menos seguido deja más OE esperando y se reemplazan menos veces.',
        'comprobacion': 'Menos actualizaciones con cambio y menos compras repetidas, sin peor caída.',
        'nivel_riesgo': 10,                # entero de 0 a 100; de él sale `MAX_OA` (`cupo_oa`). Se parte del de la ficha y se puede cambiar
        'reglas': {
            'n':           {'regla': 'Siempre 180', 'inicial': 180, 'rango': (180, 180)},
            'a':           {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
            'factor_b':    {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
            'perdida_max': {'regla': 'Siempre 250 USD', 'inicial': 250.0, 'rango': (250.0, 250.0)},
            'delta_h':     {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
            'd':           {'regla': 'Grilla equidistante entre el mínimo y el máximo vistos', 'azar': False,
                            'semilla': None},     # con `azar` True: 'semilla': 100, 'semillas': 20 (combinaciones x semillas, hasta 5.000)
        },
    }

`rango` es lo que la hipótesis promete no salir de ahí (en `n`, la cantidad de niveles que entrega); con una constante
es (x, x). `inicial` es el valor con que parte la cuenta.

Variantes (`[X5V5-B5]`): cada decisión puede traer `opciones` (una lista; `inicial` es una de ellas y todas caen dentro del
`rango`), y `d` una lista de nombres de distribución. Se corre cada combinación entre decisiones, hasta 5.000 corridas, y la
hipótesis queda con la de mayor puntaje (criterio v3, `X5V5_metricas`). Con niveles al azar (`d.azar`) la hipótesis elige cuántas semillas corre cada
combinación (`d.semillas`; `d.semilla` es la primera, las otras son la siguiente, la siguiente...) y su puntaje sale del
promedio de sus semillas menos el descuento por dispersión entre ellas; sin azar corre una sola vez. Elegir es repartir entre profundidad (pocas combinaciones, muchas semillas: cuánto
pesa la suerte) y amplitud (muchas combinaciones, pocas semillas: cuántas ideas distintas). El tope es combinaciones por
semillas <= 5.000 corridas; no es una meta, una hipótesis que valida algo rápido corre pocas. Con más de una corrida la política recibe también la combinación:
`politica(e, p)`, con `p.n`, `p.a`, `p.factor_b`, `p.perdida_max`, `p.delta_h`, `p.d` y `p.semilla`. Con una sola
corrida puede seguir siendo `politica(e)`, como H000. El revisor (`revisar`) rechaza una hipótesis a la que le falta
algo, que trae una clave que no existe, cuyos rangos bajan de un piso de validez del activo o cuyo texto está vacío.
`vigilar` envuelve la política y corta la corrida si en algún momento devuelve algo fuera de su rango.

No hay máximos (2026-12-22, Mauricio): lo que fija el activo son pisos de validez, no topes de búsqueda. Si la mejor de un
parámetro cae justo en el borde de lo probado, la siguiente hipótesis lo desafía y busca un borde nuevo, y la que decide qué es
mejor es el criterio (`X5V5_metricas`, tres componentes: valor final, peor caída y error estándar entre semillas). Los pisos:
`N` desde 2 (una grilla necesita dos puntas), `A` desde `a_minimo` de la ficha (hasta dónde se le cree al motor; ver
`[X5V5-F6]`) y nunca bajo 0,5 USD (con menos MT5 se satura de solicitudes), `PERDIDA_MAX` mayor que cero (1 USD, para que no sea cero) y `Δ` desde una hora, la
resolución del motor. Hay un solo tope, `factor_B`: entre 0,01 y 1 (Mauricio, 2026-12-24, `[X5V5-F14]`), porque es una
proporción de `A` (`B = factor_B · A`) y con `B` mayor que `A` el primer stop queda bajo el precio de compra. El `nivel_riesgo` es un entero de 0 a 100 que la hipótesis elige; el de la ficha es solo el punto de
partida. Los rangos de la ficha (`rangos`) y los de `X5_sampleo_config` quedan como dónde mirar primero.

Sello: `sellar` anota la huella del archivo en `sellos.json` de la carpeta del activo antes de la primera corrida. Desde
ahí, si el archivo cambia, el revisor lo avisa; una idea nueva va en otra hipótesis. La huella es del contenido (con
fin de línea normalizado) y se calcula sobre los mismos bytes que se ejecutan.

Uso:
    python scripts/X5V5_hipotesis.py revisar BTCUSD H000
    python scripts/X5V5_hipotesis.py sellar BTCUSD H000
"""

import argparse
import copy
import hashlib
import inspect
import itertools
import json
import math
import os
import re
import sys
import types
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import NamedTuple

import numpy as np

import config as gc
import X5V5_activos as activos
import X5V5_niveles as niv
from X5V5_motor import DELTA_MINIMO_H, Politica

CLAVES = ('id', 'activo', 'compara_con', 'cambio', 'mecanismo', 'comprobacion', 'nivel_riesgo', 'reglas')
NUMERICAS = ('n', 'a', 'factor_b', 'perdida_max', 'delta_h')
CLAVES_NUMERICA = ('regla', 'inicial', 'rango')
CLAVES_D = ('regla', 'azar', 'semilla')
DECISIONES = NUMERICAS + ('d',)
ID = re.compile(r'^H(\d{3})$')
MIN_TEXTO = 10    # caracteres: deja fuera un texto vacío o un "ok"
MAX_CORRIDAS = 5000       # tope de corridas en total (combinaciones por semillas); no es una meta: cada hipótesis elige cuántas
# `[X5V5-R4]` (Mauricio, 2026-12-24): una hipótesis nueva corre al menos 2.000 backtestings (40 % del tope; partió en 500, `[X5V5-R8]`), en amplitud (más
# combinaciones entre las opciones) o en profundidad (más semillas con niveles al azar), y su tanda no pasa de 2 horas. Con
# `X5V5_activos.seg_backtesting` se ve cuántos caben en el activo: si 2.000 no caben, el mínimo baja a los que caben.
MIN_CORRIDAS = 2000
HORAS_MAX = 2.0
PROCESOS = 8              # con los que se midió `seg_backtesting` (los núcleos de este Mac)
EXIGIR_RANGO_CORRIDAS = True   # las pruebas lo apagan: sus hipótesis son de pocas corridas
# Toda hipótesis nueva explica en `d.reparto` cómo reparte los niveles; el panel lo muestra en la ficha. Las selladas antes
# no lo traen (su texto está en `{activo}/repartos.json`). Las pruebas lo apagan.
EXIGIR_REPARTO = True
MIN_REPARTO = 200


class HipotesisInvalida(ValueError):
    def __init__(self, problemas: list):
        self.problemas = problemas
        super().__init__('; '.join(problemas))


class FueraDeLimites(ValueError):
    """La política devolvió algo fuera del rango que la hipótesis declaró."""


PISO_N = 2             # una grilla de niveles necesita al menos las dos puntas
TOPE_N = gc.LIMITE_OE_ACTIVO   # niveles por activo (Mauricio, 2026-12-24: "máximo máximo N = 250"): la cantidad de OE no pasa de aquí
PISO_A = 0.5           # USD: con menos, MT5 se satura de solicitudes (Mauricio, 2026-12-22); rige aunque `a_minimo` de la ficha sea menor
PISO_FACTOR_B = 0.01   # solo para que no sea cero
TOPE_FACTOR_B = 1.0    # proporción de `A`: con más de 1, `B` > `A` y el primer stop queda bajo el precio de compra (Mauricio, 2026-12-24)
PISO_PERDIDA_MAX = 1.0  # USD por lote mínimo; solo para que no sea cero
NIVEL_RIESGO_RANGO = (0, 100)   # el de `config.py`


@dataclass(frozen=True)
class Limites:
    """Pisos de validez del activo (mínimo, `inf`): no hay máximos, salvo `factor_b`, que va entre 0,01 y 1, y `n`, que va de 2
    a 250. `nivel_riesgo` es el de la ficha, el punto de partida."""
    n: tuple
    a: tuple
    factor_b: tuple
    perdida_max: tuple
    delta_h: tuple
    nivel_riesgo: int


@dataclass(frozen=True)
class Cargada:
    activo: str
    id: str
    declaracion: dict
    politica: Politica
    huella: str
    ruta: Path
    recibe_combinacion: bool = False   # la política es `politica(e, p)` y no `politica(e)`


@dataclass(frozen=True)
class Combinacion:
    """Una elección de opciones, una por decisión, más la semilla de esa corrida (None sin azar). `d` es el nombre de
    la distribución (None si la hipótesis no declara opciones de `d`)."""
    n: float
    a: float
    factor_b: float
    perdida_max: float
    delta_h: float
    d: str | None
    semilla: int | None


class Corrida(NamedTuple):
    indice: int          # posición en el plan (combinación por semilla)
    combinacion: int     # posición de su combinación entre las del plan
    j: int               # número de semilla dentro de la combinación (0 sin azar)
    valores: Combinacion


def limites_de(activo: str) -> Limites:
    ficha = activos.ficha_de(activo)
    return Limites(n=(PISO_N, TOPE_N), a=(max(ficha.a_minimo, PISO_A), math.inf), factor_b=(PISO_FACTOR_B, TOPE_FACTOR_B),
                   perdida_max=(PISO_PERDIDA_MAX, math.inf), delta_h=(DELTA_MINIMO_H, math.inf),
                   nivel_riesgo=ficha.nivel_riesgo)


def ruta_de(activo: str, id_: str, carpeta: Path = gc.CARPETA_X5_V5_HIPOTESIS) -> Path:
    return carpeta / activo / f'{id_}.py'


# ─── Variantes: combinaciones, semillas y corridas ───────────────────────────

def opciones_de(declaracion: dict) -> dict:
    """{decisión: lista de opciones}. Sin `opciones` la decisión tiene una sola: su valor inicial (en `d`, None)."""
    reglas = declaracion['reglas']
    opciones = {k: list(reglas[k].get('opciones', [reglas[k]['inicial']])) for k in NUMERICAS}
    opciones['d'] = list(reglas['d'].get('opciones', [None]))
    return opciones


def corridas_que_caben(activo: str) -> int:
    """Cuántos backtestings caben en `HORAS_MAX` horas con `PROCESOS` en paralelo. La corrida final, que se rehace sola
    para guardarla completa, cuenta como una ronda más. Solo rondas completas: una ronda a medias lanzaría sus corridas
    después del plazo de `segundos_para_lanzar` (con tiempos que no dividen las 2 horas en un número entero de rondas)."""
    rondas = int(HORAS_MAX * 3600 / activos.seg_backtesting(activo)) - 1
    return max(rondas * PROCESOS, 1)


def rango_corridas(activo: str) -> tuple:
    """(mínimo, máximo) de corridas de una hipótesis nueva del activo."""
    caben = corridas_que_caben(activo)
    return min(MIN_CORRIDAS, caben), min(MAX_CORRIDAS, caben)


def horas_estimadas(activo: str, corridas: int) -> float:
    return (math.ceil(corridas / PROCESOS) + 1) * activos.seg_backtesting(activo) / 3600


def segundos_para_lanzar(activo: str) -> float:
    """Hasta qué segundo de la tanda se puede lanzar un backtesting nuevo (`[X5V5-R5]`): `HORAS_MAX` menos dos rondas, una para
    que terminen los que ya van y otra para rehacer la corrida final. Es lo mismo que supone `corridas_que_caben`: una
    hipótesis que cabe en las 2 horas lanza todo antes de este plazo, y solo una más lenta de lo medido se corta."""
    return max(HORAS_MAX * 3600 - 2 * activos.seg_backtesting(activo), 0.0)


def n_combinaciones(declaracion: dict) -> int:
    return math.prod(len(o) for o in opciones_de(declaracion).values())


def semillas_por_combinacion(declaracion: dict) -> int:
    """Las que elige la hipótesis (`d.semillas`) con niveles al azar; 1 sin azar, porque ahí la semilla no cambia nada."""
    d = declaracion['reglas']['d']
    return d.get('semillas', 1) if d['azar'] else 1


def plan_de(declaracion: dict) -> list:
    """Todas las corridas de la hipótesis, combinación por combinación y, dentro de cada una, semilla por semilla
    (`d.semilla`, `d.semilla + 1`, ...). Es determinista: el mismo plan siempre en el mismo orden."""
    opciones = opciones_de(declaracion)
    d = declaracion['reglas']['d']
    k = semillas_por_combinacion(declaracion)
    plan = []
    for ic, valores in enumerate(itertools.product(*(opciones[x] for x in DECISIONES))):
        for j in range(k):
            semilla = d['semilla'] + j if d['azar'] else None
            plan.append(Corrida(len(plan), ic, j, Combinacion(*valores, semilla)))
    return plan


def fijar(declaracion: dict, valores: Combinacion) -> dict:
    """La declaración con el valor de esta corrida como `inicial` de cada decisión (el `rango` no cambia: una política
    puede mover una decisión dentro de él). Es la que se guarda como partida y la que vigila la corrida."""
    d = copy.deepcopy(declaracion)
    for k in NUMERICAS:
        d['reglas'][k].pop('opciones', None)
        d['reglas'][k]['inicial'] = getattr(valores, k)
    d['reglas']['d'].pop('opciones', None)
    return d


def politica_de(cargada: 'Cargada', valores: Combinacion) -> Politica:
    """La política de la hipótesis lista para el motor, que la llama solo con el estado."""
    if cargada.recibe_combinacion:
        return lambda e: cargada.politica(e, valores)
    return cargada.politica


# ─── Huella y sello ──────────────────────────────────────────────────────────

def _huella(fuente: bytes) -> str:
    return hashlib.sha256(fuente.replace(b'\r\n', b'\n')).hexdigest()[:16]


def _ruta_sellos(activo: str, carpeta: Path) -> Path:
    return carpeta / activo / 'sellos.json'


def leer_sellos(activo: str, carpeta: Path = gc.CARPETA_X5_V5_HIPOTESIS) -> dict:
    ruta = _ruta_sellos(activo, carpeta)
    return json.loads(ruta.read_text(encoding='utf-8')) if ruta.exists() else {}


def sellar(activo: str, id_: str, carpeta: Path = gc.CARPETA_X5_V5_HIPOTESIS) -> dict:
    """Anota la huella de la hipótesis antes de su primera corrida. Si ya estaba sellada con la misma huella no hace
    nada; si el archivo cambió desde el sello, o no pasa la revisión, falla con `HipotesisInvalida`."""
    cargada = cargar(activo, id_, carpeta)
    sellos = leer_sellos(activo, carpeta)
    if id_ in sellos:
        return sellos[id_]
    sellos[id_] = {'huella': cargada.huella, 'sellada': datetime.now(timezone.utc).isoformat(timespec='seconds')}
    ruta = _ruta_sellos(activo, carpeta)
    tmp = ruta.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(sellos, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    os.replace(tmp, ruta)
    return sellos[id_]


# ─── Revisor ─────────────────────────────────────────────────────────────────

def _es_numero(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _es_entero(x) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def _acepta(firma: inspect.Signature, n: int) -> bool:
    try:
        firma.bind(*[None] * n)
        return True
    except TypeError:
        return False


def _texto(valor, nombre: str, problemas: list):
    if not isinstance(valor, str) or len(valor.strip()) < MIN_TEXTO:
        problemas.append(f'{nombre}: texto de al menos {MIN_TEXTO} caracteres')


def _claves(d: dict, esperadas: tuple, nombre: str, problemas: list, opcionales: tuple = ()):
    for k in esperadas:
        if k not in d:
            problemas.append(f'{nombre}: falta `{k}`')
    for k in d:
        if k in esperadas or k in opcionales:
            continue
        if k == 'max_oa':
            problemas.append(f'{nombre}: `max_oa` no se elige, sale de `cupo_oa` con el `nivel_riesgo` de la hipótesis')
        else:
            problemas.append(f'{nombre}: clave desconocida `{k}`')


def _revisar_numerica(nombre: str, r, limite: tuple, problemas: list):
    donde = f'reglas.{nombre}'
    if not isinstance(r, dict):
        problemas.append(f'{donde}: debe ser un diccionario')
        return
    _claves(r, CLAVES_NUMERICA, donde, problemas, opcionales=('opciones',))
    if 'regla' in r:
        _texto(r['regla'], f'{donde}.regla', problemas)
    rango = r.get('rango')
    if 'rango' in r:
        if not (isinstance(rango, (tuple, list)) and len(rango) == 2 and all(_es_numero(x) for x in rango)):
            problemas.append(f'{donde}.rango: debe ser (mínimo, máximo) con números finitos')
            rango = None
        elif rango[0] > rango[1]:
            problemas.append(f'{donde}.rango: el mínimo {rango[0]} es mayor que el máximo {rango[1]}')
            rango = None
    inicial = r.get('inicial')
    if 'inicial' in r and not _es_numero(inicial):
        problemas.append(f'{donde}.inicial: debe ser un número finito')
        inicial = None
    if nombre == 'n':
        for etiqueta, x in (('inicial', inicial), ('rango', None if rango is None else rango[0]),
                            ('rango', None if rango is None else rango[1])):
            if x is not None and not _es_entero(x):
                problemas.append(f'{donde}.{etiqueta}: la cantidad de niveles es un entero ({x})')
    if rango is not None:
        if inicial is not None and not rango[0] <= inicial <= rango[1]:
            problemas.append(f'{donde}.inicial: {inicial} está fuera de su rango {tuple(rango)}')
        if rango[0] < limite[0]:
            problemas.append(f'{donde}.rango: {tuple(rango)} baja del piso de validez del activo ({limite[0]}); no hay máximos')
        if rango[1] > limite[1]:
            razon = (f'`factor_B` es una proporción de `A` y va entre {limite[0]} y {limite[1]}' if nombre == 'factor_b'
                     else f'N va de {limite[0]} a {limite[1]} niveles (la cantidad de OE no pasa de {limite[1]})')
            problemas.append(f'{donde}.rango: {tuple(rango)} pasa el tope de validez ({limite[1]}): {razon}')
    if 'opciones' in r:
        _revisar_opciones_numericas(nombre, r['opciones'], inicial, rango, problemas)


def _revisar_opciones_numericas(nombre: str, opciones, inicial, rango, problemas: list):
    donde = f'reglas.{nombre}.opciones'
    if not (isinstance(opciones, (list, tuple)) and len(opciones) > 0 and all(_es_numero(x) for x in opciones)):
        problemas.append(f'{donde}: debe ser una lista no vacía de números finitos')
        return
    if len(set(opciones)) != len(opciones):
        problemas.append(f'{donde}: hay opciones repetidas {list(opciones)}')
    if nombre == 'n' and not all(_es_entero(x) for x in opciones):
        problemas.append(f'{donde}: la cantidad de niveles es un entero ({list(opciones)})')
    if inicial is not None and inicial not in opciones:
        problemas.append(f'{donde}: `inicial` ({inicial}) debe ser una de las opciones {list(opciones)}')
    if rango is not None:
        for x in opciones:
            if not rango[0] <= x <= rango[1]:
                problemas.append(f'{donde}: la opción {x} está fuera de su rango {tuple(rango)}')


def _revisar_d(r, problemas: list):
    if not isinstance(r, dict):
        problemas.append('reglas.d: debe ser un diccionario')
        return
    _claves(r, CLAVES_D, 'reglas.d', problemas, opcionales=('opciones', 'semillas', 'reparto'))
    if 'regla' in r:
        _texto(r['regla'], 'reglas.d.regla', problemas)
    if 'opciones' in r:
        opciones = r['opciones']
        if not (isinstance(opciones, (list, tuple)) and len(opciones) > 0
                and all(isinstance(x, str) and x.strip() for x in opciones)):
            problemas.append('reglas.d.opciones: debe ser una lista no vacía de nombres (texto)')
        elif len(set(opciones)) != len(opciones):
            problemas.append(f'reglas.d.opciones: hay nombres repetidos {list(opciones)}')
    azar, semilla = r.get('azar'), r.get('semilla')
    if 'azar' in r and not isinstance(azar, bool):
        problemas.append('reglas.d.azar: debe ser True o False')
    if 'semilla' in r and semilla is not None and not _es_entero(semilla):
        problemas.append('reglas.d.semilla: debe ser un entero o None')
    if azar is True and not _es_entero(semilla):
        problemas.append("reglas.d.semilla: con `azar` True hace falta una semilla entera (la misma semilla, los mismos niveles)")
    semillas = r.get('semillas')
    if azar is True and 'semillas' not in r:
        problemas.append('reglas.d.semillas: con `azar` True hay que elegir cuántas semillas corre cada combinación '
                         f'(un entero desde 1; combinaciones por semillas, hasta {MAX_CORRIDAS})')
    elif 'semillas' in r and (not _es_entero(semillas) or semillas < 1):
        problemas.append('reglas.d.semillas: debe ser un entero desde 1')
    elif 'semillas' in r and azar is not True and semillas != 1:
        problemas.append('reglas.d.semillas: sin `azar` la semilla no cambia nada y la corrida es una sola; quita `semillas`')


def _revisar_reparto(texto, problemas: list):
    if not isinstance(texto, str) or len(texto.strip()) < MIN_REPARTO:
        problemas.append(f'reglas.d.reparto: explica en al menos {MIN_REPARTO} caracteres cómo se reparten los niveles: '
                         'cuántos, modo (regular, al azar o grilla con desorden), qué parte va en cada tramo y entre qué '
                         'precios, cuándo se rehace y un ejemplo con precio 100')


def _revisar_corridas(d: dict, activo: str, nueva: bool, problemas: list):
    corridas = n_combinaciones(d) * semillas_por_combinacion(d)
    if corridas > MAX_CORRIDAS:
        problemas.append(f'reglas: {n_combinaciones(d)} combinaciones x {semillas_por_combinacion(d)} semillas = '
                         f'{corridas} corridas; el máximo es {MAX_CORRIDAS}')
    if not (nueva and EXIGIR_RANGO_CORRIDAS):
        return
    minimo, maximo = rango_corridas(activo)
    seg = activos.seg_backtesting(activo)
    if corridas < minimo:
        bajado = (f' (bajado de {MIN_CORRIDAS}: en {activo} cada una toma unos {seg:.0f} s y {MIN_CORRIDAS} pasarían de '
                  f'{HORAS_MAX:g} horas)' if minimo < MIN_CORRIDAS else '')
        problemas.append(f'reglas: {corridas} corridas; el mínimo es {minimo}{bajado}. Más combinaciones entre las opciones '
                         '(amplitud) o más semillas con niveles al azar (profundidad)')
    elif corridas > maximo and corridas <= MAX_CORRIDAS:
        problemas.append(f'reglas: {corridas} corridas tardarían unas {horas_estimadas(activo, corridas):.1f} horas en {activo} '
                         f'(unos {seg:.0f} s cada una con {PROCESOS} procesos); el máximo es {maximo} ({HORAS_MAX:g} horas)')


def _revisar_declaracion(d, activo: str, id_: str, carpeta: Path, nueva: bool = False) -> list:
    if not isinstance(d, dict):
        return ['HIPOTESIS: debe ser un diccionario']
    problemas = []
    _claves(d, CLAVES, 'HIPOTESIS', problemas)
    limites = limites_de(activo)

    if 'id' in d and d['id'] != id_:
        problemas.append(f'id: {d["id"]!r} no coincide con el nombre del archivo ({id_})')
    if 'activo' in d and d['activo'] != activo:
        problemas.append(f'activo: {d["activo"]!r} no coincide con la carpeta ({activo})')
    if 'compara_con' in d:
        _revisar_compara_con(d['compara_con'], activo, id_, carpeta, problemas)
    for k in ('cambio', 'mecanismo', 'comprobacion'):
        if k in d:
            _texto(d[k], k, problemas)
    if 'nivel_riesgo' in d and (not _es_entero(d['nivel_riesgo']) or not NIVEL_RIESGO_RANGO[0] <= d['nivel_riesgo'] <= NIVEL_RIESGO_RANGO[1]):
        problemas.append(f'nivel_riesgo: {d["nivel_riesgo"]!r}; debe ser un entero de {NIVEL_RIESGO_RANGO[0]} a {NIVEL_RIESGO_RANGO[1]} '
                         f'(el de la ficha de {activo} es {limites.nivel_riesgo}, el punto de partida)')

    reglas = d.get('reglas')
    if 'reglas' in d:
        if not isinstance(reglas, dict):
            problemas.append('reglas: debe ser un diccionario')
        else:
            _claves(reglas, NUMERICAS + ('d',), 'reglas', problemas)
            for k in NUMERICAS:
                if k in reglas:
                    _revisar_numerica(k, reglas[k], getattr(limites, k), problemas)
            if 'd' in reglas:
                _revisar_d(reglas['d'], problemas)
                if nueva and EXIGIR_REPARTO and isinstance(reglas['d'], dict):
                    _revisar_reparto(reglas['d'].get('reparto'), problemas)
            if not problemas:
                _revisar_corridas(d, activo, nueva, problemas)
    return problemas


def _revisar_compara_con(valor, activo: str, id_: str, carpeta: Path, problemas: list):
    if id_ == 'H000':
        if valor is not None:
            problemas.append('compara_con: H000 es la referencia y no se compara con nada (None)')
        return
    m = ID.match(valor) if isinstance(valor, str) else None
    if not m:
        problemas.append('compara_con: debe ser el id de otra hipótesis del activo (por ejemplo H000)')
    elif int(m.group(1)) >= int(ID.match(id_).group(1)):
        problemas.append(f'compara_con: {valor} no es anterior a {id_}')
    elif not ruta_de(activo, valor, carpeta).exists():
        problemas.append(f'compara_con: no existe {valor} en la carpeta de {activo}')


def _examinar(activo: str, id_: str, carpeta: Path):
    """(problemas, Cargada | None). Se ejecuta el archivo una sola vez, sobre los mismos bytes de los que sale la huella."""
    if not ID.match(id_):
        return [f'id {id_!r}: debe ser H más tres dígitos (H000)'], None
    ruta = ruta_de(activo, id_, carpeta)
    if not ruta.exists():
        return [f'no existe {ruta}'], None
    fuente = ruta.read_bytes()
    huella = _huella(fuente)
    modulo = types.ModuleType(f'hipotesis_{activo}_{id_}')
    modulo.__file__ = str(ruta)
    try:
        exec(compile(fuente, str(ruta), 'exec'), modulo.__dict__)
    except Exception as e:
        return [f'no se pudo ejecutar el archivo: {type(e).__name__}: {e}'], None

    sello = leer_sellos(activo, carpeta).get(id_)
    problemas = []
    if not hasattr(modulo, 'HIPOTESIS'):
        problemas.append('falta `HIPOTESIS`')
    else:   # el rango de corridas rige solo para las nuevas: las que ya corrieron siguen siendo válidas
        problemas += _revisar_declaracion(modulo.HIPOTESIS, activo, id_, carpeta, nueva=sello is None)
    politica = getattr(modulo, 'politica', None)
    recibe_combinacion = False
    if not callable(politica):
        problemas.append('falta la función `politica(estado)`')
    else:
        firma = inspect.signature(politica)
        acepta = [_acepta(firma, n) for n in (1, 2)]
        recibe_combinacion = acepta[1]
        if not any(acepta):
            problemas.append('`politica` debe recibir el estado (un argumento) o el estado y la combinación (dos)')
        elif not acepta[1] and not problemas:   # sin problemas hasta aquí, la declaración sirve para armar el plan
            corridas = len(plan_de(modulo.HIPOTESIS))
            if corridas > 1:
                problemas.append(f'la hipótesis tiene {corridas} corridas (variantes o azar): la política debe recibir '
                                 'también la combinación, `politica(e, p)`')

    if sello and sello['huella'] != huella:
        problemas.append(f'la hipótesis cambió después de sellarla (sellada {sello["sellada"]}, huella {sello["huella"]}, '
                         f'hoy {huella}); una idea nueva va en otra hipótesis')
    if problemas:
        return problemas, None
    return [], Cargada(activo, id_, modulo.HIPOTESIS, politica, huella, ruta, recibe_combinacion)


def revisar(activo: str, id_: str, carpeta: Path = gc.CARPETA_X5_V5_HIPOTESIS) -> list:
    """Lo que está mal en la hipótesis, una línea por problema. Lista vacía: lista para correr."""
    return _examinar(activo, id_, carpeta)[0]


def cargar(activo: str, id_: str, carpeta: Path = gc.CARPETA_X5_V5_HIPOTESIS) -> Cargada:
    problemas, cargada = _examinar(activo, id_, carpeta)
    if problemas:
        raise HipotesisInvalida(problemas)
    return cargada


# ─── Guardia en la corrida ───────────────────────────────────────────────────

def _en_rango(v: float, rango: tuple) -> bool:
    return rango[0] <= v <= rango[1] or math.isclose(v, rango[0], rel_tol=1e-9) or math.isclose(v, rango[1], rel_tol=1e-9)


def vigilar(politica: Politica, declaracion: dict) -> Politica:
    """La misma política, pero corta con `FueraDeLimites` si devuelve algo fuera de lo que declaró: `a`, `factor_b`,
    `perdida_max` y `delta_h` dentro de su rango, y niveles en cantidad `n` y entre el mínimo y el máximo vistos."""
    reglas = declaracion['reglas']

    def vigilada(e):
        ajuste = politica(e)
        if ajuste is None:
            return None
        for nombre in ('a', 'factor_b', 'perdida_max', 'delta_h'):
            v = getattr(ajuste, nombre)
            if v is not None and not (_es_numero(v) and _en_rango(v, reglas[nombre]['rango'])):
                raise FueraDeLimites(f'{e.ts}: {nombre} = {v!r} fuera de su rango declarado {tuple(reglas[nombre]["rango"])}')
        if ajuste.niveles is not None:
            _vigilar_niveles(e, np.asarray(ajuste.niveles, dtype=float), reglas['n']['rango'])
        return ajuste

    return vigilada


def _faltan_por_tick(e, cantidad: int, rango_n: tuple) -> bool:
    """Menos niveles que el mínimo de `n` porque el rango visto no tiene más precios distintos (una acción en su primera
    hora de historia, con solo pre-market, abarca decenas de ticks de 0,01): se usaron todos los que hay."""
    if e.minimo is None or e.maximo is None or cantidad >= rango_n[0]:
        return False
    capacidad = math.floor(e.maximo / niv.TICK + 1e-9) - math.ceil(e.minimo / niv.TICK - 1e-9) + 1
    return cantidad >= capacidad


def _vigilar_niveles(e, niveles: np.ndarray, rango_n: tuple):
    if not np.all(np.isfinite(niveles)):
        raise FueraDeLimites(f'{e.ts}: niveles con valores no finitos')
    if not rango_n[0] <= len(niveles) <= rango_n[1] and not _faltan_por_tick(e, len(niveles), rango_n):
        raise FueraDeLimites(f'{e.ts}: {len(niveles)} niveles fuera de su rango declarado {tuple(rango_n)}')
    if e.minimo is None or e.maximo is None:
        raise FueraDeLimites(f'{e.ts}: niveles sin historia (no hay mínimo ni máximo vistos); la primera hora se deja en None')
    if niveles.min() < e.minimo - niv.TICK / 2 or niveles.max() > e.maximo + niv.TICK / 2:
        raise FueraDeLimites(f'{e.ts}: niveles entre {niveles.min():.2f} y {niveles.max():.2f}, fuera del mínimo y máximo '
                             f'vistos ({e.minimo:.2f} a {e.maximo:.2f})')


# ─── Línea de comandos ───────────────────────────────────────────────────────

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description='Hipótesis de X5 v5: revisión y sello')
    sub = parser.add_subparsers(dest='orden', required=True)
    for nombre, ayuda in (('revisar', 'qué le falta o le sobra a la hipótesis'),
                          ('sellar', 'anota su huella antes de la primera corrida')):
        s = sub.add_parser(nombre, help=ayuda)
        s.add_argument('activo')
        s.add_argument('hipotesis', help='por ejemplo H000')
    args = parser.parse_args(argv)
    try:
        if args.orden == 'revisar':
            problemas = revisar(args.activo, args.hipotesis)
            if problemas:
                print(f'{args.activo} {args.hipotesis}: {len(problemas)} problemas')
                for p in problemas:
                    print(f'  - {p}')
                return 1
            print(f'{args.activo} {args.hipotesis}: lista para correr')
            declaracion = cargar(args.activo, args.hipotesis).declaracion
            corridas, combinaciones = len(plan_de(declaracion)), n_combinaciones(declaracion)
            if corridas > 1:
                print(f'  {combinaciones} combinaciones x {semillas_por_combinacion(declaracion)} semillas = {corridas} corridas')
            minimo, maximo = rango_corridas(args.activo)
            print(f'  tomaría unas {horas_estimadas(args.activo, corridas):.1f} horas; una hipótesis nueva de {args.activo} '
                  f'lleva entre {minimo} y {maximo} corridas')
        else:
            sello = sellar(args.activo, args.hipotesis)
            print(f'{args.activo} {args.hipotesis}: sellada {sello["sellada"]} (huella {sello["huella"]})')
    except KeyError as e:
        print(f'Error: {e.args[0]}', file=sys.stderr)
        return 1
    except HipotesisInvalida as e:
        print(f'{args.activo} {args.hipotesis}: {len(e.problemas)} problemas', file=sys.stderr)
        for p in e.problemas:
            print(f'  - {p}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
