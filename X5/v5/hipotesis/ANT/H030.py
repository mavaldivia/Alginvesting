HIPOTESIS = {
    'id': 'H030',
    'activo': 'ANT',
    'compara_con': 'H027',
    'cambio': 'Se separan las dos pérdidas máximas de la regla de zona: la de arriba (con el precio en el 50 % de arriba del rango visto, la que rige casi todo el tiempo) en 600, 800, 1.200, 1.600 o 2.400 USD y la de abajo en 1.800, 2.400 o 2.700 USD (15 combinaciones). '
              'Lo demás es la ganadora de H027: 99 % de los niveles en la banda de 3 % bajo el precio y el resto parejo, 250 niveles al azar, A en 1,75 USD, Δ de 2 días, factor_B en 1, sin espera y nivel de riesgo 14. Cada combinación corre 36 semillas (540 corridas).',
    'mecanismo': 'En ANT el precio está en el 30, 50 y 70 % de arriba de su rango visto el 76, 80 y 83 % de las horas, así que el umbral de la zona casi no mueve nada y rige casi siempre la pérdida máxima de arriba; la de abajo solo rige el 20 % de las horas. '
                 'El tope de OA es floor(0,99 x cuenta / pérdida máxima): con la cuenta en 3.000 USD da 4, 3, 2 y 1 OA con 600, 800, 1.200 y 1.600 a 2.400 USD, y la corrida guardada de H027 llegó a 3 OA a la vez. '
                 'En H023 (80 % de los niveles en la banda de 3 % y niveles en grilla, no al azar) bajar la pérdida máxima de arriba a un cuarto, un octavo y un dieciseisavo de la base dio 0,89, 0,84 y 0,78 con valor final de 3.475, 3.636 y 3.977 USD y peor caída de 2,8, 5,0 y 8,5 %: más tope sube el valor y la caída, y el puntaje baja porque la caída pesa la mitad. '
                 'Con niveles al azar y la banda de 3 % solo se ha movido la de arriba como la mitad de la base (H024 a H027), no cada una por separado, y no se sabe si un tope mayor (600 y 800 USD) sube o baja el puntaje con esta combinación. '
                 'Son 32 días y un solo camino de precios; la pérdida máxima además es el límite de pérdida de cada OA, así que más baja cierra antes.',
    'comprobacion': 'La combinación de 1.200 USD arriba y 2.400 USD abajo es la ganadora de H027 otra vez (1,228; 4.297 USD, peor caída de 0,7 %; el promedio de sus 45 semillas fue 1,222) y tiene que dar parecido con 36 semillas. Cuenta como mejora una combinación con puntaje sobre 1,333 (la grilla de H024) con 12 compras al año o más, aunque aquí no es el objetivo. '
                    'Mirar el promedio por pérdida máxima de arriba (600, 800, 1.200, 1.600 y 2.400) y por la de abajo (1.800, 2.400 y 2.700), el máximo de OA, las compras, el valor final y la peor caída (pesa la mitad en el puntaje). '
                    'Si la ganadora queda en un borde (600 o 2.400 arriba, 1.800 o 2.700 abajo) la siguiente lo pasa; si el promedio baja al subir el tope, 1.200 queda como la regla.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 1,75 USD', 'inicial': 1.75, 'rango': (1.75, 1.75)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de abajo (con el precio en el 50 % de abajo del rango visto) de 1.800, 2.400 o 2.700 USD; la de arriba va en la etiqueta d',
                        'inicial': 2400.0, 'rango': (600.0, 2700.0), 'opciones': [1800.0, 2400.0, 2700.0]},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Pérdida máxima de arriba (con el precio en el 50 % de arriba del rango visto): "a0800" son 800 USD. '
                       'El 99 % de los niveles va en la banda de 3 % bajo el precio y el resto parejo, al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 36, 'opciones': ['a0600', 'a0800', 'a1200', 'a1600', 'a2400']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = 0.50
PESO = 0.99
ANCHO = 0.03


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en el 50 % de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - UMBRAL:
        pm = float(p.d[1:])
    if not e.actualiza:
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles, perdida_max=pm)
