HIPOTESIS = {
    'id': 'H011',
    'activo': 'GOOGL',
    'compara_con': 'H010',
    'cambio': 'Pérdida máxima en 35, 45, 55, 70 y 85 USD (5 corridas). Lo demás igual a la ganadora de H010: A en 3 USD, factor_B en '
              '0,5, 180 niveles con el 80 % en la banda del 10 % bajo el precio y el otro 20 % parejo en todo el rango, '
              'regenerados cada 7 días. La de 70 es la ganadora de H010 otra vez.',
    'mecanismo': 'En H010 el puntaje subió en cada paso de bajar la pérdida máxima (230, 170, 130, 100 y 70 USD: 1,124, 1,287, '
                 '1,425, 1,712 y 1,998) y el ganador quedó en el valor más bajo que se probó. Con 70 USD hay 4.253 compras, '
                 'hasta 149 OA a la vez, 12.614 USD y peor caída de 64,9 %. Ejemplo: con la cuenta en 12.000 USD el tope de OA '
                 '(0,85 x cuenta / pérdida máxima) es de unas 146 con 70 USD y unas 290 con 35 USD, así que cada paso a la '
                 'mitad duplica las OA que caben y las compras. Lo que se gana es más valor final; lo que se arriesga es la '
                 'caída: en AMZN, con la misma forma, 70 USD rompió el puntaje (-1,610) mientras 100 USD fue el óptimo, y eso '
                 'es un aviso de que el borde puede estar cerca, aunque GOOGL y AMZN son activos distintos. Además 290 OA a la '
                 'vez no se sabe si caben en el límite de órdenes de una cuenta real (`[X5V5-F18]`). No se sabe cuánto es '
                 'suerte: una sola corrida por valor y un solo camino de precios.',
    'comprobacion': 'La de 70 tiene que dar lo mismo que la ganadora de H010 (12.614 USD, peor caída de 64,9 % y puntaje 1,998); si '
                    'no calza, la política está mal. Cuenta como mejora un valor que supere ese puntaje y siga operando (12 '
                    'compras al año o más). Mirar máximo de OA, compras, peor caída y 2022 (-1.271 USD). Si el ganador queda '
                    'en 35 USD, la siguiente lo pasa otra vez; si queda en 70 o en 55, el óptimo está adentro.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Hasta 180 niveles distintos: con una banda angosta dos niveles pueden caer en el mismo precio y queda '
                       'uno', 'inicial': 180, 'rango': (2, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 35, 45, 55, 70 o 85 USD', 'inicial': 70.0, 'rango': (35.0, 85.0),
                        'opciones': [35.0, 45.0, 55.0, 70.0, 85.0]},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'El 80 % de los niveles en la banda del 10 % bajo el precio y el 20 % parejo en todo el rango',
              'azar': False, 'semilla': None},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = 0.10


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((0.8, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (0.2, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles)
