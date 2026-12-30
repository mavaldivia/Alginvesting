"""
X5V5_niveles.py

Generador de niveles de X5 v5 (`[X5V5-A5]`): la regla `D` de una hipótesis, que reparte N niveles entre el mínimo y el
máximo que se conocen hasta ese momento.

La hipótesis decide cómo se reparten. Lo hace con una `forma`: una función del precio (arreglo de precios -> pesos
mayores o iguales a 0) que dice dónde conviene tener más niveles. Con ella y el `modo` se obtiene cualquier reparto:
  - `uniforme` + modo 'regular' es la grilla equidistante; `uniforme` + 'azar' son N precios uniformes al azar.
  - `tramo`, `normal` y `mezcla` (o cualquier función propia, por ejemplo `lambda p: 1 / p` para repartir parejo en
    porcentaje) concentran los niveles donde la hipótesis diga, también según el mercado o la cuenta (el centro de
    `normal` puede ser el precio de hoy).
  - 'regular' pone los N niveles en cuantiles parejos de la forma (con `uniforme` sale la grilla), incluidos los dos
    extremos del reparto; 'azar' sortea los N cuantiles con la semilla.

Reglas fijas, sea cual sea la forma:
  - Todos los niveles quedan entre `minimo` y `maximo` (los vistos hasta la decisión, que pasa la política) y en un
    múltiplo del tick. El ajuste al tick nunca saca un nivel del rango.
  - Las OA cuentan dentro de los N, como en X0: cada OA ocupa el lugar del nivel que le queda más cerca y ese nivel no
    se genera. Sin esto, cada regeneración volvería a poner un nivel casi igual al de una OA y se compraría de nuevo.
  - `azar` exige semilla: la misma semilla da los mismos niveles.
  - Si dos niveles caen en el mismo tick se guarda uno y se informa en `repetidos` (solo pasa si N se acerca a la
    cantidad de ticks del rango).

`contar` dice cuántos niveles quedaron en O0, OE y OA y por qué cada O0 no pasó a OE, con las mismas reglas de X1
(`reglas_ordenes`). El motor la llama cada vez que cambian los niveles.
"""

import math
from bisect import bisect_left
from collections import Counter
from functools import lru_cache
from typing import Callable, NamedTuple, Sequence

import numpy as np

import reglas_ordenes as reglas

TICK = 0.01        # el motor y X1 redondean los soportes a 2 decimales (`reglas.normalizar_soportes`)
PUNTOS = 20_001    # resolución con la que se integra la forma; una forma pareja no depende de ella

Forma = Callable[[np.ndarray], np.ndarray]
MODOS = ('regular', 'azar')


# ─── Formas ──────────────────────────────────────────────────────────────────────────────────────

def uniforme(p: np.ndarray) -> np.ndarray:
    return np.ones_like(p, dtype=float)


def tramo(desde: float, hasta: float) -> Forma:
    """Solo hay niveles entre `desde` y `hasta` (ambos incluidos), parejos."""
    return lambda p: ((p >= desde) & (p <= hasta)).astype(float)


def normal(centro: float, ancho: float) -> Forma:
    """Más niveles cerca de `centro`; `ancho` es la desviación estándar en precio."""
    return lambda p: np.exp(-0.5 * ((p - centro) / ancho) ** 2)


def mezcla(*partes: tuple) -> Forma:
    """`(peso, forma)`: cada forma se normaliza sobre el rango y se suman con su peso, así `peso` es la parte de los
    niveles que cae en esa forma."""
    def forma(p: np.ndarray) -> np.ndarray:
        total = np.zeros_like(p, dtype=float)
        for peso, f in partes:
            w = np.asarray(f(p), dtype=float)
            area = _area(w, p)
            if area > 0:
                total += peso * w / area
        return total
    return forma


def _area(w: np.ndarray, p: np.ndarray) -> float:
    return float(((w[1:] + w[:-1]) / 2 * np.diff(p)).sum())


# ─── Generador ───────────────────────────────────────────────────────────────────────────────────

class Niveles(NamedTuple):
    niveles: tuple      # lo que se le da al motor: los generados más las OA, de menor a mayor
    n: int              # N pedido
    modo: str
    semilla: object
    desde: float        # rango usado, ya ajustado al tick
    hasta: float
    n_oa: int           # OA que ocuparon un lugar dentro de N
    repetidos: int      # niveles que cayeron en un tick ya usado (no se guardan dos veces)


@lru_cache(maxsize=8)
def _rejilla(desde: float, hasta: float) -> tuple:
    """(precios, pasos entre precios) de la integración. Solo cambian cuando cambia el rango visto, que es pocas veces, y no cada
    vez que se regenera (`[X5V5-R6]`). Son de solo lectura: se comparten entre llamadas."""
    p = np.linspace(desde, hasta, PUNTOS)
    dp = np.diff(p)
    p.flags.writeable = dp.flags.writeable = False
    return p, dp


def _cuantiles(u: np.ndarray, forma: Forma, desde: float, hasta: float) -> np.ndarray:
    p, dp = _rejilla(desde, hasta)
    w = np.asarray(forma(p), dtype=float)
    if w.shape != p.shape or not np.all(np.isfinite(w)) or np.any(w < 0):
        raise ValueError('la forma debe devolver un peso finito y no negativo por precio')
    cdf = np.concatenate(([0.0], np.cumsum((w[1:] + w[:-1]) / 2 * dp)))
    if not cdf[-1] > 0:
        raise ValueError('la forma no deja peso entre el mínimo y el máximo')
    cdf /= cdf[-1]
    # Solo los tramos donde el peso acumulado avanza: los extremos del reparto caen donde empieza y termina la forma
    # (no en el borde del rango), y un hueco entre dos tramos no recibe niveles.
    sube = np.flatnonzero(np.diff(cdf) > 0)
    usar = np.zeros(PUNTOS, dtype=bool)   # los índices de `sube` y los siguientes, sin repetir y en orden (lo que daba `np.unique`)
    usar[sube] = True
    usar[sube + 1] = True
    return np.interp(u, cdf[usar], p[usar])


def _quitar_por_oa(objetivo: list, oa: Sequence[float]) -> list:
    """Cada OA ocupa el lugar del nivel más cercano que quede (`objetivo` ordenado)."""
    for o in sorted(oa):
        if not objetivo:
            break
        i = bisect_left(objetivo, o)
        cerca = [j for j in (i - 1, i) if 0 <= j < len(objetivo)]
        objetivo.pop(min(cerca, key=lambda j: abs(objetivo[j] - o)))
    return objetivo


def _reparto(n: int, modo: str, semilla, forma: Forma, k_ini: int, k_fin: int, desde: float, hasta: float,
             tick: float) -> tuple:
    """(niveles ordenados sin contar las OA, cuántos cayeron en un tick ya usado)."""
    if modo == 'azar':
        u = np.sort(np.random.default_rng(semilla).uniform(0.0, 1.0, n))
    else:
        u = np.linspace(0.0, 1.0, n) if n > 1 else np.array([0.5])
    if k_ini == k_fin:
        q = np.full(n, desde)
    elif forma is uniforme:
        q = desde + u * (hasta - desde)   # mismo resultado que `_cuantiles`, sin integrar
    else:
        q = _cuantiles(u, forma, desde, hasta)

    k = np.clip(np.rint(q / tick), k_ini, k_fin)
    objetivo = sorted({round(x * tick, 10) for x in k.tolist()})
    return objetivo, n - len(objetivo)


@lru_cache(maxsize=64)
def _reparto_uniforme(n: int, modo: str, semilla, k_ini: int, k_fin: int, desde: float, hasta: float, tick: float) -> tuple:
    """`_reparto` con la forma uniforme, que no depende de nada más que de estos números: una grilla que se regenera con el mismo
    rango sale igual cada vez, y se calcula una sola (`[X5V5-R6]`). Devuelve una tupla: quien la use la copia."""
    objetivo, repetidos = _reparto(n, modo, semilla, uniforme, k_ini, k_fin, desde, hasta, tick)
    return tuple(objetivo), repetidos


def generar(n: int, minimo: float, maximo: float, *, forma: Forma = uniforme, modo: str = 'regular', semilla=None,
            oa: Sequence[float] = (), tick: float = TICK) -> Niveles:
    """`n` niveles entre `minimo` y `maximo` repartidos según `forma`; las `oa` cuentan dentro de `n`."""
    if modo not in MODOS:
        raise ValueError(f'modo {modo!r}: debe ser uno de {MODOS}')
    if n < 1:
        raise ValueError('n debe ser al menos 1')
    if modo == 'azar' and semilla is None:
        raise ValueError("el modo 'azar' exige semilla")
    k_ini = math.ceil(minimo / tick - 1e-9)
    k_fin = math.floor(maximo / tick + 1e-9)
    if k_ini > k_fin:
        raise ValueError(f'entre {minimo} y {maximo} no hay ningún múltiplo de {tick}')
    desde, hasta = round(k_ini * tick, 10), round(k_fin * tick, 10)

    if forma is uniforme and isinstance(semilla, (int, np.integer, type(None))):   # una semilla en lista no es hashable: sin caché
        objetivo, repetidos = _reparto_uniforme(n, modo, semilla, k_ini, k_fin, desde, hasta, tick)
        objetivo = list(objetivo)
    else:
        objetivo, repetidos = _reparto(n, modo, semilla, forma, k_ini, k_fin, desde, hasta, tick)
    oa = [round(float(o), 10) for o in oa]
    objetivo = _quitar_por_oa(objetivo, oa)
    niveles = tuple(sorted(set(objetivo) | set(oa)))
    return Niveles(niveles, n, modo, semilla, desde, hasta, len(oa), repetidos)


# ─── Qué pasó con cada nivel ─────────────────────────────────────────────────────────────────────

def contar(niveles: Sequence[float], oe, oa, precio: float, a: float, min_lotaje: float, units: float,
           cupo: int | None = None, pausa: bool = False) -> dict:
    """Cuántos niveles hay en O0, OE y OA, con el estado que dejó el motor, y por qué cada O0 no es OE:
    `tope_oa` (las OA, o las OA más las OE, llenan el cupo), `pausa_x1`, `sobre_el_precio` (el nivel no está bajo el precio),
    `distancia_menor_a_A` (bajo el precio pero a menos de A) u `otro` (no debería pasar)."""
    oe, oa = set(oe), set(oa)
    libres = [s for s in set(niveles) if s not in oe and s not in oa]
    motivos = Counter()
    for s in libres:
        if cupo is not None and len(oa) >= cupo:
            motivos['tope_oa'] += 1
        elif pausa:
            motivos['pausa_x1'] += 1
        elif s >= precio:
            motivos['sobre_el_precio'] += 1
        elif not reglas.distancia_ok(s, precio, a, min_lotaje, units):
            motivos['distancia_menor_a_A'] += 1
        elif cupo is not None and len(oa) + len(oe) >= cupo:
            motivos['tope_oa'] += 1   # no cabe: las OE llenan el cupo que dejan las OA (`[X5V5-W5]`)
        else:
            motivos['otro'] += 1
    return {'niveles': len(set(niveles)), 'oa': len(oa), 'oe': len(oe), 'o0': len(libres), 'motivos_o0': dict(motivos)}
