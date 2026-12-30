"""
reglas_ordenes.py

Receta única de órdenes: las decisiones de X1 como funciones sin conexión al bróker. X1 manda: si X1 cambia una regla,
se cambia aquí (tests/test_reglas_ordenes.py lo detecta). Reglas aprobadas: docs/plans/x5v4_reglas_ordenes.md.

Estados de un soporte: O0 (sin orden) → OE (orden en espera) → OA (orden abierta) → OC (orden cerrada). El soporte se
identifica por su precio redondeado a 2 decimales (`normalizar_soportes`).

Orden de un ciclo, por activo y con el mercado abierto: `decidir_ordenes`, `nuevo_stop` por cada OA y
`perdida_max_alcanzada` por cada OA. Si un stop cambia, la pausa queda activa para los activos que siguen en ese ciclo.
"""

import math
from bisect import bisect_left
from typing import NamedTuple


class Decision(NamedTuple):
    poner: tuple = ()     # soportes que pasan de O0 a OE, del más cercano al precio al más lejano
    cancelar: tuple = ()  # soportes cuya OE se cancela


def normalizar_soportes(soportes) -> list:
    return sorted({round(s, 2) for s in soportes})


def distancia_ok(soporte: float, precio: float, a: float, min_lotaje: float, units: float) -> bool:
    """A se mide a lotaje mínimo: la distancia en precio no cambia al subir el lote."""
    return (precio - soporte) * min_lotaje * units >= a


def decidir_ordenes(soportes, oe, oa, precio: float, a: float, min_lotaje: float, units: float, max_oe: int,
                    pausa: bool = False, bloqueados=(), cupo: int | None = None, lista: frozenset | None = None) -> Decision:
    """`_decidir` y, con tope, a lo más (cupo − OA) OE (`[X5V5-W5]`): así, aunque entren todas juntas, las OA no pasan el
    cupo. Sobran las más lejanas del precio, también en pausa. Las OA solo quedan sobre el cupo si el cupo baja."""
    d = _decidir(soportes, oe, oa, precio, a, min_lotaje, units, max_oe, pausa, bloqueados, cupo, lista)
    if cupo is None or len(oa) >= cupo:
        return d
    return limitar_oe(d, oe, cupo - len(oa))


def _decidir(soportes, oe, oa, precio, a, min_lotaje, units, max_oe, pausa, bloqueados, cupo, lista) -> Decision:
    """Qué OE poner y cancelar ahora.

    `soportes`: lista vigente ya normalizada. `oe`/`oa`: soportes que hoy son OE y OA. `max_oe`: N del activo.
    `pausa`: alguna OA cumple `pausa_por_stop`. `bloqueados`: soportes que no se pueden poner por ahora.
    `cupo`: tope de OA (`cupo_oa`); None = sin tope, como X1.
    `lista` (`[X5V5-R6]`, solo una ayuda de velocidad del simulador): `set(soportes)` ya armado. Quien la pasa garantiza que
    `soportes` viene ordenada de menor a mayor y sin repetidos, como la deja `normalizar_soportes`; con eso la decisión usa
    una búsqueda binaria en vez de revisar todos los niveles. El resultado es el mismo (`tests/test_reglas_ordenes.py`)."""
    if cupo is not None and len(oa) >= cupo:
        return Decision(cancelar=tuple(oe))

    if lista is not None and not (set(oe) - lista):
        # Sin salientes la decisión es: poner los niveles libres a distancia A (los que cumplen `distancia_ok` son un tramo
        # del principio de la lista, porque la condición solo se hace más difícil al subir el nivel) y cancelar el exceso.
        ocupados = set(oe) | set(oa)
        hasta = bisect_left(soportes, True, key=lambda s: not distancia_ok(s, precio, a, min_lotaje, units))
        poner = sorted(set(soportes[:hasta]) - ocupados - set(bloqueados), reverse=True)
        exceso = len(oe) - max_oe
        cancelar = sorted(oe)[:exceso] if exceso > 0 and not pausa else ()
        return Decision(tuple(poner), tuple(cancelar))

    lista = set(soportes)
    ocupados = set(oe) | set(oa)
    libres = [s for s in lista if s not in ocupados]
    salientes = sorted((s for s in oe if s not in lista), reverse=True)

    if salientes:
        # En pausa tampoco se pasa ningún O0 a OE: así lo hace el loop de X1.
        if pausa:
            return Decision()
        if not libres:
            return Decision(cancelar=tuple(salientes))
        # En el reemplazo no se exige la distancia A, solo quedar bajo el umbral.
        umbral = (precio + salientes[0]) / 2
        poner = sorted((s for s in libres if s < umbral and s not in bloqueados), reverse=True)
        if not poner:
            return Decision()
        return Decision(tuple(poner), tuple(salientes))

    poner = sorted((s for s in libres if s not in bloqueados and distancia_ok(s, precio, a, min_lotaje, units)),
                   reverse=True)
    exceso = len(oe) - max_oe
    cancelar = sorted(oe)[:exceso] if exceso > 0 and not pausa else ()
    return Decision(tuple(poner), tuple(cancelar))


def limitar_oe(d: Decision, oe, limite: int) -> Decision:
    """Límite de OE de un activo (el simulador de X5 v5, `[X5V5-F20]`, y el tope de OA, `[X5V5-W5]`): tras la decisión no quedan más de `limite` OE, y las
    que sobran son las más lejanas del precio (las de soporte más bajo). Una OE puesta que sobra se cancela; una que iba a
    ponerse no se pone y el soporte sigue en O0. Es la misma regla de X1 ante el límite de órdenes de la cuenta
    (`oe_a_liberar`: sale la más lejana y, si la nueva es la más lejana, la nueva se queda en O0), vista de una vez."""
    if len(oe) + len(d.poner) <= limite:   # `quedan` no puede ser mayor que esto: no hay exceso
        return d
    quedan = (set(oe) - set(d.cancelar)) | set(d.poner)
    exceso = len(quedan) - limite
    if exceso <= 0:
        return d
    sobran = set(sorted(quedan)[:exceso])
    return Decision(tuple(s for s in d.poner if s not in sobran), tuple(sorted(set(d.cancelar) | (sobran & set(oe)))))


def constantes_stop(volumen: float, a: float, b: float, min_lotaje: float, units: float) -> tuple:
    """Lo de `nuevo_stop` que no depende del precio ni de la OA (`[X5V5-R6]`): (k, L, a_m). El trailing deja el stop en
    `precio - k` y una OA sin stop lo abre cuando `(precio - precio_apertura) * L >= a_m`. El simulador lo calcula una vez por
    cada valor de `A` y `B`, y no una vez por OA y por vela."""
    m = volumen / min_lotaje
    L = volumen * units
    return b * m / L, L, a * m


def nuevo_stop(precio: float, precio_apertura: float, stop: float, volumen: float, a: float, b: float,
               min_lotaje: float, units: float) -> float | None:
    """Trailing stop de una OA (`stop` = 0 es sin stop). Retorna el stop a enviar, o None si no cambia."""
    k, L, a_m = constantes_stop(volumen, a, b, min_lotaje, units)
    candidato = precio - k
    if stop == 0:
        if (precio - precio_apertura) * L < a_m:
            return None
    elif candidato <= stop:
        return None
    return float(round(candidato, 2))


def umbral_perdida_max(volumen: float, perdida_max: float, min_lotaje: float, units: float) -> tuple:
    """(L, tope) de `perdida_max_alcanzada`: la pérdida es `(precio_apertura - precio) * L` y se alcanza al pasar `tope`."""
    return volumen * units, perdida_max * (volumen / min_lotaje)


def perdida_max_alcanzada(precio: float, precio_apertura: float, volumen: float, perdida_max: float,
                          min_lotaje: float, units: float) -> bool:
    L, tope = umbral_perdida_max(volumen, perdida_max, min_lotaje, units)
    return (precio_apertura - precio) * L > tope


def umbral_pausa(b: float, min_lotaje: float, units: float) -> float:
    """Distancia en precio sobre el stop desde la cual una OA con trailing stop pausa los reemplazos (B/2)."""
    return b / (min_lotaje * units) / 2


def pausa_por_stop(precio: float, stop: float, b: float, min_lotaje: float, units: float) -> bool:
    """True si una OA con trailing stop tiene el precio a más de B/2 (en precio) sobre su stop."""
    return stop != 0 and (precio - stop) > umbral_pausa(b, min_lotaje, units)


def cupo_oa(fraccion: float, valor_cuenta: float, perdida_max: float, lotaje: float, min_lotaje: float) -> int:
    """Tope de OA (X1 no tiene): cuántas caben si cada una perdiera su pérdida máxima."""
    return math.floor(fraccion * valor_cuenta / (perdida_max * (lotaje / min_lotaje)))


def distancia_usd(precio: float, soporte: float, lotaje: float, units: float) -> float:
    return (precio - soporte) * lotaje * units


def oe_a_liberar(distancia_nueva: float, distancias_oe: dict):
    """Límite de órdenes de la cuenta: qué OE sacar para que entre una nueva.

    `distancias_oe`: {clave: distancia_usd} de las OE de todos los activos con mercado abierto. Retorna la clave de la
    más lejana solo si está más lejos que la nueva; None = la nueva se queda en O0. X1 la usa en liberar_orden_lejana
    ([X5V4-F5])."""
    if not distancias_oe:
        return None
    clave = max(distancias_oe, key=distancias_oe.get)
    return clave if distancias_oe[clave] > distancia_nueva else None
