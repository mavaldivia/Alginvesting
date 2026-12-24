HIPOTESIS = {
    'id': 'H008',
    'activo': 'AMZN',
    'compara_con': 'H007',
    'cambio': 'Qué tan angosta es la banda bajo el precio donde va el 80 % de los 180 niveles: 15, 10, 7, 5 o 3 % del precio (5 '
              'corridas). El otro 20 % va parejo en todo el rango. Lo demás igual a la ganadora de H007: A en 3 USD, factor_B '
              'en 0,5, pérdida máxima en 140 USD, regenerados cada 24 horas. La de 15 % es la ganadora de H007 otra vez.',
    'mecanismo': 'En H007 la banda del 15 % fue la más angosta que se probó y ganó (8.737 USD y puntaje 0,834 contra 7.506 USD y '
                 '0,631 de la pareja en dólares). Con la banda del 15 % hay 1.554 compras contra 1.256. Ejemplo: con el precio '
                 'en 230 USD, la banda de 15 % mide 34 USD y 144 niveles quedan a 0,24 USD uno del otro; con 5 % mide 11,5 USD '
                 'y quedan a 0,08 USD, así que cada baja de 1 USD compra unas 12 veces en vez de 4. Lo que se gana son compras '
                 'más seguidas dentro de cada baja. Lo que se pierde: si el precio baja más que la banda entre una '
                 'regeneración y otra (24 horas), esos niveles quedan sobre el precio y no compran. La peor caída (52,6 %) no '
                 'se movió con la forma, y viene de las 12 OA del primer día (L004), así que no se espera que esta familia '
                 'la mueva. No se sabe dónde se corta la mejora. Una sola corrida por ancho.',
    'comprobacion': 'La de 15 % tiene que dar lo mismo que la ganadora de H007 (8.737 USD, peor caída de 52,6 % y puntaje '
                    '0,834); si no calza, la política está mal. Cuenta como mejora un ancho que supere ese puntaje y siga '
                    'operando (12 compras al año o más). Mirar compras, máximo de OA y 2022 (-1.541 USD). Si el ganador queda '
                    'en 3 %, la siguiente lo pasa otra vez; si los vecinos no acompañan (un ancho solo muy arriba de los '
                    'otros), puede ser suerte de un solo camino de precios.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Hasta 180 niveles distintos: con una banda angosta dos niveles pueden caer en el mismo precio y queda '
                       'uno', 'inicial': 180, 'rango': (2, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 140 USD', 'inicial': 140.0, 'rango': (140.0, 140.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Ancho de la banda bajo el precio con el 80 % de los niveles (el 20 % va parejo): banda_15, banda_10, '
                       'banda_7, banda_5 o banda_3, el porcentaje del precio que baja la banda',
              'azar': False, 'semilla': None,
              'opciones': ['banda_15', 'banda_10', 'banda_7', 'banda_5', 'banda_3']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = {'banda_15': 0.15, 'banda_10': 0.10, 'banda_7': 0.07, 'banda_5': 0.05, 'banda_3': 0.03}


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((0.8, niv.tramo((1.0 - ANCHO[p.d]) * e.precio, e.precio)), (0.2, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles)
