HIPOTESIS = {
    'id': 'H009',
    'activo': 'ANT',
    'compara_con': 'H007',
    'cambio': 'Cuántos niveles: 20, 45, 90, 180 o 360 (5 corridas). Lo demás igual a la ganadora de H007: grilla pareja entre el '
              'mínimo y el máximo vistos, A en 1,5 USD, factor_B en 0,75, pérdida máxima en 550 USD, regenerados cada 7 días. '
              'Los 180 son la ganadora de H007 otra vez.',
    'mecanismo': 'En ANT N siempre fue 180 (la receta de la demo). Con el rango visto de 96 a 144 USD son 48 USD y 180 niveles '
                 'quedan a 0,27 USD uno del otro, o sea 5 niveles dentro de un A de 1,5. Con pérdida máxima de 550 USD el '
                 'tope es de unas 4 OA a la vez (0,85 x 3.000 / 550), y las 126 compras en 32 días salen de ese puñado de '
                 'posiciones que se cierran y se vuelven a abrir. Ejemplo: con 20 niveles quedan a 2,4 USD, más que un A, así '
                 'que una baja de 2,4 USD compra una vez en vez de 9, y cada compra es una posición más separada de las '
                 'otras. En MSFT, bajar de 180 a 40 y luego a 6 niveles mejoró el puntaje mientras el tope de OA era lo que '
                 'llenaba la cuenta (L004 de MSFT); aquí también el tope manda (L008), pero no se sabe si con menos niveles '
                 'se compra peor o mejor. Con 360 pasa lo contrario. Son 32 días y un solo camino de precios: una corrida por '
                 'valor y no se sabe cuánto es suerte.',
    'comprobacion': 'Los 180 tienen que dar lo mismo que la ganadora de H007 (3.227 USD, peor caída de 2,9 % y puntaje 0,818); si '
                    'no calza, la política está mal. Cuenta como mejora un N que supere ese puntaje y siga operando (12 compras '
                    'al año o más; con 32 días son 2). Mirar compras, máximo de OA y valor final: si el puntaje sube solo porque '
                    'baja la caída y el valor final baja, no es una mejora clara. Si el ganador queda en 20 o en 360, la '
                    'siguiente lo pasa otra vez.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': '20, 45, 90, 180 o 360 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 180,
              'rango': (20, 360), 'opciones': [20, 45, 90, 180, 360]},
        'a': {'regla': 'Siempre 1,5 USD', 'inicial': 1.5, 'rango': (1.5, 1.5)},
        'factor_b': {'regla': 'Siempre 0,75', 'inicial': 0.75, 'rango': (0.75, 0.75)},
        'perdida_max': {'regla': 'Siempre 550 USD', 'inicial': 550.0, 'rango': (550.0, 550.0)},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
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
