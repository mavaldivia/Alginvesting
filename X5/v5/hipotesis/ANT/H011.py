HIPOTESIS = {
    'id': 'H011',
    'activo': 'ANT',
    'compara_con': 'H007',
    'cambio': 'Nivel de riesgo en 5 en vez de 10, o sea un tope de OA de 0,675 en vez de 0,85 veces la cuenta, y se cruzan los parámetros '
              'que lo acompañan: A en 1,5, 2 y 3 USD, factor_B en 0,2, 0,5, 0,75 y 1, pérdida máxima en 250, 400, 550, 800 y 1.200 '
              'USD, 90, 180 o 250 niveles en grilla pareja y regenerados cada 3, 7 o 10 días, todas las combinaciones (540 '
              'combinaciones). La de A 1,5, factor_B 0,75, pérdida máxima 550, 180 niveles y 7 días es la ganadora de H007 con el '
              'nivel de riesgo en 5.',
    'mecanismo': 'En H010 subir el nivel de riesgo a 25 subió el valor final de 3.227 a 3.419 USD y la caída de 2,9 a 4,9 %, y el puntaje '
                 'bajó de 0,818 a 0,780 porque en ANT la caída pesa 4,6 y el valor 0,9 (L010). Falta ver para el otro lado: con '
                 'nivel 5 el tope es floor(0,675 x 3.000 / 550) = 3 OA, una menos que las 4 de hoy, y con pérdida máxima de 250 '
                 'USD serían 8. Ejemplo con 550 USD: menos OA abiertas a la vez baja la caída, pero también el valor, y no se '
                 'sabe cuál de las dos pesa más con los pesos de ANT. El tope depende de las dos cosas, nivel y pérdida máxima, '
                 'así que se cruza con la pérdida máxima; y como A, factor_B, N y Δ eran del nivel 10, se cruzan también para ver '
                 'si el óptimo se mueve con el tope. N y la forma de los niveles no movieron nada en H008 y H009 (el tope '
                 'limitaba), pero con tope menor podría cambiar. Son 540 combinaciones y la meta es el puntaje; ojo con que son '
                 '32 días y un solo camino de precios, así que una diferencia de pocas milésimas puede ser ruido.',
    'comprobacion': 'La combinación de A en 1,5, factor_B en 0,75, pérdida máxima en 550 USD, 180 niveles y Δ de 7 días con nivel 5 es la '
                    'referencia: H007 con nivel 10 dio 3.227 USD, peor caída de 2,9 % y puntaje 0,818 (H010 con nivel 25, 0,780). '
                    'Cuenta como mejora una combinación con puntaje sobre 0,818 que siga operando (12 compras al año o más). '
                    'Mirar máximo de OA (el tope), compras, valor final y peor caída. Si la ganadora queda en un borde (A de 3, '
                    'factor_B de 0,2, pérdida máxima de 250 o de 1.200, Δ de 3 o 10 días, 90 o 250 niveles) la siguiente lo '
                    'pasa; factor_B de 1 es el tope, y A de 1,5 es el piso. Si nivel 5 no ayuda, la siguiente prueba nivel 0.',
    'nivel_riesgo': 5,
    'reglas': {
        'n': {'regla': '90, 180 o 250 niveles libres, más las OA abiertas', 'inicial': 180, 'rango': (90, 250),
              'opciones': [90, 180, 250]},
        'a': {'regla': 'A de 1,5, 2 o 3 USD (1,5 es el piso)', 'inicial': 1.5, 'rango': (1.5, 3.0), 'opciones': [1.5, 2.0, 3.0]},
        'factor_b': {'regla': 'factor_B de 0,2, 0,5, 0,75 o 1 (el tope de factor_B)', 'inicial': 0.75, 'rango': (0.2, 1.0),
                     'opciones': [0.2, 0.5, 0.75, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima de 250, 400, 550, 800 o 1.200 USD', 'inicial': 550.0, 'rango': (250.0, 1200.0),
                        'opciones': [250.0, 400.0, 550.0, 800.0, 1200.0]},
        'delta_h': {'regla': 'Cada 3, 7 o 10 días', 'inicial': 168.0, 'rango': (72.0, 240.0), 'opciones': [72.0, 168.0, 240.0]},
        'd': {'regla': 'Grilla equidistante entre el mínimo y el máximo vistos', 'azar': False, 'semilla': None},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles)
