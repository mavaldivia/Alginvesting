HIPOTESIS = {
    'id': 'H020',
    'activo': 'GOOGL',
    'compara_con': 'H018',
    'cambio': 'Se mide cuánto del puntaje de GOOGL es la fecha de partida. En vez de esperar a que el rango visto llegue a un porcentaje del precio, '
              'los niveles parten en una fecha fija: cada lunes del 2022-04-25 al 2022-06-27 (10 fechas), con Δ de 7 o 10 días '
              '(20 combinaciones). El lunes 2022-05-23 es la partida de la ganadora de H018. Lo demás es la ganadora de H018: A en 3,5 USD, '
              'pérdida máxima de 80 USD fuera del 30 % de arriba del rango visto y 75 USD dentro, factor_B en 1, nivel de riesgo 14 y 250 '
              'niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo. Cada combinación corre 26 semillas (520 '
              'corridas).',
    'mecanismo': 'En H018 la mejor (4,337; 23.382 USD, peor caída de 58,3 %) usó espera de 40 %, y en H019 se vio que las esperas de 38, 39 y 40 % '
                 'parten juntas el lunes 2022-05-23 (primera actualización a las 13:00, primera compra el 2022-05-24), mientras la de 36 % '
                 '(partida probable el 2022-05-13) dio 2,97 y la de 45 % (2022-05-24) dio 2,12 en H018. Entonces el puntaje de GOOGL cambia '
                 'entre 2 y 4 con partidas separadas por unos días, y no se sabe si el 4,3 es una regla o la mejor de varias fechas. '
                 'Ejemplo: si las diez fechas dan 2,0, 2,2, 3,0, 2,1, 4,3, 2,4, 3,1, 2,8, 2,5 y 3,3, el promedio es 2,8 y el 4,3 es la '
                 'mejor de diez; si dan entre 4 y 4,5, la regla es partir en mayo. Con fechas fijas se mira la partida sola, '
                 'sin el rango visto: la política no pone niveles antes de la fecha y después regenera como siempre. El control es el lunes '
                 '2022-05-23, que tiene que repetir la ganadora de H018.',
    'comprobacion': 'La combinación del lunes 2022-05-23 con Δ de 7 días es la ganadora de H018 otra vez (4,337, 23.382 USD, peor caída de 58,3 %): '
                    'tiene que dar parecido con 26 semillas. Mirar el promedio por fecha y la mediana de las diez: si la mediana queda sobre 3,5, '
                    'partir entre abril y junio de 2022 sirve y no es una fecha con suerte; si queda bajo 3, el 4,3 es la mejor '
                    'de varias fechas y los resultados de espera de GOOGL hay que leerlos con ese sesgo. Cuenta como mejora una combinación '
                    'con puntaje sobre 4,337 y 12 compras al año o más. Mirar el resultado por año (2022 en +206 USD en H018), peor caída y '
                    'máximo de OA. Si la ganadora queda en un borde (la fecha del 2022-04-25 o del 2022-06-27, Δ de 7 o de 10 días) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 3,5 USD', 'inicial': 3.5, 'rango': (3.5, 3.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 80 USD fuera del 30 % de arriba del rango visto; dentro vale 75 USD',
                        'inicial': 80.0, 'rango': (75.0, 80.0)},
        'delta_h': {'regla': 'Cada 7 o 10 días', 'inicial': 168.0, 'rango': (168.0, 240.0), 'opciones': [168.0, 240.0]},
        'd': {'regla': 'Fecha de partida: "f2022-05-23" es no poner niveles hasta el lunes 2022-05-23. Los niveles son al azar con el 80 % en la '
                       'banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 26,
              'opciones': ['f2022-04-25', 'f2022-05-02', 'f2022-05-09', 'f2022-05-16', 'f2022-05-23', 'f2022-05-30', 'f2022-06-06',
                           'f2022-06-13', 'f2022-06-20', 'f2022-06-27']},
    },
}

import pandas as pd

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
    inicio = pd.Timestamp(p.d[1:])
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en el 30 % de arriba del rango visto (posición desde 0,70).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = PM_ZONA
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < inicio:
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
