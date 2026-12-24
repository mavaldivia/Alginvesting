HIPOTESIS = {
    'id': 'H005',
    'activo': 'NVDA',
    'compara_con': 'H003',
    'cambio': 'factor_B en 0,7, 0,85 y 1 y A en 5, 6, 8 y 10 USD, todas las combinaciones (12 corridas); pérdida máxima fija '
              'en 50 USD y lo demás igual a H003: 180 niveles regenerados cada 24 horas. La de A 8 con 0,7 es la ganadora de '
              'H003 otra vez.',
    'mecanismo': 'En H003 factor_B subió el puntaje de forma pareja: con A en 4, 5, 6 y 8 la de 0,7 le ganó a la de 0,5 y la de '
                 '0,5 a la de 0,3 (con A 8: 0,84, 0,68 y 0,55), y 0,7 es lo más alto que se probó. factor_B es una proporción '
                 'de A y llega hasta 1, así que se prueba 0,85 y 1 (con 1, B = A y el primer stop queda justo en el precio de '
                 'compra). A quedó adentro: 8 gana, 6 va muy cerca (0,826) y 12 baja a 0,63; se mira 5, 6, 8 y 10 para ver '
                 'si la zona de 6 a 8 se sostiene con el factor_B nuevo. Con A 8 y factor_B 1, B es 8 USD: el stop sigue al '
                 'precio más lejos, aguanta más ruido y cierra con ganancias mayores, pero devuelve más cuando el precio se '
                 'da vuelta. En los eventos de H003 los 686 trailing stops suman +6.849 USD (unos 10 cada uno), ninguno en '
                 'pérdida, y los 42 cierres por pérdida máxima -2.146 USD. No se sabe si el efecto sigue hasta 1 o se corta, '
                 'y cada combinación es una sola corrida.',
    'comprobacion': 'La combinación A 8 y factor_B 0,7 tiene que dar lo mismo que la ganadora de H003 (7.495 USD, peor caída '
                    'de 24,7 % y puntaje 0,838). Cuenta como mejora una combinación que supere ese puntaje. Si el ganador '
                    'queda en factor_B 1, ahí se queda. Mirar compras y máximo de OA a la vez. Sin azar, no se sabe cuánto '
                    'es suerte de la grilla.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'A de 5, 6, 8 o 10 USD', 'inicial': 8.0, 'rango': (5.0, 10.0), 'opciones': [5.0, 6.0, 8.0, 10.0]},
        'factor_b': {'regla': 'factor_B de 0,7, 0,85 o 1', 'inicial': 0.7, 'rango': (0.7, 1.0),
                     'opciones': [0.7, 0.85, 1.0]},
        'perdida_max': {'regla': 'Siempre 50 USD', 'inicial': 50.0, 'rango': (50.0, 50.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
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
