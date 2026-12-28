HIPOTESIS = {
    'id': 'H019',
    'activo': 'GOOGL',
    'compara_con': 'H018',
    'cambio': 'Se prueba si la espera de 40 % de H018 es una regla o una fecha de partida con suerte. Los niveles parten cuando el rango visto (máximo '
              'menos mínimo) llega al 36, 38, 39 o 40 % del precio, que son cuatro velas distintas del 12 y el 20 de mayo de 2022. Se cruza '
              'con Δ de 5, 7 o 10 días y A en 3,5 o 4 USD, todas las combinaciones (24 combinaciones). Lo demás es la ganadora de H018: '
              'pérdida máxima de 80 USD fuera del 30 % de arriba del rango visto y 75 USD dentro, factor_B en 1, nivel de riesgo 14 y 250 '
              'niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo. Cada combinación corre 22 semillas (528 '
              'corridas).',
    'mecanismo': 'En H018 la mejor (4,337; 23.382 USD, peor caída de 58,3 %) usó espera de 40 %, que parte el 2022-05-20 con el precio en 106,2. Los '
                 'promedios por espera de 30, 35, 40, 45, 60 y 70 % fueron 2,39, 3,03, 4,06, 2,12, 3,05 y 2,13: 35 % (2022-05-12, precio '
                 '111,8) y 45 % (2022-05-24, precio 103,8) quedan 1 a 2 puntos bajo 40 %, con partidas 8 y 4 días antes y después. Con los datos '
                 'de GOOGL el rango visto llega al 36 % el 2022-05-12 a las 17:00 (precio 110,2), al 38 % el 2022-05-20 a las 14:00 (108,9), '
                 'al 39 % el mismo día a las 15:00 (107,9) y al 40, 41 y 42 % el mismo día a las 16:00 (106,2): el 40 % de partida es '
                 'una sola vela. Si la espera de 40 % es una regla, 38 y 39 % (dos y una hora antes) tienen que dar parecido a 40 %; si es '
                 'una fecha con suerte, el puntaje debería caer a 3 o menos como en 35 % y 45 %. No se sabe qué lo explica: puede ser '
                 'qué OA se compran los días siguientes o cómo caen los niveles al azar con esos mínimos. Con A en 4 USD y Δ de 5 días se '
                 'pasan los bordes de H018 (A de 3 y 3,5 USD daban 3,96 y 4,17 con 40 %, Δ de 7, 10 y 14 días daban 4,24, 3,84 y 4,11).',
    'comprobacion': 'La combinación de espera de 40 %, A en 3,5 USD y Δ de 7 días es la ganadora de H018 otra vez (4,337, 23.382 USD, peor caída de '
                    '58,3 %): tiene que dar parecido con 22 semillas. Cuenta como mejora una combinación con puntaje sobre 4,337 y 12 '
                    'compras al año o más. Mirar el promedio por espera (36, 38, 39, 40): si 38 y 39 % quedan cerca de 40 %, la partida del 20 de mayo '
                    'es una regla y no una hora; si caen a 3 o menos, 40 % era suerte de fecha y los demás resultados de espera de GOOGL '
                    'hay que leerlos con ese sesgo. Mirar el resultado por año (2022 en +206 USD), peor caída, máximo de OA y cuántas corridas '
                    'queman la cuenta. Si la ganadora queda en un borde (espera de 36 o de 40 %, Δ de 5 o de 10 días, A de 3,5 o de 4) la '
                    'siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 3,5 o 4 USD', 'inicial': 3.5, 'rango': (3.5, 4.0), 'opciones': [3.5, 4.0]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 80 USD fuera del 30 % de arriba del rango visto; dentro vale 75 USD',
                        'inicial': 80.0, 'rango': (75.0, 80.0)},
        'delta_h': {'regla': 'Cada 5, 7 o 10 días', 'inicial': 168.0, 'rango': (120.0, 240.0), 'opciones': [120.0, 168.0, 240.0]},
        'd': {'regla': 'Espera antes de poner niveles: "e38" es esperar a que el rango visto sea el 38 % del precio. Los niveles son al azar '
                       'con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 22, 'opciones': ['e36', 'e38', 'e39', 'e40']},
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
