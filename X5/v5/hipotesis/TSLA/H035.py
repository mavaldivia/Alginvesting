import pandas as pd

HIPOTESIS = {
    'id': 'H035',
    'activo': 'TSLA',
    'compara_con': 'H034',
    'cambio': 'La espera de 100 % se cambia por seis fechas de partida fijas: 2022-09-01, 09-26, 10-10, 11-08, 2023-02-01 y 2023-06-01 (6 combinaciones), con 90 semillas cada una (540 corridas), sin espera por el rango visto. '
              'Lo demás es la ganadora de H034: tramo de abajo de 50 % con techo extendido de 0,80 veces la media de 200 velas, A en 27,5 USD, 250 niveles al azar, factor_B en 1, pérdida máxima de 85 USD dentro de la mitad de abajo del rango visto y 150 USD fuera, Δ de 24 horas y nivel de riesgo 14.',
    'mecanismo': 'En TSLA la espera de 100 % parte el 2022-11-08 (precio de 198,1 USD, rango visto de 104 % del precio) y los 12 puntos de H034 salen de esa partida: con las fechas de H033 (2022-01-24, 05-23, 08-01 y 11-08) el promedio fue 3,09 y solo la de 11-08 dio 12,30 (las otras -0,65, 1,11 y -0,42). '
                 'En H020 las esperas de 0, 20, 35, 60 y 80 % dieron 3,33, 2,85, 3,25, 3,04 y 3,11 contra 5,11 con 100 %. '
                 'En una comprobación de una semilla antes de correr, con la ganadora de H034 y una fecha fija, el valor final cambia por escalones: 132 USD con partida del 2022-08-15, 158 con 09-01 y 09-12, 28 con 09-26, 8.256 con 10-10 a 10-31, 24.327 con 11-03 a 11-21, 23.386 con 12-05 a 2023-02-01, 24.366 con 2023-04-03 y 19.325 con 2023-06-01; fechas del mismo escalón dan el mismo resultado. '
                 'Los niveles van siempre entre el mínimo visto y el techo, y deben quedar al menos A bajo el precio; una lectura posible, no medida OA por OA, es que partiendo el 10-10 se alcanzan a colocar niveles el 2022-11-01 (precio de 232,6 USD, mínimo visto de 198,6) y esas OE se compran en la baja de los días siguientes, y que partiendo el 11-03 no hay niveles válidos hasta que el precio sube. '
                 'La prueba mide una fecha por escalón (con 90 semillas cada una) para saber qué tan ancho es el escalón de 12 y cuánto vale cada uno; no busca una fecha mejor. Es un camino de precios y las fechas son del mismo periodo.',
    'comprobacion': 'La partida del 2022-11-08 es la ganadora de H034 otra vez (12,380; el promedio de sus 45 semillas con A en 27,5 USD y tramo de 50 % fue 12,49) y tiene que dar parecido con 90 semillas. Cuenta como mejora una combinación con puntaje sobre 12,380 y 12 compras al año o más, aunque aquí no es el objetivo. '
                    'Mirar el promedio por fecha de partida, el resultado de cada año (el 2022 y el 2023), la peor caída (pesa la mitad en el puntaje), las compras, el máximo de OA y las corridas quemadas. '
                    'Si las fechas de septiembre dan casi la cuenta destruida y las del 2023 dan 8 o más, el 12 no depende del día sino de partir después de la caída; lo que se puede esperar sin haber visto el 2022 sigue siendo el promedio entre fechas, no 12.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 27,5 USD', 'inicial': 27.5, 'rango': (27.5, 27.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 150 USD fuera de la mitad de abajo del rango visto; dentro vale 85 USD',
                        'inicial': 150.0, 'rango': (85.0, 150.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Fecha de partida: "f2022-11-08" es no poner niveles hasta el 2022-11-08. '
                       'Los niveles son al azar desde el mínimo visto hasta el mayor entre el 50 % del rango visto y 0,80 veces la media de 200 velas (sma_200); no hay espera por el rango visto (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 90, 'opciones': ['f2022-09-01', 'f2022-09-26', 'f2022-10-10', 'f2022-11-08', 'f2023-02-01', 'f2023-06-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
TRAMO = 0.50
K = 0.80
ZONA = 0.50
PM_ZONA = 85.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def _media_200(e):
    """Media de 200 velas de X3; None si aún no la trae."""
    m = e.mercado.get('sma_200') if e.mercado else None
    if m is None or m != m:
        return None
    return float(m)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de abajo del rango visto (posición hasta 0,50).
    if pos is not None and pos <= ZONA:
        pm = PM_ZONA
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(p.d[1:]):
        return Ajuste(perdida_max=pm)
    techo = e.minimo + (e.maximo - e.minimo) * TRAMO
    media = _media_200(e)
    if media is not None:
        techo = min(max(techo, K * media), e.maximo)
    forma = niv.tramo(e.minimo, techo)
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan aparte de N: con tope alto la lista puede pasar de 250. Se entregan solo los 250 más cercanos al precio;
    # las OA que quedan fuera siguen abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
