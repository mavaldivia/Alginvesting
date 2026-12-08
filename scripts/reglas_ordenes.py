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
                    pausa: bool = False, bloqueados=(), cupo: int | None = None) -> Decision:
    """Qué OE poner y cancelar ahora.

    `soportes`: lista vigente ya normalizada. `oe`/`oa`: soportes que hoy son OE y OA. `max_oe`: N del activo.
    `pausa`: alguna OA cumple `pausa_por_stop`. `bloqueados`: soportes que no se pueden poner por ahora.
    `cupo`: tope de OA (`cupo_oa`); None = sin tope, como X1."""
    if cupo is not None and len(oa) >= cupo:
        return Decision(cancelar=tuple(oe))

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


def nuevo_stop(precio: float, precio_apertura: float, stop: float, volumen: float, a: float, b: float,
               min_lotaje: float, units: float) -> float | None:
    """Trailing stop de una OA (`stop` = 0 es sin stop). Retorna el stop a enviar, o None si no cambia."""
    m = volumen / min_lotaje
    L = volumen * units
    candidato = precio - b * m / L
    if stop == 0:
        if (precio - precio_apertura) * L < a * m:
            return None
    elif candidato <= stop:
        return None
    return float(round(candidato, 2))


def perdida_max_alcanzada(precio: float, precio_apertura: float, volumen: float, perdida_max: float,
                          min_lotaje: float, units: float) -> bool:
    return (precio_apertura - precio) * (volumen * units) > perdida_max * (volumen / min_lotaje)


def pausa_por_stop(precio: float, stop: float, b: float, min_lotaje: float, units: float) -> bool:
    """True si una OA con trailing stop tiene el precio a más de B/2 (en precio) sobre su stop."""
    return stop != 0 and (precio - stop) > b / (min_lotaje * units) / 2


def cupo_oa(fraccion: float, valor_cuenta: float, perdida_max: float, lotaje: float, min_lotaje: float) -> int:
    """Tope de OA (X1 no tiene): cuántas caben si cada una perdiera su pérdida máxima."""
    return math.floor(fraccion * valor_cuenta / (perdida_max * (lotaje / min_lotaje)))


class ReglaCuenta(NamedTuple):
    """Fracción del tope de OA según cómo viene la cuenta (`[X5V4-Q1]`, decisiones.md). Con `ganancia` = valor sobre el
    capital inicial y `caída` = baja desde el máximo de la cuenta: `base + sube × min(1, ganancia / ganancia_ref)
    − baja × min(1, caída / caida_ref)`, acotada entre `piso` y `techo`."""
    sube: float
    ganancia_ref: float
    baja: float
    caida_ref: float
    piso: float = 0.5
    techo: float = 1.0  # sobre 1,0 empieza la quema (P3_resultados.md)


REGLAS_CUENTA = {
    'A': ReglaCuenta(sube=0.0, ganancia_ref=0.20, baja=0.35, caida_ref=0.30),  # solo protege
    'B': ReglaCuenta(sube=0.15, ganancia_ref=0.20, baja=0.35, caida_ref=0.30),  # protege y sube
    'C': ReglaCuenta(sube=0.0, ganancia_ref=0.20, baja=0.35, caida_ref=0.15),  # protege más rápido
}


def fraccion_tope(regla: ReglaCuenta, base: float, valor_cuenta: float, maximo_cuenta: float, capital: float) -> float:
    """Fracción del tope para `cupo_oa`. La ganancia solo sube (bajo el capital inicial vale 0): la pérdida ya la
    castiga la caída."""
    ganancia = max(0.0, valor_cuenta / capital - 1)
    caida = max(0.0, 1 - valor_cuenta / maximo_cuenta)
    sube = regla.sube * min(1.0, ganancia / regla.ganancia_ref)
    baja = regla.baja * min(1.0, caida / regla.caida_ref)
    return min(regla.techo, max(regla.piso, base + sube - baja))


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
