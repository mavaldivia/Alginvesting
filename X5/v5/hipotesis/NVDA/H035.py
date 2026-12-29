import pandas as pd

HIPOTESIS = {
    'id': 'H035',
    'activo': 'NVDA',
    'compara_con': 'H034',
    'cambio': 'Se prueba A en 5, 6 o 7 USD en seis fechas de partida (2022-01-24, 03-07, 05-09, 07-05, 09-06 y 11-07), con 30 semillas por combinación (18 combinaciones, 540 corridas). '
              'Lo demás es la ganadora de H032 y H034: 80 % de los niveles en la banda de 6 % bajo el precio y el resto parejo, 250 niveles al azar, factor_B en 0,7, pérdida máxima de 65 USD fuera de la zona de 30 % de arriba del rango visto y 40 USD dentro, espera de 35 %, Δ de 2 días y nivel de riesgo 14.',
    'mecanismo': 'En NVDA todo lo medido tiene la misma partida, la del 2022-01-24 (la espera de 35 % parte ese día, con el precio en 22,6 USD). En H021 partir más tarde por espera de rango (100, 120, 140 y 160 %) no ayudó, pero con otra combinación y no con las fechas fijas de los otros activos. '
                 'En MSFT (H032), GOOGL (H031) y AMZN (H031) el óptimo de A y de la banda cambió con la fecha de partida y los máximos angostos que se veían con una sola eran en parte de esa fecha. '
                 'A en 6 USD sale de H016, H017 y H025, todas con la partida del 2022-01-24: A de 5, 6 y 8 USD dio 2,20, 2,71 y 2,82 en H016, A de 8, 10, 12 y 15 USD 2,36, 1,61, 1,08 y 0,09 en H017 (con nivel 14) y A fijo de 6 y 7 USD 2,79 y 2,83 en H025; no se ha probado con otras fechas ni con la regla de hoy. '
                 'Con el precio en 22,9 USD (2022-01-24), A de 6 USD es 26 % del precio y con 14,3 USD (2022-07-05) es 42 %; con el precio mediano de 2026 (197,8 USD) es 3 %. '
                 'Esta prueba mide A en tres valores y en seis fechas y no busca una fecha mejor. Es un camino de precios y las fechas son del mismo periodo.',
    'comprobacion': 'La combinación de A en 6 USD con partida del 2022-01-24 es la ganadora de H032 y H034 otra vez (3,324 y 3,342 de promedio) y tiene que dar parecido con 30 semillas. Cuenta como mejora una combinación con puntaje sobre 3,324 y 12 compras al año o más, aunque aquí no es el objetivo. '
                    'Mirar el promedio por A (5, 6 y 7 USD) sobre las seis fechas, el mínimo entre fechas de cada A y, para cada fecha, qué A queda arriba: si 6 USD gana en 4 o más de las seis fechas el óptimo no es de la fecha; si cada fecha tiene su A, el 6 era de la partida. '
                    'Mirar también el promedio por fecha (cuánto cae contra la del 2022-01-24), las corridas quemadas, el valor final y la peor caída (pesa la mitad en el puntaje).',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A fijo de 5, 6 o 7 USD', 'inicial': 6.0, 'rango': (5.0, 7.0), 'opciones': [5.0, 6.0, 7.0]},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD fuera de la zona de 30 % de arriba del rango visto; dentro vale 40 USD',
                        'inicial': 65.0, 'rango': (40.0, 65.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Fecha de partida: "f2022-05-09" es no poner niveles hasta el 2022-05-09, además de la espera de 35 % del rango visto. '
                       'Niveles al azar con el 80 % en la banda del 6 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 30, 'opciones': ['f2022-01-24', 'f2022-03-07', 'f2022-05-09', 'f2022-07-05', 'f2022-09-06', 'f2022-11-07']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO = 0.8
ANCHO = 0.06
ZONA = 0.30
PM_ZONA = 40.0
ESPERA = 0.35


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    pm = PM_ZONA if (pos is not None and pos >= 1.0 - ZONA) else p.perdida_max
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando aunque el rango visto
    # baje del umbral porque el precio subió.
    if not e.actualiza or e.ts < pd.Timestamp(p.d[1:]) or (not e.niveles and ancho_rango < ESPERA):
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
