HIPOTESIS = {
    'id': 'H013',
    'activo': 'TSLA',
    'compara_con': 'H012',
    'cambio': 'Cuántos niveles (140, 180, 220 o 250), qué parte de abajo del rango visto ocupan (el 25, 33 o 42 % del rango, desde '
              'el mínimo) y A (14, 18 o 24 USD), todas las combinaciones (36 combinaciones). Los niveles se sortean al azar dentro '
              'de ese tramo y cada combinación corre 15 semillas (540 corridas). Lo demás igual a la ganadora de H012: '
              'factor_B en 0,85, pérdida máxima en 100 USD, regenerados cada 24 horas.',
    'mecanismo': 'En H012 más niveles subió el puntaje en todo el tramo probado (0,90, 1,04, 0,87, 2,18 y 2,69 con 12, 24, 45, 90 y '
                 '180) y la ganadora quedó en el borde. N ya no puede pasar de 250, así que lo que queda es acercarse a ese '
                 'tope. Ejemplo: con el rango visto entre 200 y 400 USD, el tercio de abajo mide unos 67 USD; 180 niveles quedan '
                 'a 0,37 USD uno del otro y 250 a 0,27. Más niveles dan más compras, pero N es también el tope de OA (llegó a '
                 '26) y cada OA más es una caída más grande (79,1 % con 180). En H009 y H011 el tramo de un tercio y el A de 18 '
                 'salieron como óptimos con 180 niveles repartidos parejos, una sola corrida por valor, y el pico de A era '
                 'angosto (14 daba 1,74, 18 daba 2,69, 24 daba 2,31). Con más niveles el tramo y el A pueden moverse, por eso '
                 'se cruzan las tres cosas. Con los niveles al azar y 15 semillas por combinación se ve cuánto de cada puntaje '
                 'es de la grilla y cuánto es real. No se sabe cuánto de lo que dio H012 es suerte de esa grilla.',
    'comprobacion': 'El control es la combinación de 180 niveles, tramo de 33 % y A en 18: en H012, con niveles parejos, dio 5.998 USD, '
                    'peor caída de 79,1 % y puntaje 2,693. Con azar debería quedar cerca; si el promedio por semilla cae a menos '
                    'de la mitad, el valor de H012 era de esa grilla. Cuenta como mejora una combinación con puntaje sobre 2,693 '
                    'y 12 compras al año o más. Mirar compras, máximo de OA, peor caída (pesa la mitad en el puntaje) y el 2022 '
                    '(-2.126 USD en H012). Si la ganadora queda en un borde (tramo de 25 o de 42 %, A de 14 o de 24) la siguiente '
                    'lo pasa; si queda en 250 niveles, ahí se queda, es el tope.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': '140, 180, 220 o 250 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 180,
              'rango': (2, 250), 'opciones': [140, 180, 220, 250]},
        'a': {'regla': 'A de 14, 18 o 24 USD', 'inicial': 18.0, 'rango': (14.0, 24.0), 'opciones': [14.0, 18.0, 24.0]},
        'factor_b': {'regla': 'Siempre 0,85', 'inicial': 0.85, 'rango': (0.85, 0.85)},
        'perdida_max': {'regla': 'Siempre 100 USD', 'inicial': 100.0, 'rango': (100.0, 100.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Niveles al azar en el 25, 33 o 42 % de abajo del rango visto, desde el mínimo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 15, 'opciones': ['r25', 'r33', 'r42']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

FRACCION = {'r25': 0.25, 'r33': 1.0 / 3.0, 'r42': 0.42}


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    forma = niv.tramo(e.minimo, e.minimo + FRACCION[p.d] * (e.maximo - e.minimo))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles)
