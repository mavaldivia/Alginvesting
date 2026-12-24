HIPOTESIS = {
    'id': 'H005',
    'activo': 'ANT',
    'compara_con': 'H004',
    'cambio': 'La ganadora de H004 (A en 1,5, factor_B en 0,75, pérdida máxima en 550 USD, 180 niveles regenerados cada 24 '
              'horas) con los niveles repartidos al azar entre el mínimo y el máximo vistos, en vez de en grilla pareja, y '
              '20 semillas (20 corridas).',
    'mecanismo': 'ANT aprende solo 32 días con un solo camino de precios (una suba de 58 %), y en H001 a H004 los niveles '
                 'eran siempre la grilla pareja: cada cambio es una sola corrida y no hay cómo medir cuánto es suerte. Las '
                 'diferencias entre las mejores son chicas (3.230 a 3.284 USD y caída entre 3,7 y 4,2 %) y la propia memoria de '
                 'ANT dice que con una diferencia así hay que medirla con niveles al azar y 10 semillas o más. Con niveles al '
                 'azar cada semilla sortea otro reparto de los 180 niveles, así que las 20 corridas dan un promedio y un '
                 'desvío de la misma configuración: el promedio dice cuánto vale la idea sin la suerte de una grilla, y el '
                 'desvío cuánto se movió por esa suerte. Ejemplo: si el promedio queda en 3.200 USD con desvío de 40, la grilla '
                 'pareja de 3.230 es una corrida normal; si el promedio es 2.900 con desvío de 300, la grilla fue afortunada. '
                 'Los niveles regulares siguen siendo el punto de comparación.',
    'comprobacion': 'Promedio y desvío de las 20 semillas contra la grilla pareja de H004 (3.230 USD, peor caída de 3,7 % y '
                    'puntaje 0,695). Con 20 semillas el puntaje trae el error estándar, así que no es comparable directo con '
                    'el de una sola corrida: se mira el promedio de valor final y de peor caída, y cuánto cae el puntaje por '
                    'el error. Si el promedio de las semillas queda a menos de un error estándar de la grilla pareja, la '
                    'diferencia entre las mejores de ANT no se separa de la suerte.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Hasta 180 niveles distintos: con un rango angosto dos niveles al azar pueden caer en el mismo precio y queda uno', 'inicial': 180, 'rango': (2, 180)},
        'a': {'regla': 'Siempre 1,5 USD', 'inicial': 1.5, 'rango': (1.5, 1.5)},
        'factor_b': {'regla': 'Siempre 0,75', 'inicial': 0.75, 'rango': (0.75, 0.75)},
        'perdida_max': {'regla': 'Siempre 550 USD', 'inicial': 550.0, 'rango': (550.0, 550.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Uniforme al azar entre el mínimo y el máximo vistos, otra semilla en cada corrida',
              'azar': True, 'semilla': 1, 'semillas': 20},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # La semilla de la corrida más la hora: cada regeneración sortea un reparto distinto y la corrida se repite igual.
    # Con un rango angosto (los primeros días de ANT) los 180 sorteos no caben en ticks distintos: se quedan los distintos.
    hora = int(e.ts.timestamp() // 3600)
    g = niv.generar(p.n, e.minimo, e.maximo, modo='azar', semilla=[p.semilla, hora], oa=e.niveles_oa)
    return Ajuste(niveles=g.niveles)
