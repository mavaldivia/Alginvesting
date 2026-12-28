HIPOTESIS = {
    'id': 'H017',
    'activo': 'GOOGL',
    'compara_con': 'H015',
    'cambio': 'Los niveles no se ponen desde el primer día: se espera a que el rango visto (máximo menos mínimo) llegue al 0, 10, 20, 35 o 50 % del '
              'precio. Se cruza con la pérdida máxima de fuera de la zona (80 o 90 USD), A (3 o 3,5 USD) y Δ (7 o 10 días), todas las '
              'combinaciones (40 combinaciones). Lo demás es la ganadora de H015: dentro del 30 % de arriba del rango la pérdida máxima '
              'vale 75 USD, nivel de riesgo 14, factor_B en 1 y 250 niveles al azar con el 80 % en la banda del 10 % bajo el precio y el '
              '20 % parejo. Cada combinación corre 14 semillas (560 corridas).',
    'mecanismo': 'En GOOGL el 2022 es el único año negativo (-1.152 USD en H016) y L011 dejó pendiente el primer tramo del 2022. Se miró '
                 'la corrida de H016: las 44 OA que quedan abiertas al terminar 2022 se compraron todas en abril de 2022, entre 136,7 y '
                 '140,9 USD, y se cerraron, la mitad antes y la mitad después, el 2023-12-20; el precio cerró marzo en 141 y abril en 115. Es decir, '
                 'lo que pesa del 2022 no es el primer día (las primeras compras son del 2022-01-13), sino las OA que se compran en la '
                 'caída de abril. Esperar a que el rango visto sea más ancho cambia dónde caen los niveles: con los datos de GOOGL el '
                 'rango visto llega al 10 % del precio el 2022-01-21 (precio 133,2, contra 144,2 el 3 de enero), al 20 % el 2022-02-22 '
                 '(129,6), al 35 % el 2022-05-12 (111,8, después de la caída de abril) y al 50 % el 2022-09-21 (99,6). Con espera de 35 % '
                 'los niveles parten bajo 112 y las OA de abril no existirían; con 20 % siguen existiendo. No se sabe si lo que se '
                 'gana en 2022 se pierde en 2023 con la subida a 150, porque esperar deja fuera lo que sube en esos días. Con espera '
                 'de 0 % es la ganadora de H015.',
    'comprobacion': 'La combinación de espera de 0 %, pérdida máxima de fuera de 90 USD, A en 3 USD y Δ de 7 días es la ganadora de H015 otra vez '
                    '(promedio de 3,078 por semilla con 15 semillas, 17.412 USD, peor caída de 61,8 %, puntaje 3,042): tiene que dar '
                    'parecido con 14 semillas. Cuenta como mejora una combinación con puntaje sobre 3,042 y 12 compras al año o más; las '
                    'que no operan quedan como "sin operar". Mirar el promedio por espera (0, 10, 20, 35, 50) y por Δ: con 35 % '
                    'tiene que cambiar el 2022 (-1.152 USD en H016); si no lo cambia, la lectura de las OA de abril está mal. Mirar peor '
                    'caída, máximo de OA y cuántas corridas queman la cuenta. Si la ganadora queda en un borde (espera de 50 %, pérdida '
                    'máxima de fuera de 80 o de 90, A de 3 o de 3,5, Δ de 7 o de 10 días) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 3 o 3,5 USD', 'inicial': 3.0, 'rango': (3.0, 3.5), 'opciones': [3.0, 3.5]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de fuera de la zona de 80 o 90 USD; dentro del 30 % de arriba del rango visto vale 75 USD',
                        'inicial': 90.0, 'rango': (75.0, 90.0), 'opciones': [80.0, 90.0]},
        'delta_h': {'regla': 'Cada 7 o 10 días', 'inicial': 168.0, 'rango': (168.0, 240.0), 'opciones': [168.0, 240.0]},
        'd': {'regla': 'Espera antes de poner niveles: "e20" es esperar a que el rango visto sea el 20 % del precio; "e0" no espera. Los '
                       'niveles son al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 14, 'opciones': ['e0', 'e10', 'e20', 'e35', 'e50']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.10
PESO = 0.8
PM_ZONA = 75.0
ZONA = 0.30


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    espera = int(p.d[1:]) / 100
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en el 30 % de arriba del rango visto (posición desde 0,70).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = PM_ZONA
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < espera):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
