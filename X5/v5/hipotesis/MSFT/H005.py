HIPOTESIS = {
    'id': 'H005',
    'activo': 'MSFT',
    'compara_con': 'H004',
    'cambio': 'A en 3, 6, 12 y 24 USD y factor_B en 0,5, 0,75 y 1, todas las combinaciones (12 corridas); N fijo en 2 niveles, '
              'pérdida máxima en 270 USD y lo demás igual a H004: regenerados cada 24 horas. La de A 3 con 0,5 es la '
              'ganadora de H004 otra vez.',
    'mecanismo': 'En H004 el puntaje subió cada vez que bajó N y el mejor fue 2 niveles, lo mínimo posible (0,693 contra 0,540 '
                 'con 8). Pero casi no opera: 42 compras en 4,5 años, todas cerradas por trailing stop, +129 USD en total y '
                 'una peor caída de 2,5 %. El puntaje alto viene de que casi no hay riesgo, no de que gane mucho. Si ese '
                 'camino sirve, lo que falta es que cada compra gane más. A fija a qué ganancia parte el stop y cuánto '
                 'tiene que subir el precio, y factor_B cuánto se acerca el stop al precio (B = factor_B x A, entre 0 y 1). '
                 'Ejemplo: con A 3 cada ganancia ronda los 3 USD; con A 12 debería ser mayor, a costa de menos compras (el '
                 'precio tiene que subir más para cerrar). MSFT pasó de 215 a 557 USD, así que 3 USD es el 1,4 % del precio '
                 'al inicio y el 0,5 % al final. No se sabe si más A suma o solo deja menos compras, y cada combinación es '
                 'una sola corrida.',
    'comprobacion': 'La combinación A 3 y factor_B 0,5 tiene que dar lo mismo que la ganadora de H004 (3.129 USD, peor '
                    'caída de 2,5 % y puntaje 0,693). Cuenta como mejora una combinación que supere ese puntaje, y vale más '
                    'si lo hace con más compras y más ganancia y no con menos operaciones. Si el ganador queda en A 24, la '
                    'siguiente lo pasa otra vez; si queda en factor_B 1, ahí se queda. Sin azar, no se sabe cuánto es suerte.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 2 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 2, 'rango': (2, 12)},
        'a': {'regla': 'A de 3, 6, 12 o 24 USD', 'inicial': 3.0, 'rango': (3.0, 24.0), 'opciones': [3.0, 6.0, 12.0, 24.0]},
        'factor_b': {'regla': 'factor_B de 0,5, 0,75 o 1', 'inicial': 0.5, 'rango': (0.5, 1.0),
                     'opciones': [0.5, 0.75, 1.0]},
        'perdida_max': {'regla': 'Siempre 270 USD', 'inicial': 270.0, 'rango': (270.0, 270.0)},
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
