import pandas as pd

HIPOTESIS = {
    'id': 'H035',
    'activo': 'ANT',
    'compara_con': 'H027',
    'cambio': 'A deja de ser fijo en 1,75 USD y sigue la volatilidad: 0,6, 0,8, 1 o 1,3 veces el ATR de 14 horas en USD de la hora de actualización (atr_14 de X3, nunca bajo 1,5 USD, el piso de la ficha), contra 1,75 USD fijos (5 combinaciones, 108 semillas cada una: 540 corridas). '
              'Lo demás es la ganadora de H027: 99 % de los niveles en la banda de 3 % bajo el precio y el resto parejo, 250 niveles al azar, pérdida máxima base de 2.400 USD que baja a la mitad con el precio en el 50 % de arriba del rango visto, Δ de 2 días, factor_B en 1 y nivel de riesgo 14.',
    'mecanismo': 'En ANT A se ha probado fijo en USD (H001, H012, H026) y como porcentaje del precio (H020); la banda ya sigue la volatilidad (H027 y H033, sin mejora sobre 3 % fijo). Aquí A mide la distancia entre el nivel y su salida, y la volatilidad define cuánto se mueve el precio en una hora. '
                 'El ATR de 14 horas de ANT va de 1,37 a 4,61 USD en las 439 velas (media 2,56; mediana 2,51), o sea que 1,75 USD fijos es 0,7 veces la media y 1,3 a 0,4 veces según la hora; con 0,6 a 1,3 veces el ATR A queda entre 1,5 USD (el piso) y unos 6 USD. '
                 'En una comprobación de una semilla antes de correr, el valor final fue de 4.290 USD con 1,75 USD fijos (210 compras), 3.053 con 0,6 veces (49 compras), 3.055 con 0,8 (35), 4.310 con 1 (194) y 3.996 con 1,3 (157): con 0,6 y 0,8 veces A queda mucho tiempo en el piso de 1,5 USD y las compras bajan a una cuarta parte, y no se sabe por qué; la prueba con 108 semillas dirá si es una semilla. '
                 'Son 32 días y un solo camino de precios, así que es de poco peso.',
    'comprobacion': 'La combinación de 1,75 USD fijos es la ganadora de H027 otra vez (1,222 de promedio con 45 semillas) y tiene que dar parecido con 108 semillas. Cuenta como mejora un promedio sobre 1,333 (la grilla de H024) con 12 compras al año o más. '
                    'Mirar el promedio por regla de A, el valor final, la peor caída, las compras y las corridas quemadas. '
                    'Si 1 vez el ATR queda sobre 1,333, A atado a la volatilidad sirve en ANT; si ninguna regla pasa de 1,23, A queda descartado como palanca para ANT con estos 32 días.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A es el mayor entre 1,5 USD (el piso) y 0,6, 0,8, 1 o 1,3 veces el ATR de 14 horas en USD (atr_14 de X3) de la hora de actualización; "f175" es 1,75 USD fijos', 'inicial': 1.75, 'rango': (1.5, 12.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad (1.200 USD)',
                        'inicial': 2400.0, 'rango': (1200.0, 2400.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'A según el ATR: "f175" es 1,75 USD fijos; "a80" es 0,8 veces el ATR de 14 horas de la vela de actualización (nunca bajo 1,5 USD). El 99 % de los niveles va en la banda de 3 % bajo el precio y el resto parejo; '
                       'los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 108, 'opciones': ['f175', 'a60', 'a80', 'a100', 'a130']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = 0.50
PESO = 0.99
ANCHO_FIJO = 0.03
RATIO_PM = 2
A_PISO = 1.5
A_TOPE = 12.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def _atr(e):
    """ATR de 14 horas en USD de X3 (atr_14); None si aún no lo trae."""
    v = e.mercado.get('atr_14') if e.mercado else None
    if v is None or v != v:
        return None
    return float(v)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en el 50 % de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - UMBRAL:
        pm = p.perdida_max / RATIO_PM
    if not e.actualiza:
        return Ajuste(perdida_max=pm)
    ancho = ANCHO_FIJO
    a = None
    atr = _atr(e)
    if p.d != 'f175' and atr is not None:
        a = min(A_TOPE, max(A_PISO, int(p.d[1:]) / 100 * atr))
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles, a=a, perdida_max=pm)
