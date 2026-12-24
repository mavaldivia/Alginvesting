HIPOTESIS = {
    'id': 'H008',
    'activo': 'NVDA',
    'compara_con': 'H007',
    'cambio': 'Qué tan angosta es la banda bajo el precio donde va el 80 % de los niveles (3, 6, 10 o 15 % del precio) y cuántos '
              'niveles hay (180, 360 o 720), todas las combinaciones (12 corridas); el otro 20 % va parejo en todo el rango. Lo '
              'demás igual a la ganadora de H007: A en 6 USD, factor_B en 1, pérdida máxima en 50 USD, regenerados cada 24 horas. '
              'La de 15 % con 180 niveles es la ganadora de H007 otra vez.',
    'mecanismo': 'En H007 el 80 % de los niveles en la banda del 15 % bajo el precio dio 19.443 USD con 2.614 compras y hasta '
                 '170 OA a la vez, contra 7.940 USD con 900 compras y 49 OA de la pareja en dólares. Esa banda fue la más '
                 'angosta que se probó, así que el ganador está en el borde. Además con 180 niveles hay 170 OA a la vez: casi '
                 'todos los niveles ya están comprados y quedan 10 libres, así que N puede estar frenando. Ejemplo: con el '
                 'precio en 240, la banda de 15 % mide 36 USD y 144 niveles quedan a 0,25 USD; con 3 % mide 7 USD y quedan a '
                 '0,05 USD, casi pegados, así que una baja de 1 USD compra decenas de veces. Con 720 niveles hay lugar para que '
                 'las OA no ocupen todo. A cambio entran más OA al mismo tiempo, el tope de OA (0,85 x cuenta / pérdida máxima) '
                 'puede mandar y la caída de la cuenta sube. No se sabe si N o la banda es lo que limita. Una sola corrida por '
                 'combinación.',
    'comprobacion': 'La de 15 % con 180 niveles tiene que dar lo mismo que la ganadora de H007 (19.443 USD, peor caída de 31,2 % '
                    'y puntaje 3,495). Cuenta como mejora una combinación que supere ese puntaje y siga operando. Si el '
                    'ganador queda en banda de 3 % o en 720 niveles, la siguiente lo pasa otra vez. Mirar máximo de OA (si '
                    'sigue pegado a N), compras y los cierres por pérdida máxima. Sin azar, cada combinación es una corrida y '
                    'no se sabe cuánto es suerte de la grilla.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': '180, 360 o 720 niveles libres, más las OA abiertas (con una banda angosta dos niveles pueden caer en '
                       'el mismo precio y queda uno)', 'inicial': 180, 'rango': (2, 720), 'opciones': [180, 360, 720]},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Siempre 50 USD', 'inicial': 50.0, 'rango': (50.0, 50.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Ancho de la banda bajo el precio con el 80 % de los niveles (el 20 % va parejo): banda_3, banda_6, '
                       'banda_10 o banda_15, el porcentaje del precio que baja la banda',
              'azar': False, 'semilla': None,
              'opciones': ['banda_3', 'banda_6', 'banda_10', 'banda_15']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = {'banda_3': 0.03, 'banda_6': 0.06, 'banda_10': 0.10, 'banda_15': 0.15}


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((0.8, niv.tramo((1.0 - ANCHO[p.d]) * e.precio, e.precio)), (0.2, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles)
