HIPOTESIS = {
    'id': 'H007',
    'activo': 'ANT',
    'compara_con': 'H006',
    'cambio': 'Cada cuánto se regeneran los niveles: 7, 10, 14 o 21 días (4 corridas). Lo demás igual a la ganadora de H006: A en '
              '1,5 USD, factor_B en 0,75, pérdida máxima en 550 USD, 180 niveles en grilla pareja. La de 7 días es la ganadora '
              'de H006 otra vez.',
    'mecanismo': 'En H006 el puntaje subió a medida que Δ se alargó (3, 6 y 24 horas: 0,797, 3 días: 0,813, 7 días: 0,819) y el '
                 'ganador quedó en el Δ más largo que se probó. Los 32 días de ANT dan solo 4 regeneraciones con 7 días: la '
                 'primera se arma con 1 día de velas (precio de 96 a 100 USD) y la última a mitad de diciembre. Ejemplo: con Δ de '
                 '21 días la grilla se arma con el rango del primer día y se renueva una sola vez, a los 21 días, así que casi '
                 'todo el periodo opera con una grilla vieja que el precio (que subió de 96 a 144) pasa por arriba y deja de '
                 'comprar; con 10 días son 3 regeneraciones. Lo que mejora con Δ largo es la caída (2,9 % contra 3,7 %), y lo '
                 'que se podría perder son las compras de la última parte. No se sabe si la mejora sigue o se corta. Son 32 '
                 'días y un camino de precios: una corrida por Δ.',
    'comprobacion': 'La de 7 días tiene que dar lo mismo que la ganadora de H006 (3.224 USD, peor caída de 2,9 % y puntaje '
                    '0,819). Cuenta como mejora un Δ que supere ese puntaje y siga operando (12 compras al año o más; con 32 '
                    'días son 2). Si el ganador queda en 21 días, la siguiente lo pasa otra vez. Mirar compras y valor final: '
                    'si el puntaje sube porque baja la caída y el valor final cae, no es una mejora clara. Sin azar, cada Δ es '
                    'una corrida y no se sabe cuánto es suerte.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 1,5 USD', 'inicial': 1.5, 'rango': (1.5, 1.5)},
        'factor_b': {'regla': 'Siempre 0,75', 'inicial': 0.75, 'rango': (0.75, 0.75)},
        'perdida_max': {'regla': 'Siempre 550 USD', 'inicial': 550.0, 'rango': (550.0, 550.0)},
        'delta_h': {'regla': 'Cada 7, 10, 14 o 21 días', 'inicial': 168.0, 'rango': (168.0, 504.0),
                    'opciones': [168.0, 240.0, 336.0, 504.0]},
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
