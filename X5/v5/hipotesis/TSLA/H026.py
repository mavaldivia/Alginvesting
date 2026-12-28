HIPOTESIS = {
    'id': 'H026',
    'activo': 'TSLA',
    'compara_con': 'H025',
    'cambio': 'Se prueba dejar parte de los niveles pegados al precio: además del tramo de abajo del rango visto (40 o 50 %), el 30 o el 60 % de los niveles va en una '
              'banda del 10 o del 20 % bajo el precio, y el resto queda en el tramo (los controles son el tramo solo, sin banda). Se cruza con A en 25 o 30 USD y Δ de 1 '
              'o 3 días (40 combinaciones). Lo demás es la ganadora de H025: espera de 100 % antes de poner niveles, nivel de riesgo 5, pérdida máxima de 85 USD '
              'con el precio en la mitad de abajo del rango visto y 250 USD fuera, factor_B en 1 y 180 niveles al azar. Cada combinación corre 15 semillas (600 corridas).',
    'mecanismo': 'En la mejor corrida de H025 los niveles solo cambiaron en 29 de las 1.033 actualizaciones: el tramo de abajo se mide desde el mínimo y el máximo '
                 'vistos y no desde el precio, así que mientras no haya un mínimo o un máximo nuevo los niveles quedan quietos aunque la actualización corra todos los días '
                 '(con ese tramo Δ casi no se nota). Con el tramo de 50 % el límite de arriba era 300,0 USD el 2022-12-22 con el precio en 389,6 (mínimo de 101,2 y máximo '
                 'de 498,8 USD): los niveles quedan casi 90 USD bajo el precio y no se compra hasta que cae. El 2026 de esa corrida dio +122 USD, y las OA están en el tope de OA '
                 'solo el 8,2 % de las horas, así que el tope no es lo que frena. En H025 el tramo de 75 % subió el 2026 a +2.828 USD pero dio menos puntaje (6,47) que '
                 '40 y 50 % (7,57 y 7,28), o sea que comprar más cerca del precio no compensó en ese caso. En NVDA, AMZN, GOOGL y MSFT los niveles siguen al precio (el 80 % en una banda de '
                 '8 a 10 % bajo él) y se regeneran cada varios días. Ejemplo con el precio en 389,6 USD y A en 25 USD: una banda de 10 % mide 39 USD y quedan 14 USD '
                 'usables (los niveles a menos de A del precio se descartan), y una de 20 % mide 78 USD y quedan 53. No se sabe si los niveles pegados al '
                 'precio ayudan en TSLA o solo sacan niveles del tramo de abajo, que es lo que funcionó; con parte de los niveles siguiendo al precio Δ empieza a importar, '
                 'por eso se cruza Δ de 1 y 3 días.',
    'comprobacion': 'La combinación de tramo de 50 % solo, A en 25 USD y Δ de 1 día es la ganadora de H025 otra vez (8,592; 16.521 USD, peor caída de 44,6 %; el '
                    'promedio por semilla fue 8,668): tiene que dar parecido con 15 semillas. Cuenta como mejora una combinación con puntaje sobre 8,592 y 12 compras '
                    'al año o más. Mirar el promedio por peso de la banda (sin banda, 30 y 60 %), por ancho de la banda (10 y 20 %) y por tramo: si con banda sube el '
                    'resultado de 2026 (+122 USD en la mejor de H025) sin bajar el de 2023 a 2025, los niveles pegados al precio ayudan; si el puntaje baja con el peso, '
                    'el tramo solo era mejor. Mirar la peor caída (pesa la mitad en el puntaje), el máximo de OA y las corridas quemadas. Si la ganadora queda en un borde '
                    '(60 % de peso, banda de 20 %, A de 25 o de 30, Δ de 1 o de 3 días) la siguiente lo pasa.',
    'nivel_riesgo': 5,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 180, 'rango': (2, 250)},
        'a': {'regla': 'A de 25 o 30 USD', 'inicial': 25.0, 'rango': (25.0, 30.0), 'opciones': [25.0, 30.0]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 250 USD fuera de la mitad de abajo del rango visto; dentro vale 85 USD',
                        'inicial': 250.0, 'rango': (85.0, 250.0)},
        'delta_h': {'regla': 'Cada 1 o 3 días', 'inicial': 24.0, 'rango': (24.0, 72.0), 'opciones': [24.0, 72.0]},
        'd': {'regla': 'Forma de los niveles: "t50" es poner los niveles al azar en el 50 % de abajo del rango visto; "t50_b10_w30" es el 70 % de los niveles '
                       'ahí y el 30 % en la banda del 10 % bajo el precio. Espera de 100 % antes de poner niveles (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 15,
              'opciones': ['t40', 't50', 't40_b10_w30', 't40_b10_w60', 't40_b20_w30', 't40_b20_w60',
                           't50_b10_w30', 't50_b10_w60', 't50_b20_w30', 't50_b20_w60']},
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
    partes = p.d.split('_')
    tramo = int(partes[0][1:]) / 100
    forma = niv.tramo(e.minimo, e.minimo + (e.maximo - e.minimo) * tramo)
    if len(partes) > 1:
        # Parte de los niveles sigue al precio: una banda justo bajo él, con el resto en el tramo de abajo del rango visto.
        ancho = int(partes[1][1:]) / 100
        peso = int(partes[2][1:]) / 100
        forma = niv.mezcla((1.0 - peso, forma), (peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles, perdida_max=pm)
