HIPOTESIS = {
    'id': 'H012',
    'activo': 'TSLA',
    'compara_con': 'H010',
    'cambio': 'Cuántos niveles: 12, 24, 45, 90 o 180 (5 corridas). Lo demás igual a la ganadora de H010: todos en el tercio de abajo '
              'del rango visto, A en 18 USD, factor_B en 0,85, pérdida máxima en 100 USD, regenerados cada 24 horas. Los 180 '
              'son la ganadora de H010 otra vez.',
    'mecanismo': 'En TSLA N siempre fue 180 (la receta de la demo). Las OA cuentan dentro de N, así que N también es un tope de OA: '
                 'la ganadora de H010 llega a 26 OA a la vez, y con 12 niveles no pasaría de 12. Ejemplo con el 2022: las 7 OA '
                 'del 4 de enero se compraron entre 389,5 y 390,4 con 180 niveles apretados en el tercio del rango de ese día; '
                 'con 12 niveles quedan a unos 0,7 USD uno del otro y caben las mismas 7, pero ya no hay más para comprar en '
                 'la bajada. Lo que se espera ganar es menos OA abiertas en una caída larga (el 2022 y 2025 son de lo que se '
                 'cortó); lo que se espera perder son las compras de 2024 y 2025 (+2.094 y +2.175 USD) que salen del tope de '
                 '26. No se sabe cuál pesa más. Una sola corrida por N y un solo camino de precios.',
    'comprobacion': 'Los 180 tienen que dar lo mismo que la ganadora de H010 (5.998 USD, peor caída de 79,1 % y puntaje 2,693); si '
                    'no calza, la política está mal. Cuenta como mejora un N que supere ese puntaje y siga operando (12 compras '
                    'al año o más; la de H010 hace 44). Mirar máximo de OA (no puede pasar de N), compras, cierres por pérdida '
                    'máxima y 2022 (-2.126 USD). Si el ganador queda en 12, la siguiente lo pasa otra vez.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': '12, 24, 45, 90 o 180 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 180,
              'rango': (12, 180), 'opciones': [12, 24, 45, 90, 180]},
        'a': {'regla': 'Siempre 18 USD', 'inicial': 18.0, 'rango': (18.0, 18.0)},
        'factor_b': {'regla': 'Siempre 0,85', 'inicial': 0.85, 'rango': (0.85, 0.85)},
        'perdida_max': {'regla': 'Siempre 100 USD', 'inicial': 100.0, 'rango': (100.0, 100.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Todos los niveles en el tercio de abajo del rango visto, desde el mínimo',
              'azar': False, 'semilla': None},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    forma = niv.tramo(e.minimo, e.minimo + (e.maximo - e.minimo) / 3.0)
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles)
