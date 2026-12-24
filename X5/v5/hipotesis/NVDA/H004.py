HIPOTESIS = {
    'id': 'H004',
    'activo': 'NVDA',
    'compara_con': 'H003',
    'cambio': 'factor_B en 0,7, 1, 1,4 y 2 y A en 4, 6 y 8 USD, todas las combinaciones (12 corridas); pérdida máxima fija en '
              '50 USD y lo demás igual a H003: 180 niveles regenerados cada 24 horas. La de A 8 con 0,7 es la ganadora de '
              'H003 otra vez.',
    'mecanismo': 'En H003 factor_B subió el puntaje de forma pareja: con A en 4, 5, 6 y 8 la de 0,7 le ganó a la de 0,5 y la de '
                 '0,5 a la de 0,3 (con A 6: 0,83, 0,57 y 0,44), y 0,7 es lo más alto que se probó. A, en cambio, quedó '
                 'adentro: 8 gana, 6 va muy cerca (0,826) y 12 baja a 0,63. Por eso en esta se deja A en 4, 6 y 8 y se pasa el '
                 'borde de factor_B con 1, 1,4 y 2 (1,4, 2 y 2,9 veces el 0,7). factor_B fija cuánto se acerca el stop '
                 'al precio (B = factor_B x A): con 2 y A 8, B es 16 USD. Un stop más lejos aguanta más ruido y cierra con '
                 'ganancias mayores, pero devuelve más cuando el precio se da vuelta. En los eventos de H003 los 686 trailing '
                 'stops suman +6.849 USD (unos 10 cada uno) y los 42 cierres por pérdida máxima -2.146 USD. No se sabe si '
                 'el efecto sigue o se corta, y cada combinación es una sola corrida.',
    'comprobacion': 'La combinación A 8 y factor_B 0,7 tiene que dar lo mismo que la ganadora de H003 (7.495 USD, peor caída '
                    'de 24,7 % y puntaje 0,838). Cuenta como mejora una combinación que supere ese puntaje. Si el ganador '
                    'queda en factor_B 2, la siguiente lo pasa otra vez. Mirar compras y máximo de OA a la vez. Sin azar, no '
                    'se sabe cuánto es suerte de la grilla.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'A de 4, 6 u 8 USD', 'inicial': 8.0, 'rango': (4.0, 8.0), 'opciones': [4.0, 6.0, 8.0]},
        'factor_b': {'regla': 'factor_B de 0,7, 1, 1,4 o 2', 'inicial': 0.7, 'rango': (0.7, 2.0),
                     'opciones': [0.7, 1.0, 1.4, 2.0]},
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
