HIPOTESIS = {
    'id': 'H008',
    'activo': 'MSFT',
    'compara_con': 'H004',
    'cambio': 'A en 2, 3, 4,5, 6 y 9 USD (5 corridas). Lo demás igual a la ganadora de H004: 6 niveles en grilla pareja, factor_B '
              'en 0,5, pérdida máxima en 270 USD, regenerados cada 24 horas. La de 3 es la ganadora de H004 otra vez.',
    'mecanismo': 'En MSFT A siempre fue 3 USD con 6 niveles. Con 2 niveles, en H005, un A de 6 dio la mejor de MSFT (0,825 contra '
                 '0,784), pero opera solo unas 40 compras en 4,5 años y no cuenta como mejora. Con 6 niveles hay 30 compras al '
                 'año: sobre el mínimo de 12, y todavía no se probó otro A. Ejemplo con la ganadora de H004: 166 cierres por '
                 'trailing stop que suman +569 USD, unos 3,4 cada uno. Con A en 6 cada cierre que llegue a su trailing deja '
                 'cerca de 6,5 USD, el doble, pero el precio tiene que subir el doble antes de que el stop se mueva y las '
                 'compras bajan (en AMZN, de 138 con A en 3 a 45 con A en 12). Lo que se mira es si el doble por cierre '
                 'compensa las compras que se pierden y si la caída sigue baja (11,1 %). No se sabe dónde se corta: con A en 9 '
                 'puede que queden menos de 12 compras al año y la hipótesis quede sin operar. Una sola corrida por valor.',
    'comprobacion': 'La de 3 tiene que dar lo mismo que la ganadora de H004 (3.439 USD, peor caída de 11,1 % y puntaje 0,784); '
                    'si no calza, la política está mal. Cuenta como mejora un A que supere ese puntaje y opere 12 compras al '
                    'año o más. Mirar compras al año, valor final, peor caída y máximo de OA. Si el ganador queda en 9 USD, la '
                    'siguiente lo pasa otra vez; si queda en 2 USD, no hay mucho más para bajar (B = 1 USD, el piso de A es '
                    '1,58).',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 6 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 6, 'rango': (6, 15)},
        'a': {'regla': 'A de 2, 3, 4,5, 6 o 9 USD', 'inicial': 3.0, 'rango': (2.0, 9.0),
              'opciones': [2.0, 3.0, 4.5, 6.0, 9.0]},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 270 USD', 'inicial': 270.0, 'rango': (270.0, 270.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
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
