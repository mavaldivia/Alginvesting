import pandas as pd

HIPOTESIS = {
    'id': 'H032',
    'activo': 'TSLA',
    'compara_con': 'H031',
    'cambio': 'Se prueba el tramo de abajo (45, 50 o 55 % del rango visto) en siete fechas de partida, del 2022-01-24 al 2023-04-03, en vez de la espera de 100 % (que parte el 2022-11-08), con 26 semillas por combinación (21 combinaciones, 546 corridas). '
              'Lo demás es la ganadora de H029: techo extendido de 0,80 veces la media de 200 velas, pérdida máxima de 85 USD dentro de la mitad de abajo del rango visto y 150 USD fuera, 250 niveles al azar, A en 25 USD, factor_B en 1, Δ de 24 horas y nivel de riesgo 14.',
    'mecanismo': 'La espera de 100 % de TSLA (que parte el 2022-11-08) se eligió viendo el 2022: en H020 solo ella evitó tres tandas de cierres por pérdida máxima de H018 (cinco OA del 2022-01-04 a 384,5, cuatro del 2022-01-21 a 327 y 16 de septiembre de 2022 a 266 a 271 USD) y dio 5,11 contra 2,85 a 3,33 con las otras esperas, con otra combinación; con la actual (tramo de 50 %, 250 niveles, A en 25 USD, nivel 14) no se ha probado otra fecha. '
                 'El cierre de TSLA fue 362 el 2022-03-31, 224 el 2022-06-30, 267 el 2022-09-30 y 123 el 2022-12-31: caer de unos 360 a 123 en 2022 es lo que hace que la fecha de partida importe. '
                 'En GOOGL (H030) una regla que ganaba con la partida elegida perdió en cuatro de seis fechas y quemó cuentas, o sea que una mejora medida con una sola fecha puede ser de esa fecha. '
                 'Aquí se mide cuánto cambia el puntaje de TSLA con la fecha (siete fechas con el mismo tramo) y si el óptimo del tramo en 50 % se mantiene (45, 50 y 55 %), no se busca una fecha mejor. '
                 'Es un camino de precios y las fechas son del mismo periodo.',
    'comprobacion': 'La combinación de tramo de 50 % con partida del 2022-11-08 es la ganadora de H029 y H031 otra vez (12,183 y 12,313; el promedio de su control fue 12,203 con 54 semillas en H031) y tiene que dar parecido con 26 semillas. Cuenta como mejora una combinación con puntaje sobre 12,313 y 12 compras al año o más, aunque aquí no es el objetivo. '
                    'Mirar el promedio por fecha (con el tramo de 50 %) y el mínimo: si las siete quedan cerca de 12, la fecha no importa; si bajan mucho en las de 2022 anteriores a noviembre, el 12 es de la fecha. Mirar también el promedio por tramo (45, 50 y 55 %) en cada fecha, las corridas quemadas, la peor caída (pesa la mitad en el puntaje) y el 2022.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 25 USD', 'inicial': 25.0, 'rango': (25.0, 25.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 150 USD fuera de la mitad de abajo del rango visto; dentro vale 85 USD',
                        'inicial': 150.0, 'rango': (85.0, 150.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Tramo de abajo y fecha de partida: "t50@2022-11-08" pone los niveles al azar desde el mínimo visto hasta el mayor entre el 50 % del rango visto y 0,80 veces la media de 200 velas (sma_200), '
                       'sin poner niveles hasta el 2022-11-08 (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 26, 'opciones': ['t45@2022-01-24', 't45@2022-03-07', 't45@2022-05-23', 't45@2022-08-01', 't45@2022-11-08', 't45@2023-01-09', 't45@2023-04-03', 't50@2022-01-24', 't50@2022-03-07', 't50@2022-05-23', 't50@2022-08-01', 't50@2022-11-08', 't50@2023-01-09', 't50@2023-04-03', 't55@2022-01-24', 't55@2022-03-07', 't55@2022-05-23', 't55@2022-08-01', 't55@2022-11-08', 't55@2023-01-09', 't55@2023-04-03']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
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
    tramo_txt, fecha = p.d.split('@')
    tramo = int(tramo_txt[1:]) / 100
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de abajo del rango visto (posición hasta 0,50).
    if pos is not None and pos <= ZONA:
        pm = PM_ZONA
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm)
    techo = e.minimo + (e.maximo - e.minimo) * tramo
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
