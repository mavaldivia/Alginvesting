HIPOTESIS = {
    'id': 'H006',
    'activo': 'GOOGL',
    'compara_con': 'H005',
    'cambio': 'Qué tan ancha es la banda bajo el precio donde va el 80 % de los 180 niveles: 10, 25, 50 o 70 % del precio (4 '
              'corridas). El otro 20 % va parejo en todo el rango. Lo demás igual a la ganadora de H005: A en 3 USD, factor_B '
              'en 0,5, pérdida máxima en 130 USD, regenerados cada 14 días. La de 50 % es la ganadora de H005 otra vez.',
    'mecanismo': 'En H005 la forma que ganó fue poner el 80 % de los niveles entre la mitad del precio y el precio (4.929 a '
                 '5.881 USD y puntaje de 0,675 a 0,859 con el criterio nuevo), por sobre la pareja en dólares y la mitad de '
                 'abajo del rango. Pero esa banda se probó con un solo ancho, el 50 % del precio. Ejemplo: con el precio en '
                 '300 USD, la banda de 50 % va de 150 a 300 y deja unos 144 niveles en 150 USD, uno cada 1 USD; con 25 % va '
                 'de 225 a 300 y quedan a 0,5 USD, con 70 % va de 90 a 300 y quedan a 1,4 USD. Una banda angosta compra casi '
                 'todo en caídas chicas y llena más OA; una ancha deja niveles hondos que solo sirven en una caída grande. No '
                 'se sabe de qué lado está el óptimo. Una sola corrida por ancho.',
    'comprobacion': 'La de 50 % tiene que dar lo mismo que la ganadora de H005 (5.881 USD, peor caída de 41,3 % y puntaje '
                    '0,859). Cuenta como mejora un ancho que supere ese puntaje y siga operando (12 compras al año o más). Si '
                    'el ganador queda en 10 o en 70, la siguiente lo pasa otra vez. Mirar compras, máximo de OA y 2022. Sin '
                    'azar, cada ancho es una corrida y no se sabe cuánto es suerte de la grilla.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Hasta 180 niveles distintos: con una banda angosta dos niveles pueden caer en el mismo precio y queda '
                       'uno', 'inicial': 180, 'rango': (2, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 130 USD', 'inicial': 130.0, 'rango': (130.0, 130.0)},
        'delta_h': {'regla': 'Cada 14 días', 'inicial': 336.0, 'rango': (336.0, 336.0)},
        'd': {'regla': 'Ancho de la banda bajo el precio con el 80 % de los niveles (el 20 % va parejo): banda_10, banda_25, '
                       'banda_50 o banda_70, el porcentaje del precio que baja la banda',
              'azar': False, 'semilla': None,
              'opciones': ['banda_10', 'banda_25', 'banda_50', 'banda_70']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = {'banda_10': 0.10, 'banda_25': 0.25, 'banda_50': 0.50, 'banda_70': 0.70}


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((0.8, niv.tramo((1.0 - ANCHO[p.d]) * e.precio, e.precio)), (0.2, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles)
