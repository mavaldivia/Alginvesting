HIPOTESIS = {
    'id': 'H021',
    'activo': 'GOOGL',
    'compara_con': 'H018',
    'cambio': 'Se mueve cómo se reparten los niveles, que en GOOGL nunca se probó con la espera: qué parte de los 250 niveles va en la banda bajo el precio '
              '(60, 80 o 95 %, el resto parejo en todo el rango) y qué tan ancha es la banda (8, 10 o 12 % del precio). Se cruza con la espera de 35 '
              'o 40 % antes de poner niveles y con Δ de 7 o 10 días (36 combinaciones). Lo demás es la ganadora de H018: A en 3,5 USD, pérdida '
              'máxima de 80 USD fuera del 30 % de arriba del rango visto y 75 USD dentro, factor_B en 1, nivel de riesgo 14. Cada combinación '
              'corre 15 semillas (540 corridas).',
    'mecanismo': 'En H013 la banda de 8, 10, 12 y 15 % dio promedios de 0,81, 1,11, 1,20 y 1,38: más ancha subía el promedio pero la mejor combinación seguía con 10 %, '
                 'y desde H013 el 80 % de los niveles en la banda y el 20 % parejo quedó fijo. Ese reparto es otra perilla: con 95 % casi todos '
                 'los niveles quedan cerca del precio, y con 60 % hay más niveles parejos en todo el rango, hacia abajo, donde se compra '
                 'cuando el precio cae. Ejemplo con 250 niveles y el precio en 100 USD: con 80 % y banda de 10 %, 200 niveles caen entre 90 y 100 '
                 'USD (uno cada 0,05 USD) y 50 parejos entre el mínimo y el máximo; con 60 %, 150 y 100. En H018 las esperas de 35 y 40 % '
                 'dieron 3,03 y 4,06 de promedio, y las dos fechas de partida son distintas, así que se cruza con las dos para ver '
                 'si el reparto ayuda en las dos y no solo en una. No se sabe si menos niveles cerca del precio sube o baja el puntaje: más niveles abajo '
                 'compran más en las caídas.',
    'comprobacion': 'La combinación de espera de 40 %, 80 % en la banda, banda de 10 % y Δ de 7 días es la ganadora de H018 otra vez (4,337, 23.382 USD, '
                    'peor caída de 58,3 %, el promedio por semilla fue 4,393 en H020): tiene que dar parecido con 15 semillas. Cuenta como '
                    'mejora una combinación con puntaje sobre 4,349 (la mejor de H020) y 12 compras al año o más. Mirar el promedio por peso '
                    '(60, 80, 95 %) y por banda (8, 10, 12 %) en cada espera: si el orden se repite con 35 y con 40 %, el reparto importa; si se invierte, es '
                    'suerte de fecha. Mirar la peor caída (pesa la mitad en el puntaje), el máximo de OA y el resultado por año (2022 en +206 USD). Si la '
                    'ganadora queda en un borde (peso de 60 o de 95 %, banda de 8 o de 12 %, Δ de 7 o de 10 días) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 3,5 USD', 'inicial': 3.5, 'rango': (3.5, 3.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 80 USD fuera del 30 % de arriba del rango visto; dentro vale 75 USD',
                        'inicial': 80.0, 'rango': (75.0, 80.0)},
        'delta_h': {'regla': 'Cada 7 o 10 días', 'inicial': 168.0, 'rango': (168.0, 240.0), 'opciones': [168.0, 240.0]},
        'd': {'regla': 'Espera, peso de la banda y ancho de la banda: "e40_80_10" es esperar a que el rango visto sea el 40 % del precio, 80 % de los '
                       'niveles en la banda de 10 % bajo el precio y el resto parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 15,
              'opciones': [f'e{w}_{p}_{b}' for w in (35, 40) for p in (60, 80, 95) for b in (8, 10, 12)]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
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
    espera_txt, peso_txt, banda_txt = p.d.split('_')
    espera = int(espera_txt[1:]) / 100
    peso = int(peso_txt) / 100
    ancho = int(banda_txt) / 100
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
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
