HIPOTESIS = {
    'id': 'H015',
    'activo': 'TSLA',
    'compara_con': 'H014',
    'cambio': 'factor_B en 0,5, 0,7, 0,85 y 1, pérdida máxima en 80, 100 y 130 USD y A en 18 y 20 USD, todas las combinaciones (24 '
              'combinaciones). Los niveles son los de la ganadora de H014: 180 al azar en el tercio de abajo del rango visto. Cada '
              'combinación corre 25 semillas (600 corridas). Lo demás igual: regenerados cada 24 horas.',
    'mecanismo': 'En TSLA factor_B de 0,85 se eligió en H005 entre 0,7, 0,85 y 1, con la grilla pareja de 180 niveles y una sola corrida '
                 'por valor: nunca se probó bajo 0,7 ni con la forma de hoy. La pérdida máxima de 100 USD se eligió en '
                 'H010 con otra forma y una sola corrida por valor. Con 25 OA a la vez y 6.000 USD en la cuenta, el tope de OA '
                 '(0,5 x cuenta / pérdida máxima) es 30 con 100 USD, 37 con 80 y 23 con 130, así que el tope pesa. Ejemplo con A '
                 'de 18 USD: con factor_B de 0,85, B es 15,3 USD y el primer stop queda en el precio de compra más 2,7; con 0,5, B '
                 'es 9 y el primer stop queda 9 USD sobre la compra, y el trailing sigue al precio más de cerca. Con 1, el stop '
                 'queda en el precio de compra; con 0,7, B es 12,6 y el stop queda 5,4 sobre la compra. En H013 y H014 la confiabilidad del promedio de la ganadora fue '
                 'de 58 % con 15 semillas (el desvío entre semillas llegó a 1,9 en alguna combinación), así que se suben las '
                 'semillas a 25. El tramo del tercio y N se dejan fijos: H014 los afinó y casi no movieron. No se sabe cuánto '
                 'pesa el 2022 (-2.104 USD, las OA del 4 de enero) en cada combinación.',
    'comprobacion': 'La combinación de factor_B en 0,85, pérdida máxima en 100 USD y A en 18 USD con 180 niveles es la de H013 y H014 '
                    '(promedio de 2,85 por semilla con 15 semillas en H013, valor final de 6.274 USD y peor caída de 79 %): tiene '
                    'que quedar cerca, con las mismas 15 primeras semillas. Cuenta como mejora una combinación con puntaje sobre '
                    '2,850 y 12 compras al año o más. Mirar compras, máximo de OA, peor caída (pesa la mitad en el puntaje), el '
                    'desvío entre semillas y el 2022. Si la ganadora queda en un borde (factor_B de 0,5, pérdida máxima de 80 o '
                    'de 130, A de 20) la siguiente lo pasa; factor_B de 1 es el tope.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 180, 'rango': (2, 250)},
        'a': {'regla': 'A de 18 o 20 USD', 'inicial': 18.0, 'rango': (18.0, 20.0), 'opciones': [18.0, 20.0]},
        'factor_b': {'regla': 'factor_B de 0,5, 0,7, 0,85 o 1 (el tope de factor_B)', 'inicial': 0.85, 'rango': (0.5, 1.0),
                     'opciones': [0.5, 0.7, 0.85, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima de 80, 100 o 130 USD', 'inicial': 100.0, 'rango': (80.0, 130.0),
                        'opciones': [80.0, 100.0, 130.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Niveles al azar en el tercio de abajo del rango visto, desde el mínimo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 25},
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
