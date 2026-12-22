HIPOTESIS = {
    'id': 'H003',
    'activo': 'ETHUSD',
    'compara_con': 'H001',
    'cambio': 'factor_B en 0,2, 0,3, 0,4, 0,5, 0,6 y 0,7 (6 corridas); lo demás igual a la mejor de H001: grilla de 180 '
              'niveles regenerada cada 24 horas, A en 6 USD y pérdida máxima en 200 USD. La de 0,5 es la ganadora de H001 '
              'otra vez.',
    'mecanismo': 'En H002 una pérdida máxima menor empeoró todo (con 100 USD el valor final cae de 1.014 a 153 USD), y la '
                 'de 200 ya es el tope de la ficha. Quedan los cierres por trailing stop, que en H000 son 761 y dan 3 USD '
                 'cada uno, frente a 200 USD por cada corte. El stop se activa cuando la OA gana A y queda a B = factor_B x A '
                 'del precio. Con A de 6: factor_B de 0,5 deja el stop a 3 USD del precio, así que al activarse ya asegura 3 '
                 'USD; con 0,2 queda a 1,2 USD y asegura 4,8, pero cualquier retroceso chico lo saca; con 0,7 queda a 4,2 y '
                 'asegura 1,8, pero aguanta más y puede seguir subiendo. Con un stop más suelto cada ganancia podría ser '
                 'mayor; con uno más apretado se cierran más, pero chicas. No se sabe cuál pesa más en ETHUSD, por eso se '
                 'prueban seis valores.',
    'comprobacion': 'La de 0,5 tiene que dar lo mismo que la ganadora de H001 (1.014 USD y peor caída de 68,7 %); si no '
                    'calza, la política está mal. Para cada valor, cuántos cierres por trailing stop hay y cuánto da cada '
                    'uno. Cuenta como mejora un factor_B que suba el puntaje contra H001 (-0,809). No hay azar: cada valor '
                    'es una corrida y no se sabe cuánto de la diferencia es suerte de la grilla.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'factor_B de 0,2, 0,3, 0,4, 0,5, 0,6 o 0,7', 'inicial': 0.5, 'rango': (0.2, 0.7),
                     'opciones': [0.2, 0.3, 0.4, 0.5, 0.6, 0.7]},
        'perdida_max': {'regla': 'Siempre 200 USD', 'inicial': 200.0, 'rango': (200.0, 200.0)},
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
