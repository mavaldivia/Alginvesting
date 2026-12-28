HIPOTESIS = {
    'id': 'H027',
    'activo': 'MSFT',
    'compara_con': 'H026',
    'cambio': 'Se baja la pérdida máxima hasta el piso de la ficha (100, 110 o 120 USD) y se afina factor_B (0,4, 0,5 o 0,6) con A en 35 o 36 USD (18 combinaciones), porque en H026 la pérdida máxima más baja ganó en el borde y factor_B de 0,5 quedó entre 0,35 y 0,7. '
              'Lo demás es la ganadora de H026: espera de 40 % antes de poner niveles, 90 niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo, Δ de 15 días y nivel de riesgo 14. Cada combinación corre 30 semillas (540 corridas).',
    'mecanismo': 'En H026 la pérdida máxima de 110, 120, 130, 140 y 160 USD dio 4,44, 4,01, 3,81, 3,27 y 3,38 (con factor_B en 0,5: 5,44, 4,95, 4,93, 4,42 y 4,25; valor final de 18.582, 17.054, 16.500, 14.717 y 15.275 USD): sube al bajar y 110 USD era el borde. '
                 'El tope de OA es floor(0,99 x cuenta / pérdida máxima): con la cuenta en 3.000, 5.236 y 8.523 USD (2022, 2023 y 2024) da 27, 47 y 76 con 110 USD y 29, 51 y 84 con 100 USD, y 24, 43 y 70 con 120 USD. '
                 'factor_B de 0,35, 0,5 y 0,7 dio 2,86, 4,80 y 3,70 en H026: 0,5 queda adentro, y 0,4 y 0,6 no se han probado con la pérdida máxima baja. '
                 'No se sabe si bajar el tope más allá de 110 sigue ayudando o si hay un punto donde las OA de 2022 a 2024 empiezan a caer (con 20 niveles en H014 la pérdida máxima de 150 USD dio 0,879 y la de 200 USD 0,944, o sea que bajar ahí no ayudaba); '
                 'es un solo camino de precios y la espera de 40 % parte el 2022-09-20.',
    'comprobacion': 'La combinación de pérdida máxima de 110 USD, factor_B en 0,5 y A en 35 USD es la ganadora de H026 otra vez (5,369; 22.273 USD, peor caída de 42,6 %; el promedio de sus 24 semillas fue 5,470) y tiene que dar parecido con 30 semillas. '
                    'Cuenta como mejora una combinación con puntaje sobre 5,369 y 12 compras al año o más. Mirar el promedio por pérdida máxima (100, 110 y 120 USD) y por factor_B (0,4, 0,5 y 0,6), la peor caída (pesa la mitad en el puntaje), el máximo de OA, las corridas quemadas y el resultado por año '
                    '(2022 a 2024, cuando el tope aprieta). Si la ganadora queda en un borde (100 o 120 USD, factor_B de 0,4 o 0,6) la siguiente lo pasa; con 100 USD la pérdida máxima ya queda en el piso de la ficha.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 90 niveles libres, más las OA abiertas', 'inicial': 90, 'rango': (2, 250)},
        'a': {'regla': 'A de 35 o 36 USD', 'inicial': 35.0, 'rango': (35.0, 36.0), 'opciones': [35.0, 36.0]},
        'factor_b': {'regla': 'factor_B de 0,4, 0,5 o 0,6', 'inicial': 0.5, 'rango': (0.4, 0.6), 'opciones': [0.4, 0.5, 0.6]},
        'perdida_max': {'regla': 'Pérdida máxima de 100, 110 o 120 USD', 'inicial': 110.0, 'rango': (100.0, 120.0),
                        'opciones': [100.0, 110.0, 120.0]},
        'delta_h': {'regla': 'Cada 15 días', 'inicial': 360.0, 'rango': (360.0, 360.0)},
        'd': {'regla': 'Niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo, y espera de 40 % antes de poner niveles (el rango visto tiene '
                       'que llegar al 40 % del precio); la semilla fija el sorteo',
              'azar': True, 'semilla': 0, 'semillas': 30},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = 0.10
PESO = 0.8
ESPERA = 0.40


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.niveles and (e.maximo - e.minimo) / e.precio < ESPERA:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles)
