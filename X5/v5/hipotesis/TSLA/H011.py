HIPOTESIS = {
    'id': 'H011',
    'activo': 'TSLA',
    'compara_con': 'H010',
    'cambio': 'A en 10, 14, 18, 24 y 32 USD (5 corridas). Lo demás igual a la ganadora de H010: factor_B en 0,85, pérdida máxima en '
              '100 USD, 180 niveles en el tercio de abajo del rango visto, regenerados cada 24 horas. La de 18 es la ganadora '
              'de H010 otra vez.',
    'mecanismo': 'El A de 18 USD salió de H005, cuando los niveles eran una grilla pareja y la pérdida máxima 200: ganó entre 12, '
                 '15, 18 y 24. Desde entonces los niveles pasaron al tercio de abajo del rango visto (H009) y la pérdida máxima '
                 'a 100 (H010), y A no se volvió a mover. Con el tercio las compras son pocas (217 en 5 años) y casi todas '
                 'cerca del mínimo visto, donde el rebote es más largo que en la grilla pareja. Ejemplo: con A en 18 y '
                 'factor_B en 0,85, el primer stop queda a 15,3 USD sobre la compra; si el rebote típico de esas compras es de '
                 '40 USD, un A de 32 deja pasar más de ese rebote antes de empezar a seguirlo y un A de 10 lo corta con 8,5 USD '
                 'de ganancia. Más A es menos compras (en H002 150 con A 12 contra 392 con A 3) y puede dejar el activo bajo '
                 'las 12 compras al año. No se sabe si el óptimo se movió: una sola corrida por valor y un solo camino de '
                 'precios.',
    'comprobacion': 'La de 18 tiene que dar lo mismo que la ganadora de H010 (5.998 USD, peor caída de 79,1 % y puntaje 2,693); si '
                    'no calza, la política está mal. Cuenta como mejora un A que supere ese puntaje y siga operando (12 '
                    'compras al año o más; la de H010 hace 44). Mirar compras, cierres por pérdida máxima y 2022 (-2.126 USD). '
                    'Si el ganador queda en 32 USD, la siguiente lo pasa otra vez; si queda en 10 USD, B = 8,5 USD y no hay '
                    'problema de solicitudes en MT5 (B sobre 0,25).',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Hasta 180 niveles distintos: con un tramo angosto dos niveles pueden caer en el mismo precio y queda '
                       'uno', 'inicial': 180, 'rango': (2, 180)},
        'a': {'regla': 'A de 10, 14, 18, 24 o 32 USD', 'inicial': 18.0, 'rango': (10.0, 32.0),
              'opciones': [10.0, 14.0, 18.0, 24.0, 32.0]},
        'factor_b': {'regla': 'Siempre 0,85', 'inicial': 0.85, 'rango': (0.85, 0.85)},
        'perdida_max': {'regla': 'Siempre 100 USD', 'inicial': 100.0, 'rango': (100.0, 100.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Todos los niveles en el tercio de abajo del rango visto, desde el mínimo',
              'azar': False, 'semilla': None},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    forma = niv.tramo(e.minimo, e.minimo + (e.maximo - e.minimo) / 3.0)
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles)
