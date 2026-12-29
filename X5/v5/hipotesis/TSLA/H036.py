import pandas as pd

HIPOTESIS = {
    'id': 'H036',
    'activo': 'TSLA',
    'compara_con': 'H034',
    'cambio': 'Se prueba la ganadora de H034 con partidas tardías, con el precio ya alto: 2023-06-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01, más la del 2022-11-08 como control (6 combinaciones, 90 semillas cada una, 540 corridas), sin espera por el rango visto. '
              'Lo demás es la ganadora de H034: tramo de abajo de 50 % con techo extendido de 0,80 veces la media de 200 velas, A en 27,5 USD, 250 niveles al azar, factor_B en 1, pérdida máxima de 85 USD dentro de la mitad de abajo del rango visto y 150 USD fuera, Δ de 24 horas y nivel de riesgo 14.',
    'mecanismo': 'En NVDA, GOOGL, AMZN y MSFT las referencias con A y pérdida máxima fijas en USD destruyeron la cuenta con partidas desde el 2024 y funcionaban con las de 2022. En TSLA todo lo medido parte entre el 2022 y mediados del 2023 (la mejor, el 2022-11-08 con el precio en 198,1 USD) y no se ha probado ninguna partida del 2024 ni del 2025. '
                 'Los precios de partida son 202,2 (2023-06-01), 246,2 (2024-01-02), 200,7 (2024-07-01), 410,8 (2025-01-02) y 304,1 USD (2025-07-01), con una mediana de 385,2 USD en 2026 (la del 2022-11-08 es 198,1 USD). '
                 'En una comprobación de una semilla antes de correr, con la ganadora de H034, el valor final es de 11.276, 7.559, 6.727 y 3.709 USD con las partidas del 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01 (el valor mínimo de la cuenta fue de 989, 1.188, 901 y 2.998 USD), o sea que TSLA no se hunde como las acciones de las otras pruebas, pero con las tres primeras la cuenta cae a un valor mínimo de unos 1.000 USD en el camino; no se sabe si el promedio de 90 semillas lo confirma. '
                 'A de 27,5 USD es 13,9 % del precio de la partida de control y 7,1 % del de 2026. Es un camino de precios y las fechas son del mismo periodo.',
    'comprobacion': 'La partida del 2022-11-08 es la ganadora de H034 y H035 otra vez (12,380 y 12,455 de promedio con 90 semillas) y tiene que dar parecido. Cuenta como mejora una combinación con puntaje sobre 12,380 y 12 compras al año o más, aunque aquí no es el objetivo. '
                    'Mirar el promedio por fecha de partida (cuánto cae contra la del 2022-11-08), el resultado de cada año, la peor caída (pesa la mitad en el puntaje), las compras, el máximo de OA y las corridas quemadas. '
                    'Si las partidas del 2024 y 2025 dan 3 o más, TSLA sirve con el precio alto con estos USD; si dan menos de 1 o negativo, TSLA queda con el mismo problema que las otras acciones.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 27,5 USD', 'inicial': 27.5, 'rango': (27.5, 27.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 150 USD fuera de la mitad de abajo del rango visto; dentro vale 85 USD',
                        'inicial': 150.0, 'rango': (85.0, 150.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Fecha de partida: "f2024-07-01" es no poner niveles hasta el 2024-07-01. '
                       'Los niveles son al azar desde el mínimo visto hasta el mayor entre el 50 % del rango visto y 0,80 veces la media de 200 velas (sma_200); no hay espera por el rango visto (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 90, 'opciones': ['f2022-11-08', 'f2023-06-01', 'f2024-01-02', 'f2024-07-01', 'f2025-01-02', 'f2025-07-01']},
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
