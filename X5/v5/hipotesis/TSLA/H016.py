HIPOTESIS = {
    'id': 'H016',
    'activo': 'TSLA',
    'compara_con': 'H015',
    'cambio': 'Nivel de riesgo en 14 en vez de 0, o sea un tope de OA de 0,99 en vez de 0,5 veces la cuenta, y la pérdida máxima en 100, 130, '
              '170 y 220 USD, A en 18 y 20 USD y 180 o 250 niveles, todas las combinaciones (16 combinaciones). Los niveles son los '
              'de la ganadora de H014: al azar en el tercio de abajo del rango visto. Cada combinación corre 34 semillas (544 '
              'corridas). Lo demás igual: factor_B en 0,85, regenerados cada 24 horas.',
    'mecanismo': 'En TSLA el nivel de riesgo siempre fue 0, el de la demo. El tope de OA es nivel x cuenta / pérdida máxima: con la cuenta en '
                 '3.000 USD y pérdida máxima de 100 USD, con nivel 0 es floor(0,5 x 3.000 / 100) = 15 OA y con nivel 14 es '
                 'floor(0,99 x 3.000 / 100) = 29. Con nivel 14 y pérdida máxima de 200 USD el tope vuelve a 14, parecido al de '
                 'nivel 0 con 100 USD (15): si 200 con nivel 14 le gana a 100 con nivel 0, lo que mueve es la pérdida máxima sola '
                 'y no el tope. La ganadora de H015 llega a 25 OA a la vez con tope teórico de 30 cuando la cuenta está en 6.000 '
                 'USD, así que el tope puede estar apretando, y la pérdida máxima de 80, 100 y 130 USD da 3.750, 5.649 y 4.566 USD '
                 'con peor caída de 88, 76 y 82 %. El 2022 (-2.073 USD con 100 USD) viene de las OA que se compran el primer día: '
                 'con más tope entran más OA al principio, así que podría empeorar. El nivel 14 es el techo de la plata real, '
                 'así que lo que salga aquí sirve. No se sabe si el puntaje sube; con 34 semillas se ve cuánto es suerte (en H015 '
                 'la confiabilidad fue de 66 % con 25).',
    'comprobacion': 'La combinación de pérdida máxima en 100 USD, A en 20 USD y 180 niveles con nivel 14 se compara contra la de H015 con '
                    'nivel 0 (promedio de 2,843 por semilla con 25 semillas, 6.218 USD y peor caída de 73,5 %), con las mismas 25 '
                    'primeras semillas. Cuenta como mejora una combinación con puntaje sobre 2,850 (la mejor de TSLA) y 12 compras '
                    'al año o más. Mirar máximo de OA (si sigue en 25, el tope no era lo que limitaba), compras, peor caída (pesa la '
                    'mitad en el puntaje), el 2022 y el desvío entre semillas. Si la ganadora queda en un borde (pérdida máxima de '
                    '100 o de 220, A de 18 o de 20, 250 niveles) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '180 o 250 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 180, 'rango': (2, 250),
              'opciones': [180, 250]},
        'a': {'regla': 'A de 18 o 20 USD', 'inicial': 20.0, 'rango': (18.0, 20.0), 'opciones': [18.0, 20.0]},
        'factor_b': {'regla': 'Siempre 0,85', 'inicial': 0.85, 'rango': (0.85, 0.85)},
        'perdida_max': {'regla': 'Pérdida máxima de 100, 130, 170 o 220 USD', 'inicial': 100.0, 'rango': (100.0, 220.0),
                        'opciones': [100.0, 130.0, 170.0, 220.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Niveles al azar en el tercio de abajo del rango visto, desde el mínimo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 34},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    forma = niv.tramo(e.minimo, e.minimo + (e.maximo - e.minimo) / 3.0)
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles)
