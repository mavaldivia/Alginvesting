HIPOTESIS = {
    'id': 'H010',
    'activo': 'TSLA',
    'compara_con': 'H009',
    'cambio': 'Pérdida máxima en 70, 100, 140, 200 o 300 USD (5 corridas). Lo demás igual a la ganadora de H009: A en 18 USD, '
              'factor_B en 0,85, 180 niveles en el tercio de abajo del rango visto, regenerados cada 24 horas. La de 200 es la '
              'ganadora de H009 otra vez.',
    'mecanismo': 'En H009 el 2022 queda en -1.580 USD en todas las formas: 7 OA compradas el 4 de enero de 2022 entre 389,5 y '
                 '390,4 se cortaron en noviembre cerca de 190, cada una con -200 USD (-1.406 USD en total). Con una pérdida '
                 'máxima de 100 USD el corte habría sido cerca de 290 y esas 7 OA habrían perdido 700 USD, no 1.400. El '
                 'costo está en el tope de OA (0,85 x 3.000 / pérdida máxima): con 200 USD caben 12 OA y con 100 USD caben 25, '
                 'así que a la vez hay más posiciones abiertas bajo el mismo caso. En H001, con la grilla pareja, bajar de 200 '
                 'a 75 USD empeoró los cinco valores probados porque cortaba posiciones que después se recuperaban. Con el '
                 'tercio de abajo hay pocas compras (135 en 5 años) y casi todas cerca del mínimo visto, donde el rebote es '
                 'más probable, así que puede que ahora el corte temprano sí compense. No se sabe: una corrida por valor y un '
                 'solo camino de precios.',
    'comprobacion': 'La de 200 tiene que dar lo mismo que la ganadora de H009 (5.723 USD, peor caída de 67,7 % y puntaje '
                    '3,710); si no calza, la política está mal. Cuenta como mejora un valor que supere ese puntaje y siga '
                    'operando (12 compras al año o más). Mirar cierres por pérdida máxima, compras, máximo de OA y 2022 '
                    '(-1.580 USD en H009). Si sube más el valor final comprando más, mirar si la caída acompaña. Si el ganador '
                    'queda en 70 o en 300 USD, la siguiente lo pasa otra vez.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Hasta 180 niveles distintos: con un tramo angosto dos niveles pueden caer en el mismo precio y queda '
                       'uno', 'inicial': 180, 'rango': (2, 180)},
        'a': {'regla': 'Siempre 18 USD', 'inicial': 18.0, 'rango': (18.0, 18.0)},
        'factor_b': {'regla': 'Siempre 0,85', 'inicial': 0.85, 'rango': (0.85, 0.85)},
        'perdida_max': {'regla': 'En 70, 100, 140, 200 o 300 USD', 'inicial': 200.0, 'rango': (70.0, 300.0),
                        'opciones': [70.0, 100.0, 140.0, 200.0, 300.0]},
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
