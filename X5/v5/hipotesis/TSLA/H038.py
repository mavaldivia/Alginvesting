import pandas as pd

HIPOTESIS = {
    'id': 'H038',
    'activo': 'TSLA',
    'compara_con': 'H037',
    'cambio': 'Se prueba el tramo de abajo en 70, 75 u 80 % del rango visto (con techo extendido de 0,80 veces la media de 200 velas) cruzado con factor_B en 0,3, 0,5 o 0,7, en las seis partidas de H037 (2022-11-08, 2023-06-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 54 combinaciones con 10 semillas (540 corridas). '
              'Lo demás es lo de H037: A en 27,5 USD, 250 niveles al azar, pérdida máxima de 85 USD dentro de la mitad de abajo del rango visto y 150 USD fuera, Δ de 24 horas y nivel de riesgo 14.',
    'mecanismo': 'En H037 el tramo de 70 y 80 % subió las partidas tardías (las cuatro desde el 2024-01-02: 3,90 y 4,38 de promedio contra 3,09 con 50 %) y bajó las de 2022 y 2023; con factor_B en 1. '
                 'Antes de formular esta hipótesis se miró en una semilla el tramo de 60, 75 y 90 % con factor_B en 1 y en 0,5 en las seis partidas: con 75 % y factor_B en 1 el valor final fue de 15.655, 8.634, 13.046, 10.062, 7.608 y 7.789 USD y con factor_B en 0,5 de 20.264, 8.969, 19.953, 16.001, 11.359 y 9.760 USD; con 60 % y factor_B en 1 de 7.840, 6.165, 159, 6.466, 5.580 y 4.563 USD (la tercera partida quemó la cuenta) y con 90 % de 6.557, 143, 3.992, 2.748, 161 y 1.170 USD. '
                 'Con una semilla cada número es un indicio y no una medida: lo que se ve es que 75 % con factor_B de 0,5 queda sobre 8.900 USD en las seis partidas, y que 60 y 90 % dejan cuentas quemadas (159, 143, 161 USD) en alguna. '
                 'En H037 una semilla del tramo de 65 % también quemó la cuenta con una partida, así que el tramo no mejora de forma pareja: parece haber una zona entre 70 y 80 % que sirve y bordes que no. Una lectura posible, no medida, es que con un tramo más bajo la OA se queda sin niveles cerca cuando el precio sube, y con uno más alto deja niveles que la pérdida máxima cierra juntos en una baja. '
                 'Con factor_B de 0,5 el trailing stop (B = 0,5 x 27,5 = 13,75 USD) queda más cerca del precio y cierra las OA con menos ganancia pero antes de que den vuelta; no se sabe si es eso. '
                 'La prueba mide tramo y factor_B en seis partidas con 10 semillas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'No hay control de factor_B en 1: la referencia es H037 (tramo de 70 % y 80 % con factor_B en 1: 5,18, 4,02, 3,10, 3,32 y 6,54, 4,89, 2,59, 3,51 en las cuatro partidas tardías). Cuenta como mejora una combinación con puntaje sobre 12,435 y 12 compras al año o más, aunque lo que se mira es si sube las partidas tardías. '
                    'Mirar el promedio por partida, por tramo (70, 75 y 80 %) y por factor_B (0,3, 0,5 y 0,7), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída (pesa la mitad en el puntaje) y las compras. '
                    'Si alguna celda deja las seis partidas sobre 4 de promedio con 0 % quemadas, ese tramo con ese factor_B es lo que sirve para TSLA con el precio alto; si la ganadora queda en un borde (tramo de 70 u 80 %, factor_B de 0,3 o 0,7) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 27,5 USD', 'inicial': 27.5, 'rango': (27.5, 27.5)},
        'factor_b': {'regla': 'factor_B de 0,3, 0,5 o 0,7', 'inicial': 0.5, 'rango': (0.3, 0.7), 'opciones': [0.3, 0.5, 0.7]},
        'perdida_max': {'regla': 'Pérdida máxima de 150 USD fuera de la mitad de abajo del rango visto; dentro vale 85 USD',
                        'inicial': 150.0, 'rango': (85.0, 150.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Tramo y fecha de partida: "t80@2024-07-01" es tramo de abajo de 80 % del rango visto, sin poner niveles hasta el 2024-07-01. '
                       'Los niveles son al azar desde el mínimo visto hasta el mayor entre ese tramo y 0,80 veces la media de 200 velas (sma_200); no hay espera por el rango visto (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['t70@2022-11-08', 't70@2023-06-01', 't70@2024-01-02', 't70@2024-07-01', 't70@2025-01-02', 't70@2025-07-01', 't75@2022-11-08', 't75@2023-06-01', 't75@2024-01-02', 't75@2024-07-01', 't75@2025-01-02', 't75@2025-07-01', 't80@2022-11-08', 't80@2023-06-01', 't80@2024-01-02', 't80@2024-07-01', 't80@2025-01-02', 't80@2025-07-01']},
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
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de abajo del rango visto (posición hasta 0,50).
    if pos is not None and pos <= ZONA:
        pm = PM_ZONA
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(p.d.split('@')[1]):
        return Ajuste(perdida_max=pm)
    tramo_txt, fecha = p.d.split('@')
    tramo = int(tramo_txt[1:]) / 100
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
