import numpy as np
import pandas as pd

_FECHAS = ('2022-11-08', '2024-01-02', '2025-01-02')
_REGLAS = [f'tb{tb}_k{k}_m{m}' for tb in (46, 47, 48, 49, 50) for k in (79, 80, 81) for m in (80, 90)]

HIPOTESIS = {
    'id': 'H048',
    'activo': 'TSLA',
    'compara_con': 'H047',
    'cambio': 'El techo de la zona donde caen los niveles se afina con la forma de H047 (la ganadora, peso u^30 + 2 %): el tramo de abajo, o sea hasta qué fracción del rango visto llegan los niveles mientras el precio está hasta en el 75 % del rango, deja de ser 50 % y pasa por 46, 47, 48, 49 y 50 %, el factor K del techo mínimo (K veces la media de 200 velas) por 0,79, 0,80 y 0,81 y la pérdida máxima de dentro de la mitad de abajo del rango visto por 80 y 90 USD. Ejemplo: con el rango visto entre 100 y 300 USD el tramo de 49 % llega hasta 198 USD y el de 50 % hasta 200 USD; con la media de 200 velas en 250 USD, K de 0,80 pide un techo de al menos 200 USD. Son 30 reglas (5 tramos, 3 K y 2 pérdidas máximas) en las 3 partidas de H047 (2022-11-08, 2024-01-02 y 2025-01-02) y 23 semillas: 90 combinaciones y 2.070 corridas; la ganadora de H047 (tramo de 50 %, K de 0,80 y 80 USD) está dentro como control. Lo demás es H047: 250 niveles al azar, A de 27,5 USD, factor_B de 1, pérdida máxima de 150 USD fuera de la mitad de abajo, Δ de 24 horas, nivel de riesgo 14, y el tramo de arriba de 75 % cuando el precio pasa del 75 % del rango visto.',
    'mecanismo': 'En TSLA el puntaje depende mucho de dónde queda el techo de los niveles y la ganadora de H047 está en un borde filoso, no en una meseta. Comprobación antes de formular (ganadora de H047: forma de g de 30 y piso de 2 %, A de 27,5 USD; promedio de 4 semillas, valor final en USD y peor caída, en las partidas del 2022-11-08, 2024-01-02 y 2025-01-02): con tramo de 50 %, K de 0,80 y 80 USD da 46.364 (72 %), 38.385 (76 %) y 14.626 (72 %); con 90 USD dentro 47.102 (70 %), 39.929 (78 %) y 14.505 (71 %), y con 100 USD 46.625, 37.413 y 15.209. Con 90 USD y K de 0,80 el tramo de 52, 51, 50, 49, 48, 47 y 46 % da 33.561, 42.881, 47.102, 49.420, 49.476, 40.650 y 10.695 USD en 2022 (caída de 70, 57, 70, 61, 57, 71 y 88 %), 36.664, 36.375, 39.929, 44.419, 37.878, 34.020 y 10.593 en 2024-01-02, y 16.757, 15.319, 14.505, 14.757, 15.214, 15.508 y 15.728 en 2025-01-02; con 46 % se hunden 3 de 4 semillas de las dos primeras. O sea que bajar el tramo de 50 a 48 o 49 % sube la partida de 2022 de 47.102 a 49.400 USD y baja su caída de 70 a 57 o 61 %, y que a 46 % la cuenta se quema. Con tramo de 50 % y 90 USD, K de 0,77, 0,79, 0,80, 0,81 y 0,83 da 44.801, 45.019, 47.102, 47.703 y 42.913 USD en 2022, y con tramo de 48 %, 85 USD y K de 0,79 y 0,81 48.271 (57 %) y 49.875 (59 %). Los otros bordes no sirven: tramo de 40, 60 y 70 % da 39.908, 19.293 y 24.406 USD en 2022 (con 40 % se hunden las 4 semillas de 2024-01-02), K de 0,70, 0,90 y 1,00 44.063, 35.404 y 103 USD, tramo de arriba de 60, 90 y 100 % 25.673, 232 y 16.619, y zona de 40 y 60 % 35.425 y 135. Más niveles repartidos más cerca del precio con una banda bajo el precio (5 a 30 % de los niveles en una banda de 5 a 20 %) hunde la cuenta en las tres partidas y quedó descartado; y con 80 a 250 niveles el valor sube parejo hasta 250 (2022: 16.102, 23.053, 32.094, 38.741 y 46.364 USD con 80, 120, 160, 200 y 250). Son 4 semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es la ganadora de H047 dentro de la grilla (tramo de 50 %, K de 0,80, 80 USD dentro, partida del 2022-11-08: 24,112 con 45.429 USD y caída de 63,8 %). Cuenta como mejora una combinación con puntaje sobre 24,112 y 12 compras al año o más. Como el criterio premia la mejor combinación y esa es la de la partida de 2022, mirar también por partida: promedio por semilla por tramo (46 a 50 %), por K (0,79 a 0,81) y por pérdida máxima de dentro (80 y 90 USD), las cuentas hundidas (valor final bajo 3.000 USD) y la peor caída, contra el control. Si la ganadora está en 48 o 49 % con caída menor que la del control, la mejora viene del tramo y no de las otras dos cosas; si queda en 46 % hay que mirar las cuentas hundidas antes de tomarla (la comprobación de 4 semillas hunde 3 de 4), y si queda en 50 % o en un borde de K (0,79 o 0,81) la siguiente lo pasa. Un solo camino de precios y bordes filosos: la mejora de 48 a 49 % contra 50 % de la comprobación (49.400 contra 47.100 USD) no se distingue del ruido sin más semillas.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 27,5 USD', 'inicial': 27.5, 'rango': (27.5, 27.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 80 o 90 USD (la de d) mientras el precio esté en la mitad de abajo del rango visto y de 150 USD si está más arriba',
                        'inicial': 150.0, 'rango': (80.0, 150.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': ('Tramo de abajo, techo y pérdida de dentro y fecha de partida: "tb49_k80_m90@2024-07-01" reparte los niveles al azar entre el mínimo visto y el techo del tramo con peso u^30 + 0,02, donde u va de 0 en el mínimo a 1 en el techo; '
                       'mientras el precio esté hasta en el 75 % del rango visto el tramo llega hasta el 49 % del rango (arriba, hasta el 75 %), el techo no baja de 0,80 veces la media de 200 velas y la pérdida máxima de la mitad de abajo del rango es de 90 USD; '
                       'no se ponen niveles hasta el 2024-07-01'),
              'azar': True, 'semilla': 0, 'semillas': 23,
              'opciones': [f'{regla}@{fecha}' for regla in _REGLAS for fecha in _FECHAS]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.50
UMBRAL = 0.75
TRAMO_ALTO = 0.75
G = 30.0
PISO = 0.02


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


def _forma_de(minimo, techo, g, piso):
    """Peso u^g + piso entre el mínimo visto y el techo del tramo (u = 0 abajo, 1 arriba); cero fuera del tramo."""
    def forma(p):
        u = np.clip((p - minimo) / (techo - minimo), 0.0, 1.0)
        return np.where((p >= minimo) & (p <= techo), np.power(u, g) + piso, 0.0)
    return forma


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    regla, fecha = p.d.split('@')
    tb_txt, k_txt, m_txt = regla.split('_')
    tramo_bajo = int(tb_txt[2:]) / 100
    k = int(k_txt[1:]) / 100
    pm = float(m_txt[1:]) if (pos is not None and pos <= ZONA) else p.perdida_max
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm)
    # Con el precio hasta en el `UMBRAL` de abajo del rango visto el tramo es el de abajo; arriba, el más alto.
    tramo = tramo_bajo if (pos is None or pos <= UMBRAL) else TRAMO_ALTO
    techo = e.minimo + (e.maximo - e.minimo) * tramo
    media = _media_200(e)
    if media is not None:
        techo = min(max(techo, k * media), e.maximo)
    forma = _forma_de(e.minimo, techo, G, PISO)
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan aparte de N: con tope alto la lista puede pasar de 250. Se entregan solo los 250 más cercanos al precio;
    # las OA que quedan fuera siguen abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
