HIPOTESIS = {
    'id': 'H009',
    'activo': 'MSFT',
    'compara_con': 'H008',
    'cambio': 'factor_B en 0,2, 0,35, 0,5, 0,75 y 1 (5 corridas). Lo demás igual a la ganadora de H008: A en 6 USD, 6 niveles en '
              'grilla pareja, pérdida máxima en 270 USD, regenerados cada 24 horas. La de 0,5 es la ganadora de H008 otra vez.',
    'mecanismo': 'En MSFT factor_B siempre fue 0,5: con A en 6 USD, B es 3 USD. Con 6 niveles hay 15 compras al año y las '
                 'ganancias por año son chicas (7, 217, 43, 42 y 111 USD), así que cada cierre pesa. B es cuánto tiene que '
                 'subir el precio sobre la compra para que el stop pase a seguirlo. Ejemplo: con A en 6 y factor_B en 0,2, B '
                 'es 1,2 USD: el stop se mueve apenas el precio sube 1,2 USD y cierra con poca ganancia, pero cierra casi '
                 'siempre; con factor_B en 1, B es 6 USD y el primer stop queda justo en el precio de compra, y el que no '
                 'llega a subir 6 USD sigue abierto hasta que se corta por pérdida máxima (270 USD). Con 0,2 se espera más '
                 'compras cerradas y menos plata por cada una; con 1, menos cierres y más plata cuando salen. No se sabe cuál '
                 'pesa más en MSFT. Una sola corrida por valor, 15 compras al año y un solo camino de precios.',
    'comprobacion': 'La de 0,5 tiene que dar lo mismo que la ganadora de H008 (3.420 USD, peor caída de 6,7 % y puntaje 0,843); '
                    'si no calza, la política está mal. Cuenta como mejora un factor_B que supere ese puntaje y siga '
                    'operando (12 compras al año o más; la de H008 hace 15, así que cualquiera que baje las compras corre el '
                    'riesgo de quedar sin operar). Mirar compras al año, valor final y peor caída. Si el ganador queda en 1, '
                    'ahí se queda: no se pasa el borde. Si queda en 0,2, B = 1,2 USD y está sobre el mínimo de 0,25.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 6 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 6, 'rango': (6, 15)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'factor_B de 0,2, 0,35, 0,5, 0,75 o 1', 'inicial': 0.5, 'rango': (0.2, 1.0),
                     'opciones': [0.2, 0.35, 0.5, 0.75, 1.0]},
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
