import numpy as np
import pandas as pd

_FECHAS = ('2022-11-08', '2024-01-02', '2025-01-02')
# g: exponente del peso u^g de los niveles dentro del tramo; p: piso del peso en milésimas ('p20' es 0,020). 'g30_p20' es el control, la forma de H048.
_REGLAS = [f'tb{tb}_k80_m80_g{g}_p{p}' for tb in (48, 49) for g in (33, 36, 40, 45, 50, 60) for p in (20, 25)] + ['tb48_k80_m80_g30_p20']

HIPOTESIS = {
    'id': 'H049',
    'activo': 'TSLA',
    'compara_con': 'H048',
    'cambio': 'La forma de cómo se reparten los niveles dentro del tramo cambia: el peso u^g sube de g = 30 (H048) a 33, 36, 40, 45, 50 o 60, y el piso de ese peso queda en 0,020 o sube a 0,025, con el tramo de abajo de 48 o 49 % del rango visto (H048 usa 48) y K de 0,80 y pérdida de dentro de 80 USD fijos. Ejemplo: con g de 30 el peso de un nivel al 90 % del tramo es 0,9^30 + 0,02 = 0,06, y con g de 50 es 0,9^50 + 0,02 = 0,025: el peso cae más rápido al alejarse del techo. Son 25 reglas (24 combinaciones y el control de g = 30, piso 0,020 y tramo de 48 %) por 3 partidas (2022-11-08, 2024-01-02 y 2025-01-02) y 28 semillas, 2.100 corridas. Lo demás es H048: nivel de riesgo 14, 250 niveles al azar, A de 27,5 USD, factor_B de 1, Δ de 24 horas, pérdida máxima de 150 USD en la mitad de arriba del rango visto, umbral de 75 %, tramo de arriba de 75 % y zona de 50 %.',
    'mecanismo': 'En TSLA la ganadora de H048 (26,717; 50.870 USD, caída de 52,4 %) usa g de 30 y piso de 0,020 que se heredaron de H047, y la forma del reparto es lo que más movió el puntaje en las hipótesis anteriores (H045: g de 12 y piso de 0,05 daban 12,7). Antes de formular se midió con 6 semillas, tramo de 48 %, K de 0,80 y 80 USD de dentro (valor final promedio en USD y peor caída promedio de las partidas del 2022-11-08, 2024-01-02 y 2025-01-02): con g de 30 y piso de 0,020, 51.682 y 56 %, 40.156 y 74 %, y 14.009 y 87 % (1 cuenta hundida de 6, o sea con valor final bajo 3.000 USD); en la de 2022, g de 24, 27, 33, 36 y 40 da 46.807 y 64 %, 50.500 y 57 %, 54.058 y 51 %, 54.311 y 50 % y 54.865 y 50 %; y g de 50, 60 y 80, 55.189 y 49 %, 55.307 y 49 % y 52.743 y 48 %; con g de 36 la del 2024-01-02 da 44.116 y 69 % (contra 40.156 y 74 %) y la del 2025-01-02 13.808 y 85 %. El piso de 0,010, 0,015, 0,025 y 0,030 con g de 30 da 39.986 y 83 %, 47.282 y 69 %, 51.242 y 50 % y 50.111 y 48 % en la de 2022; con g de 36 y piso de 0,025 y 0,030, 53.129 y 48 % y 51.021 y 48 %. Con g de 50 a 80 aparecen cuentas hundidas en las partidas tardías (1 de 6 con g de 50 y de 60, 2 de 6 con g de 80 en la del 2025-01-02), así que el borde de arriba está entre 50 y 80. Lo demás de la forma es un máximo: umbral de 70, 72, 78 y 80 % da 40.691, 42.095, 43.247 y 35.650 USD (contra 51.682 con 75 %); tramo de arriba de 70, 72, 78 y 80 %, 33.697, 37.323, 43.818 y 30.591 USD (con 78 y 80 % se hunden 6 de 6 de la del 2025-01-02); zona de 45 y 55 %, 29.454 y 49.592 USD. O sea que subir g de 30 a 36 o 40 sube el valor de 2022 un 5 a 6 % y baja la caída de 56 a 50 %. Son 6 semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es la regla de g de 30, piso de 0,020 y tramo de 48 % (la ganadora de H048, 26,717 con 23 semillas), con los mismos datos. Cuenta como mejora una combinación con puntaje sobre 26,717 y 12 compras al año o más. Mirar el promedio por g (33 a 60), por piso (0,020 y 0,025) y por tramo (48 y 49 %), por partida, el valor final, la peor caída, las cuentas hundidas y las corridas quemadas contra el control, y la confiabilidad. Como la ganadora de H048 salió con 15 % de confiabilidad (para 95 % harían falta unas 400 semillas), esta hipótesis usa 28 semillas por celda y la ganadora se mira por su promedio por semilla. Si la ganadora está en g de 60 o de 33, o en piso de 0,025, la siguiente pasa ese borde; si las cuentas hundidas de las partidas tardías crecen con g de 45 o más, el máximo seguro está en g de 36 a 40. Con 28 semillas, una diferencia de menos de 2 de puntaje entre combinaciones vecinas es de ruido (el desvío entre semillas de la ganadora de H048 es de 2,4).',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 27,5 USD', 'inicial': 27.5, 'rango': (27.5, 27.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 80 o 90 USD (la de d) mientras el precio esté en la mitad de abajo del rango visto y de 150 USD si está más arriba',
                        'inicial': 150.0, 'rango': (80.0, 150.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': ('Tramo de abajo, techo, pérdida de dentro, forma y fecha de partida: "tb49_k80_m80_g40_p25@2024-07-01" reparte los niveles al azar entre el mínimo visto y el techo del tramo con peso u^40 + 0,025, donde u va de 0 en el mínimo a 1 en el techo; '
                       'mientras el precio esté hasta en el 75 % del rango visto el tramo llega hasta el 49 % del rango (arriba, hasta el 75 %), el techo no baja de 0,80 veces la media de 200 velas y la pérdida máxima de la mitad de abajo del rango es de 80 USD; '
                       'no se ponen niveles hasta el 2024-07-01'),
              'azar': True, 'semilla': 0, 'semillas': 28,
              'opciones': [f'{regla}@{fecha}' for regla in _REGLAS for fecha in _FECHAS]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.50
UMBRAL = 0.75
TRAMO_ALTO = 0.75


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
    tb_txt, k_txt, m_txt, g_txt, piso_txt = regla.split('_')
    g = float(g_txt[1:])
    piso = int(piso_txt[1:]) / 1000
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
    forma = _forma_de(e.minimo, techo, g, piso)
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan aparte de N: con tope alto la lista puede pasar de 250. Se entregan solo los 250 más cercanos al precio;
    # las OA que quedan fuera siguen abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
