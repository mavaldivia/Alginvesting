HIPOTESIS = {
    'id': 'H011',
    'activo': 'NVDA',
    'compara_con': 'H010',
    'cambio': 'Qué tan ancha es la banda bajo el precio donde va el 80 % de los 720 niveles: 15, 20, 30 o 50 % del precio (4 '
              'corridas). El otro 20 % va parejo en todo el rango. Lo demás igual a la ganadora de H010: A en 6 USD, factor_B en '
              '1, pérdida máxima en 50 USD, regenerados cada 24 horas. La de 15 % es la ganadora de H010 otra vez.',
    'mecanismo': 'En H008 la banda del 15 % fue la más ancha que se probó (3, 6, 10 y 15 %) y ganó con 720 niveles; con 180 niveles '
                 'también ganó la de 15 % (H007). Con 720 niveles las vecinas dan 3.562 USD (banda de 10 %), 30.102 USD (360 '
                 'niveles y 15 %) y 42.025 USD (720 y 15 %), así que el ancho no se ha pasado: no se sabe dónde se corta hacia '
                 'arriba. Ejemplo: con el precio en 200 USD, la banda de 15 % mide 30 USD y 576 niveles quedan a 0,05 USD uno '
                 'del otro; con 30 % mide 60 USD y quedan a 0,10 USD, así que cada baja de 1 USD compra la mitad de veces y '
                 'hay menos OA a la vez (con 15 % hay hasta 516). Lo que se gana es una cuenta con menos OA abiertas en una '
                 'baja; lo que se pierde son las compras del último tramo de cada baja. Una sola corrida por ancho y un solo '
                 'camino de precios, y el 15 % ya mostró ser un pico aislado (H009: 8 semillas, 55 % de confiabilidad).',
    'comprobacion': 'La de 15 % tiene que dar lo mismo que la ganadora de H010 (42.025 USD, peor caída de 64,0 % y puntaje 3,826); '
                    'si no calza, la política está mal. Cuenta como mejora un ancho que supere ese puntaje y siga operando (12 '
                    'compras al año o más). Mirar máximo de OA (cuántas bajan con el ancho), compras, valor final y peor caída. '
                    'Si el ganador queda en 50 %, la siguiente lo pasa otra vez. Cada corrida de 720 niveles es lenta (unos 15 '
                    'minutos la tanda).',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 720 niveles libres, más las OA abiertas (con una banda angosta dos niveles pueden caer en el '
                       'mismo precio y queda uno)', 'inicial': 720, 'rango': (2, 720)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Siempre 50 USD', 'inicial': 50.0, 'rango': (50.0, 50.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Ancho de la banda bajo el precio con el 80 % de los niveles (el 20 % va parejo): banda_15, banda_20, '
                       'banda_30 o banda_50, el porcentaje del precio que baja la banda',
              'azar': False, 'semilla': None,
              'opciones': ['banda_15', 'banda_20', 'banda_30', 'banda_50']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = {'banda_15': 0.15, 'banda_20': 0.20, 'banda_30': 0.30, 'banda_50': 0.50}


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((0.8, niv.tramo((1.0 - ANCHO[p.d]) * e.precio, e.precio)), (0.2, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles)
