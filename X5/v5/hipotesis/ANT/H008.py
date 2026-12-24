HIPOTESIS = {
    'id': 'H008',
    'activo': 'ANT',
    'compara_con': 'H007',
    'cambio': 'Cómo se reparten los 180 niveles entre el mínimo y el máximo vistos: parejos en dólares, o el 80 % en una banda '
              'bajo el precio del 20, 10, 5 o 2 % del precio y el otro 20 % parejo en todo el rango (5 corridas). Lo demás '
              'igual a la ganadora de H007: A en 1,5 USD, factor_B en 0,75, pérdida máxima en 550 USD, regenerados cada 7 '
              'días. Los parejos son la ganadora de H007 otra vez.',
    'mecanismo': 'En H007 el precio de ANT subió de 96 a 144 USD en los 32 días y la grilla pareja se arma con el rango visto: '
                 'cuando el precio sube, la mayoría de los niveles queda abajo, lejos, y solo unos pocos quedan cerca de donde '
                 'está el precio. Ejemplo: con el precio en 140 y el mínimo visto en 96, el rango es 44 USD y cada uno de los '
                 '180 niveles queda a 0,24 USD del siguiente; los que caen a más de 6 USD del precio (un 4 %) casi nunca se '
                 'tocan. Con el 80 % en la banda del 5 % (7 USD) esos 144 niveles quedan a 0,05 USD entre ellos y cada baja '
                 'chica compra varias veces. A cambio, si el precio cae más que la banda entre una regeneración y otra (7 '
                 'días), esos niveles quedan sobre el precio y no compran. Es la idea que se mira porque la subida de ANT '
                 'deja la grilla pareja casi sin usar, no porque haya funcionado en otro activo. No se sabe cuánto es suerte: '
                 '32 días y un camino de precios, una corrida por forma.',
    'comprobacion': 'La parejo tiene que dar lo mismo que la ganadora de H007 (3.224 USD, peor caída de 2,9 % y puntaje '
                    '0,819); si no calza, la política está mal. Cuenta como mejora una forma que supere ese puntaje y siga '
                    'operando. Mirar compras, valor final y peor caída: si el puntaje sube solo porque cae la caída y el valor '
                    'final baja, no es una mejora clara. Si el ganador queda en la banda de 2 %, la siguiente la pasa otra '
                    'vez. Sin azar, cada forma es una corrida.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Hasta 180 niveles distintos: con una banda angosta dos niveles pueden caer en el mismo precio y queda '
                       'uno', 'inicial': 180, 'rango': (2, 180)},
        'a': {'regla': 'Siempre 1,5 USD', 'inicial': 1.5, 'rango': (1.5, 1.5)},
        'factor_b': {'regla': 'Siempre 0,75', 'inicial': 0.75, 'rango': (0.75, 0.75)},
        'perdida_max': {'regla': 'Siempre 550 USD', 'inicial': 550.0, 'rango': (550.0, 550.0)},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'Parejos entre el mínimo y el máximo vistos, o el 80 % en la banda bajo el precio del 20, 10, 5 o 2 % '
                       'del precio y el 20 % parejo en todo el rango: pareja, banda_20, banda_10, banda_5 o banda_2',
              'azar': False, 'semilla': None,
              'opciones': ['pareja', 'banda_20', 'banda_10', 'banda_5', 'banda_2']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = {'banda_20': 0.20, 'banda_10': 0.10, 'banda_5': 0.05, 'banda_2': 0.02}


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    if p.d == 'pareja':
        return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((0.8, niv.tramo((1.0 - ANCHO[p.d]) * e.precio, e.precio)), (0.2, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles)
