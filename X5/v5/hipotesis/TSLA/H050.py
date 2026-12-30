import numpy as np
import pandas as pd

_FECHAS = ('2022-11-08', '2024-01-02', '2025-01-02')
# g: exponente del peso u^g de los niveles dentro del tramo; piso del peso de 0,020 ('p20'). 'g45' es la ganadora de H049; cambian A y factor_B.
_REGLAS = ['tb48_k80_m80_g40_p20', 'tb48_k80_m80_g45_p20']

HIPOTESIS = {
    'id': 'H050',
    'activo': 'TSLA',
    'compara_con': 'H049',
    'cambio': 'A y factor_B, que están fijos en 27,5 USD y 1 desde H029, pasan a A de 27,0, 27,5 o 28,0 USD y factor_B de 0,65, 0,70, 0,75 o 1 (el control), cruzados con g de 40 o 45 (la forma de H049) y las tres partidas de H049. Ejemplo: con A de 27,5 USD el trailing stop de una OA parte a 27,5 USD bajo el precio de compra; con factor_B de 0,7 el paso con que sube pasa de 27,5 a 19,25 USD, o sea que sube en pasos más chicos y cierra antes si el precio devuelve una parte. Son 72 combinaciones con 28 semillas, 2.016 corridas. Lo demás es H049: nivel de riesgo 14, 250 niveles al azar con peso u^g + 0,020 entre el mínimo visto y el 48 % del rango, Δ de 24 horas, pérdida máxima de 80 USD en la mitad de abajo del rango visto y de 150 USD arriba.',
    'mecanismo': 'En TSLA H049 subió a 28,874 (54.200 USD, caída de 49,2 %) con la forma de los niveles y quedó con A y factor_B en un máximo que no se movió desde H029. Antes de formular se midió con 16 semillas la ganadora de H049 (g de 45), nivel 14, partida del 2022-11-08 (valor final promedio en USD y peor caída): con A de 27,5 USD, factor_B de 0,65, 0,70, 0,75 y 1: 56.804 y 45,8 %, 55.940 y 45,0 %, 55.080 y 45,7 % y 54.400 y 49,2 %; con A de 27: 55.744 y 46,3 % (0,70), 55.565 y 45,6 % (0,75) y 54.162 y 50,1 % (1); con A de 28: 55.445 y 46,0 % (0,65), 53.914 y 45,3 % (0,70), 53.220 y 46,0 % (0,75) y 54.607 y 49,4 % (1). O sea que factor_B de 0,65 a 0,75 baja la peor caída unos 4 puntos y sube el valor final de 0 a 4 %, en el puntaje de la ficha (1,63 por valor final sobre 3.000 USD menos 0,72 por la peor caída) unos 0,3 a 1,3 sobre 29,2. Los bordes son precipicios: con A de 26,5 y factor_B de 0,65 da 43.225 USD y 68,1 % de caída, con A de 27,5 y factor_B de 0,6 da 24.594 USD y 80,8 % (6 cuentas hundidas de 12), y con A de 28,5 baja a 51.071 a 53.894 USD. El resto sigue en su máximo: Δ de 48 y 72 horas da 56.232 y 56.002 USD contra 55.276 con 24 (6 y 12 horas igual que 24); pérdida máxima de fuera de 120, 200 y 300 USD da 55.420, 54.263 y 54.545 USD contra 55.276 con 150; techo del tramo de 60, 70, 100 y 120 % de la regla de 80 % da 42.957, 48.437, 52.691 y 50.151 USD; partidas semanales entre 2022-02 y 2023-08 dan de 55.0 a 55.4 mil USD desde noviembre de 2022 a marzo de 2023, o sea que la partida del 2022-11-08 ya es plana. El nivel de riesgo no se mueve en esta hipótesis: con 40, 60 y 100 sube el valor final de la partida de 2022 a 57.508, 57.792 y 58.063 USD pero con caída de 63 % contra 49 % (y en la del 2024-01-02, 48.965 y 81 %, 49.320 y 86 % y 25.099 USD con 5 cuentas hundidas con nivel 100), así que se deja en 14 y queda para una hipótesis aparte. Son 10 a 16 semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es la ganadora de H049 (A de 27,5 USD, factor_B de 1, g de 45, piso de 0,020, partida del 2022-11-08: 28,874 con 28 semillas, confiabilidad de 31 %), con los mismos datos y las mismas semillas. Cuenta como mejora una combinación con puntaje sobre 28,874 y 12 compras al año o más; la mejora esperada de la medida previa es de 0,3 a 1,3 de puntaje, y con 28 semillas el error del promedio es de unos 0,3, así que una diferencia de menos de 0,6 sobre el control se toma como parte de la meseta. Mirar el promedio por factor_B (0,65, 0,70, 0,75 y 1), por A y por g, el valor final, la peor caída y las cuentas hundidas contra el control en las tres partidas. Si la ganadora queda en factor_B de 0,65 o en A de 27 o 28 USD, la siguiente pasa ese borde con un paso más fino (el precipicio de factor_B 0,6 sugiere no bajar de 0,62); si queda en 0,70 a 0,75, factor_B ya no es palanca. El nivel de riesgo sigue en 14.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 27,0, 27,5 o 28,0 USD', 'inicial': 27.5, 'rango': (27.0, 28.0), 'opciones': [27.0, 27.5, 28.0]},
        'factor_b': {'regla': 'factor_B de 0,65, 0,70, 0,75 o 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (0.65, 1.0), 'opciones': [0.65, 0.7, 0.75, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima de 80 o 90 USD (la de d) mientras el precio esté en la mitad de abajo del rango visto y de 150 USD si está más arriba',
                        'inicial': 150.0, 'rango': (80.0, 150.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': ('Tramo de abajo, techo, pérdida de dentro, forma y fecha de partida: "tb48_k80_m80_g40_p20@2024-01-02" reparte los niveles al azar entre el mínimo visto y el techo del tramo con peso u^40 + 0,020, donde u va de 0 en el mínimo a 1 en el techo; '
                       'mientras el precio esté hasta en el 75 % del rango visto el tramo llega hasta el 48 % del rango (arriba, hasta el 75 %), el techo no baja de 0,80 veces la media de 200 velas y la pérdida máxima de la mitad de abajo del rango es de 80 USD; '
                       'no se ponen niveles hasta el 2024-01-02'),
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
