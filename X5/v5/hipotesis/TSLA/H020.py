HIPOTESIS = {
    'id': 'H020',
    'activo': 'TSLA',
    'compara_con': 'H018',
    'cambio': 'Los niveles no se ponen desde el primer día: se espera a que el rango visto (máximo menos mínimo) llegue al 0, 20, 35, 60, 80 o 100 % del '
              'precio. Se cruza con la pérdida máxima de dentro de la zona de abajo (85 o 95 USD) y la de fuera (170 o 250 USD), todas las '
              'combinaciones (24 combinaciones). Lo demás es la ganadora de H018: zona de abajo de 50 % del rango, nivel de riesgo 0, A en '
              '20 USD, factor_B en 0,85, Δ de 24 horas y 180 niveles al azar en el tercio de abajo del rango visto. Cada combinación '
              'corre 24 semillas (576 corridas).',
    'mecanismo': 'En TSLA la pérdida de 2022 son los cierres por pérdida máxima: en la corrida de H018 hay 25, de 95 USD cada uno (-2.381 USD en total), '
                 'en tres tandas. Cinco OA compradas el 2022-01-04 entre 384,4 y 384,6 USD se cortaron el 2022-01-24 con el precio en 288,8; '
                 'cuatro compradas el 2022-01-21 a 327 USD se cortaron el 2022-02-24 con el precio en 231,7; y 16 compradas el 2022-09-26 y '
                 '29 entre 266 y 271 USD se cortaron en noviembre con el precio entre 171 y 176. Con los datos de TSLA el rango visto llega al '
                 '20 % del precio el 2022-01-10 (precio 332,7), al 35 % el 2022-01-24 (297,3), al 60 % el 2022-02-24 (240,0), al 80 % el '
                 '2022-05-20 (222,2) y al 100 % el 2022-10-24 (204,4). Esperar 20 % evita la primera tanda, 35 y 60 % las dos de enero y '
                 'febrero, 80 % también, y solo 100 % evita además la de septiembre. En L007 esperar 10 a 50 % empeoraba el puntaje, pero '
                 'era con otra configuración (sin la zona de pérdida máxima). No se sabe si lo que se evita en 2022 se pierde en lo que sube después. '
                 'Con espera de 0 % es la ganadora de H018 si la zona y la pérdida máxima son las de ella (95 y 250 USD).',
    'comprobacion': 'La combinación de espera de 0 %, 95 USD dentro de la zona y 250 USD fuera es la ganadora de H018 otra vez (promedio de 3,417 por '
                    'semilla con 24 semillas, 7.211 USD, peor caída de 68,5 %, puntaje 3,315): tiene que dar lo mismo con las mismas '
                    'semillas. Cuenta como mejora una combinación con puntaje sobre 3,315 y 12 compras al año o más. Mirar el promedio por '
                    'espera: si sube con 35 y 60 % y cae con 100 %, las dos tandas de enero y febrero eran el problema y la de septiembre '
                    'no. Mirar el resultado por año (2022 en -1.723 USD), peor caída, máximo de OA y cuántas corridas queman la cuenta. '
                    'Si 20 a 35 % cambian por pocos días de fecha de partida (20 % es el 2022-01-10 y 35 % el 2022-01-24), ver si el '
                    'puntaje salta como pasó en GOOGL, y entonces es suerte de fecha. Si la ganadora queda en un borde (espera de 100 %, '
                    '85 USD dentro, 170 o 250 USD fuera) la siguiente lo pasa.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 180, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 20 USD', 'inicial': 20.0, 'rango': (20.0, 20.0)},
        'factor_b': {'regla': 'Siempre 0,85', 'inicial': 0.85, 'rango': (0.85, 0.85)},
        'perdida_max': {'regla': 'Pérdida máxima de fuera de la zona de 170 o 250 USD; dentro de la mitad de abajo del rango visto vale 85 o 95 '
                                 'USD (va en la etiqueta d)', 'inicial': 250.0, 'rango': (85.0, 250.0), 'opciones': [170.0, 250.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Espera antes de poner niveles y pérdida máxima de dentro: "e35_95" es esperar a que el rango visto sea el 35 % del precio '
                       'y 95 USD dentro de la mitad de abajo del rango. Los niveles son al azar en el tercio de abajo del rango visto '
                       '(la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 24,
              'opciones': [f'e{w}_{z}' for w in (0, 20, 35, 60, 80, 100) for z in (85, 95)]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ZONA = 0.50


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    espera_txt, pm_zona = p.d.split('_')
    espera = int(espera_txt[1:]) / 100
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de abajo del rango visto (posición hasta 0,50).
    if pos is not None and pos <= ZONA:
        pm = float(pm_zona)
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < espera):
        return Ajuste(perdida_max=pm)
    forma = niv.tramo(e.minimo, e.minimo + (e.maximo - e.minimo) / 3.0)
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles, perdida_max=pm)
