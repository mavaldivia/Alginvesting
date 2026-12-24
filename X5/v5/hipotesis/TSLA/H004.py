HIPOTESIS = {
    'id': 'H004',
    'activo': 'TSLA',
    'compara_con': 'H003',
    'cambio': 'Los niveles se ponen solo cuando el rango visto (máximo menos mínimo) llega al 0, 10, 20, 35 o 50 % del precio '
              '(5 corridas); antes no hay niveles ni compras. Lo demás igual a la ganadora de H003: A en 24 USD, factor_B '
              'en 1,4, pérdida máxima en 200 USD, 180 niveles regenerados cada 24 horas. El 0 % es la ganadora de H003 '
              'otra vez.',
    'mecanismo': 'En las 27 combinaciones de H002 y H003 el 2022 pierde entre 1.459 y 1.753 USD, casi toda la caída, y A y '
                 'factor_B no lo mueven. En H002 la causa eran 7 OA compradas el 4 de enero de 2022 entre 389,5 y 390,4: la '
                 'grilla se arma con lo ya visto y ese día el rango era solo el 6 % del precio (377 a 401), así que los 180 '
                 'niveles quedaron a centavos uno del otro y cayeron todos juntos. Esa OA se cortó casi 10 meses después cerca '
                 'de 190. Con la regla nueva, el rango visto llega al 10 % el 5 de enero (precio 364), al 20 % el 10 de enero '
                 '(333), al 35 % el 24 de enero (288) y al 50 % el 23 de febrero (266). Se compra más abajo y con los niveles '
                 'más separados, pero también se pierde lo que habría subido en esos días. En la simulación la grilla parte '
                 'sin historia; en la cuenta real ya hay historia, así que esto mide cuánto del 2022 viene de ese arranque. '
                 'La ganadora de H003 (A 24 y factor_B 1,4) es un pico aislado: con A 24 y factor_B 0,7 o 1 el puntaje es '
                 '0,20 y 0,09, así que puede ser suerte de la grilla.',
    'comprobacion': 'El 0 % tiene que dar lo mismo que la ganadora de H003 (2.312 USD, peor caída de 56,9 % y puntaje '
                    '0,944); si no calza, la política está mal. Para cada umbral: compras, máximo de OA, cuándo parte la '
                    'primera compra y cómo sale 2022. Cuenta como mejora un umbral que supere el puntaje de H003. Si el '
                    '2022 no se mueve de unos -1.500 USD, el arranque no era la causa. Sin azar, cada umbral es una corrida y '
                    'no se sabe cuánto es suerte.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 24 USD', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'factor_b': {'regla': 'Siempre 1,4', 'inicial': 1.4, 'rango': (1.4, 1.4)},
        'perdida_max': {'regla': 'Siempre 200 USD', 'inicial': 200.0, 'rango': (200.0, 200.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Sin niveles hasta que el rango visto sea el 0, 10, 20, 35 o 50 % del precio; después, grilla '
                       'equidistante entre el mínimo y el máximo vistos',
              'azar': False, 'semilla': None,
              'opciones': ['rango_0', 'rango_10', 'rango_20', 'rango_35', 'rango_50']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = {'rango_0': 0.0, 'rango_10': 0.10, 'rango_20': 0.20, 'rango_35': 0.35, 'rango_50': 0.50}


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Con el rango visto bajo el umbral no se pone ningún nivel; el reloj sigue esperando.
    if (e.maximo - e.minimo) / e.precio < UMBRAL[p.d]:
        return None
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles)
