HIPOTESIS = {
    'id': 'H024',
    'activo': 'TSLA',
    'compara_con': 'H022',
    'cambio': 'Se vuelve a mover cuánto del rango visto de abajo ocupan los niveles, que se fijó en un tercio antes de la espera: el tramo de abajo '
              'pasa a ser el 20, 25, 33, 40 o 50 % del rango visto. Se cruza con A en 20 o 25 USD y factor_B en 0,7, 0,85 o 1 (30 combinaciones). '
              'Lo demás es la ganadora de H022: espera de 100 % antes de poner niveles, nivel de riesgo 5, pérdida máxima de 85 USD con el precio '
              'en la mitad de abajo del rango visto y 250 USD fuera, Δ de 24 horas y 180 niveles al azar. Cada combinación corre 20 semillas '
              '(600 corridas).',
    'mecanismo': 'En H014 el tramo de 28, 30, 33, 36 y 39 % del rango dio -0,35, -0,42, 2,51, 1,44 y 2,06, y se dejó el tercio. La lectura de entonces '
                 'fue que parecía un efecto del primer día de 2022 (las OA compradas el 4 de enero) y no un óptimo real. Desde H020 los niveles '
                 'parten con la espera de 100 % (la primera actualización es el 2022-11-08) y ese primer día ya no está, pero el tramo '
                 'nunca se volvió a mirar. Ejemplo con el precio del 2023-06-01 (201,4 USD, mínimo visto de 101,2 y máximo de 403,1): el tercio de '
                 'abajo va de 101,2 a 201,8 USD; con 25 % va de 101,2 a 151,7 y con 50 % de 101,2 a 202,2. Con A en 20 USD los niveles a menos '
                 'de 20 USD del precio se descartan, así que con el tercio una quinta parte de ese tramo (181,4 a 201,4 USD) queda fuera '
                 'en ese momento. Un tramo más angosto junta más niveles lejos del precio (compra solo en caídas grandes) y uno más ancho '
                 'reparte más niveles cerca. No se sabe cuál rinde más con la espera. En H022 con nivel 5 la mejor llegó a 6,007 y tiene que '
                 'ser la misma combinación del tercio.',
    'comprobacion': 'La combinación de tramo de 33 %, A en 20 USD, factor_B en 0,85 y 85 USD adentro es la ganadora de H022 otra vez (6,007; 11.708 USD, '
                    'peor caída de 37,9 %; el promedio por semilla fue 6,080 con 45 semillas): tiene que dar parecido con 20 semillas. Cuenta como '
                    'mejora una combinación con puntaje sobre 6,207 (la mejor de TSLA, con nivel 8) y 12 compras al año o más; con nivel 5 una '
                    'sobre 6,007 ya es mejor que H022. Mirar el promedio por tramo: si sube hacia un lado, el tramo no era un óptimo de '
                    'primer día; si queda igual, el tercio da lo mismo. Mirar la peor caída (pesa la mitad en el puntaje), el máximo de OA y el '
                    'resultado por año (2022 en -682 USD en H022). Si la ganadora queda en un borde (tramo de 20 o de 50 %, A de 20 o de 25, factor_B de '
                    '0,7 o de 1) la siguiente lo pasa; factor_B de 1 es el tope.',
    'nivel_riesgo': 5,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 180, 'rango': (2, 250)},
        'a': {'regla': 'A de 20 o 25 USD', 'inicial': 20.0, 'rango': (20.0, 25.0), 'opciones': [20.0, 25.0]},
        'factor_b': {'regla': 'factor_B de 0,7, 0,85 o 1 (el tope de factor_B)', 'inicial': 0.85, 'rango': (0.7, 1.0), 'opciones': [0.7, 0.85, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima de 250 USD fuera de la mitad de abajo del rango visto; dentro vale 85 USD',
                        'inicial': 250.0, 'rango': (85.0, 250.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Tramo de abajo: "t33" es poner los niveles al azar en el tercio de abajo del rango visto (33 % de su tamaño), con espera '
                       'de 100 % antes de poner niveles (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 20, 'opciones': ['t20', 't25', 't33', 't40', 't50']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ZONA = 0.50
ESPERA = 1.0
PM_ZONA = 85.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de abajo del rango visto (posición hasta 0,50).
    if pos is not None and pos <= ZONA:
        pm = PM_ZONA
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    tramo = int(p.d[1:]) / 100
    forma = niv.tramo(e.minimo, e.minimo + (e.maximo - e.minimo) * tramo)
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles, perdida_max=pm)
