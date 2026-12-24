HIPOTESIS = {
    'id': 'H009',
    'activo': 'NVDA',
    'compara_con': 'H008',
    'cambio': 'La ganadora de H008 (720 niveles con el 80 % en la banda del 15 % bajo el precio y el 20 % parejo, A en 6 USD, '
              'factor_B en 1, pérdida máxima en 50 USD, regenerados cada 24 horas) con los niveles sorteados al azar siguiendo '
              'esa misma forma, en vez de en grilla regular, y 8 semillas (8 corridas).',
    'mecanismo': 'La ganadora de H008 es un pico aislado: 42.025 USD con peor caída de 64,0 %, mientras sus vecinas dan 3.562 USD '
                 '(720 niveles y banda de 10 %), 30.102 USD (360 y 15 %) y 23.858 USD (180 y 10 %). Con una grilla regular cada '
                 'combinación es una sola corrida y no se sabe cuánto es de la configuración y cuánto es de dónde cayó cada nivel. '
                 'Con niveles al azar siguiendo la misma forma, cada semilla sortea otro reparto de los 720 niveles y las 8 '
                 'corridas dan un promedio y un desvío de la misma configuración. Ejemplo: si el promedio queda en 38.000 USD '
                 'con desvío de 3.000, la de 42.025 era una corrida normal; si el promedio es 15.000 con desvío de 12.000, fue '
                 'suerte de la grilla. Hay también una duda de tamaño: la corrida llega a 516 OA a la vez y 8.263 compras, y '
                 'queda ver si el promedio de las semillas se mantiene en ese orden.',
    'comprobacion': 'Promedio y desvío del puntaje de las 8 semillas contra la grilla regular de H008 (42.025 USD, peor caída '
                    'de 64,0 % y puntaje 7,602). Con 8 semillas el puntaje trae el error estándar, así que no es comparable '
                    'directo con el de una sola corrida: se mira el promedio de valor final y de peor caída y cuánto cae el '
                    'puntaje por el error. Si el promedio queda a menos de un error estándar de 7,602, la ganadora de H008 no '
                    'era suerte; si queda muy abajo, sí. Mirar compras y máximo de OA.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Hasta 720 niveles distintos: con la banda angosta dos niveles al azar pueden caer en el mismo precio y '
                       'queda uno', 'inicial': 720, 'rango': (2, 720)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Siempre 50 USD', 'inicial': 50.0, 'rango': (50.0, 50.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Al azar siguiendo la forma: 80 % de los niveles en la banda del 15 % bajo el precio y 20 % parejo, otra '
                       'semilla en cada corrida',
              'azar': True, 'semilla': 1, 'semillas': 8},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

BANDA = 0.15


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # La semilla de la corrida más la hora: cada regeneración sortea un reparto distinto y la corrida se repite igual.
    hora = int(e.ts.timestamp() // 3600)
    forma = niv.mezcla((0.8, niv.tramo((1.0 - BANDA) * e.precio, e.precio)), (0.2, niv.uniforme))
    g = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=[p.semilla, hora], oa=e.niveles_oa)
    return Ajuste(niveles=g.niveles)
