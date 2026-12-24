HIPOTESIS = {
    'id': 'H004',
    'activo': 'AMZN',
    'compara_con': 'H003',
    'cambio': 'Pérdida máxima en 500, 800 y 1.200 USD cruzada con esperar a que el rango visto llegue al 0, 20 o 50 % del '
              'precio antes de poner niveles (9 corridas). Lo demás igual a H003: A en 3, factor_B en 0,5, 180 niveles '
              'regenerados cada 24 horas. La de 500 con 0 % es la ganadora de H003 otra vez.',
    'mecanismo': 'En H003 el puntaje subió con cada pérdida máxima (de 0,16 con 200 a 0,29 con 500) y 500 es lo más alto que '
                 'se probó, así que se pasa el borde con 800 y 1.200. Pero cada paso rinde menos (0,248, 0,263, 0,285) y '
                 'baja el valor final de 5.880 a 3.784 USD: la pérdida máxima actúa como un tope de OA (con 500 caben 5 '
                 'con 3.000 USD) y no cortando posiciones. El 2022 sigue negativo con cualquier valor (de -1.028 a -429 USD). '
                 'Ese año parte con 5 OA compradas el 4 de enero cerca de 169, cuando el rango visto era el 2,4 % del '
                 'precio, y el tope las deja abiertas hasta que el precio vuelve. Esperar a que el rango sea mayor ataca lo '
                 'mismo por otro lado: con la regla nueva el rango llega al 20 % el 24 de enero (precio 142) y al 50 % el 6 '
                 'de mayo (114). Se cruzan porque las dos limitan cuánto se compra en el arranque: si se reemplazan, la '
                 'espera debería dejar de sumar con la pérdida máxima alta. En la simulación la grilla parte sin historia; en la '
                 'cuenta real ya hay historia. No se sabe cuánto es suerte de cada combinación.',
    'comprobacion': 'La de 500 con 0 % tiene que dar lo mismo que la ganadora de H003 (3.784 USD, peor caída de 14,7 % y '
                    'puntaje 0,285). Cuenta como mejora una combinación que supere ese puntaje. Mirar compras, máximo de OA '
                    'y cómo sale 2022. Si el ganador queda en 1.200 USD, la siguiente lo pasa otra vez. Sin azar, cada '
                    'combinación es una corrida.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 500, 800 o 1.200 USD', 'inicial': 500.0,
                        'rango': (500.0, 1200.0), 'opciones': [500.0, 800.0, 1200.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Sin niveles hasta que el rango visto sea el 0, 20 o 50 % del precio; después, grilla equidistante '
                       'entre el mínimo y el máximo vistos',
              'azar': False, 'semilla': None, 'opciones': ['rango_0', 'rango_20', 'rango_50']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = {'rango_0': 0.0, 'rango_20': 0.20, 'rango_50': 0.50}


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Con el rango visto bajo el umbral no se pone ningún nivel; el reloj sigue esperando.
    if (e.maximo - e.minimo) / e.precio < UMBRAL[p.d]:
        return None
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles)
