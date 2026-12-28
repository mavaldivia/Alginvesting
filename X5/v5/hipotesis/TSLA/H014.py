HIPOTESIS = {
    'id': 'H014',
    'activo': 'TSLA',
    'compara_con': 'H013',
    'cambio': 'Qué parte de abajo del rango visto ocupan los niveles (el 28, 30, 33, 36 o 39 % del rango, desde el mínimo), A (16, 18, 20 '
              'o 22 USD) y cuántos niveles hay (140, 180, 220 o 250), todas las combinaciones (80 combinaciones), con los niveles al '
              'azar como en H013. Cada combinación corre 15 semillas (1.200 corridas): las 15 semillas son las mismas de H013. Lo '
              'demás igual a la ganadora de H013: factor_B en 0,85, pérdida máxima en 100 USD, regenerados cada 24 horas.',
    'mecanismo': 'En H013 el tramo de un tercio fue el que más sirvió con niveles al azar: con el 25, 33 y 42 % el puntaje promedio fue 1,40, '
                 '2,17 y 0,33, un pico angosto que no se sabe si es real, porque con una sola grilla (H009, H012) se vio lo mismo. '
                 'El A de 18 USD también quedó en el medio (14, 18 y 24 USD dieron 0,98, 1,55 y 1,37), y N casi no movió el '
                 'promedio (1,20, 1,27, 1,29 y 1,43 con 140, 180, 220 y 250). Ejemplo con el rango visto entre 200 y 400 USD: '
                 'el tercio de abajo llega hasta unos 267 USD; con 28 % llega a 256 y con 39 % a 278. Ese pico puede estar en '
                 '30 o en 36 %, y el 2022 (las OA del primer día) pesa mucho. En H013 la confiabilidad del promedio de la '
                 'ganadora fue de solo 59 % con 15 semillas (el desvío entre semillas llegó a 1,94 en la de 250 niveles), así '
                 'que se afina la zona de las tres cosas con una grilla más fina y las mismas semillas. No se sabe cuánto de '
                 'cada diferencia es suerte del primer día.',
    'comprobacion': 'La combinación de 180 niveles, tramo de 33 % y A en 18 USD repite la ganadora de H013 (promedio de 2,85 por '
                    'semilla, valor final de 6.274 USD y peor caída de 79 % en promedio): tiene que dar lo mismo, porque las '
                    'semillas son las mismas. Cuenta como mejora una combinación con puntaje sobre 2,730 y 12 compras al año o '
                    'más. Mirar compras, máximo de OA, peor caída (pesa la mitad en el puntaje), el desvío entre semillas y el '
                    '2022 (-2.104 USD en H013). Si la ganadora queda en un borde (tramo de 28 o de 39 %, A de 16 o de 22, 140 '
                    'niveles) la siguiente lo pasa; si queda en 250 niveles, ahí se queda, es el tope.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': '140, 180, 220 o 250 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 180,
              'rango': (2, 250), 'opciones': [140, 180, 220, 250]},
        'a': {'regla': 'A de 16, 18, 20 o 22 USD', 'inicial': 18.0, 'rango': (16.0, 22.0), 'opciones': [16.0, 18.0, 20.0, 22.0]},
        'factor_b': {'regla': 'Siempre 0,85', 'inicial': 0.85, 'rango': (0.85, 0.85)},
        'perdida_max': {'regla': 'Siempre 100 USD', 'inicial': 100.0, 'rango': (100.0, 100.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Niveles al azar en el 28, 30, 33, 36 o 39 % de abajo del rango visto, desde el mínimo (la semilla fija el '
                       'sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 15, 'opciones': ['r28', 'r30', 'r33', 'r36', 'r39']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

FRACCION = {'r28': 0.28, 'r30': 0.30, 'r33': 1.0 / 3.0, 'r36': 0.36, 'r39': 0.39}


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    forma = niv.tramo(e.minimo, e.minimo + FRACCION[p.d] * (e.maximo - e.minimo))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles)
