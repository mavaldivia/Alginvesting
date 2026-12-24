HIPOTESIS = {
    'id': 'H005',
    'activo': 'AMZN',
    'compara_con': 'H004',
    'cambio': 'Pérdida máxima en 1.200, 1.800 y 2.700 USD cruzada con esperar a que el rango visto llegue al 50, 65 o 80 % '
              'del precio antes de poner niveles (9 corridas). Lo demás igual a H004: A en 3, factor_B en 0,5, 180 niveles '
              'regenerados cada 24 horas. La de 1.200 con 50 % es la ganadora de H004 otra vez.',
    'mecanismo': 'En H004 la ganadora quedó en el borde de las dos familias: pérdida máxima de 1.200 (lo más alto probado, de '
                 '500 a 1.200) y espera del 50 % (lo más alto, de 0 a 50). Con las dos subiendo el puntaje sube (0,285 con '
                 '500 y sin espera, 0,474 con 1.200 y 50 %) y la peor caída baja de 14,7 % a 4,3 %, a costa de valor final '
                 '(de 3.784 a 3.482 USD). La pérdida máxima actúa como tope de OA (0,85 x cuenta / pérdida máxima) y no '
                 'cortando posiciones; la espera atrasa la primera compra hasta que el rango visto sea ese porcentaje del '
                 'precio: el 50 % llega el 6 de mayo de 2022 (precio 114), el 65 % el 12 de mayo (103) y el 80 % el 2 de '
                 'noviembre (95). Con el 2022 en -39 USD con 1.200 y 50 %, ya queda poco que atacar ahí. Lo que no se sabe es '
                 'dónde se acaba: más espera o más tope deja menos compras (138 ahora) y puede que se pierdan las que daban '
                 'la ganancia de 2023 y 2026. En la simulación la grilla parte sin historia; en la cuenta real ya hay '
                 'historia. Una sola corrida por combinación.',
    'comprobacion': 'La de 1.200 con 50 % tiene que dar lo mismo que la ganadora de H004 (3.482 USD, peor caída de 4,3 % y '
                    'puntaje 0,474). Cuenta como mejora una combinación que supere ese puntaje. Si el ganador queda en '
                    '2.700 USD o en 80 %, la siguiente lo pasa otra vez. Mirar compras y cuándo parte la primera compra. Sin '
                    'azar, cada combinación es una corrida y no se sabe cuánto es suerte.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 1.200, 1.800 o 2.700 USD', 'inicial': 1200.0,
                        'rango': (1200.0, 2700.0), 'opciones': [1200.0, 1800.0, 2700.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Sin niveles hasta que el rango visto sea el 50, 65 u 80 % del precio; después, grilla equidistante '
                       'entre el mínimo y el máximo vistos',
              'azar': False, 'semilla': None, 'opciones': ['rango_50', 'rango_65', 'rango_80']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = {'rango_50': 0.50, 'rango_65': 0.65, 'rango_80': 0.80}


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Con el rango visto bajo el umbral no se pone ningún nivel; el reloj sigue esperando.
    if (e.maximo - e.minimo) / e.precio < UMBRAL[p.d]:
        return None
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles)
