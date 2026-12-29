import numpy as np
import pandas as pd

_FECHAS = ('2022-11-08', '2024-01-02', '2025-01-02')
_FORMAS = tuple(f'g{g}_e{e}' for g in (24, 30, 36, 48) for e in ('2', '2.5', '3', '3.5', '4', '5'))

HIPOTESIS = {
    'id': 'H047',
    'activo': 'TSLA',
    'compara_con': 'H046',
    'cambio': 'Se afina el borde de la forma de H046: su ganadora (g de 36, piso e de 2 %) quedó en el piso más bajo que se probó, y el peso de cada precio entre el mínimo visto y el techo del tramo sigue siendo u^g más e (u = 0 en el mínimo visto y u = 1 en el techo del tramo). Ahora g va en 24, 30, 36 y 48 y e en 2, 2,5, 3, 3,5, 4 y 5 % (24 formas, con g de 36 y e de 2 % la ganadora de H046 como control). Ejemplo: con g de 36 y e de 3 %, un precio a la mitad entre el mínimo y el techo pesa 0,5^36 + 0,03 = 0,03 y uno a 95 % del techo pesa 0,16 + 0,03 = 0,19, y el peso total de la parte u^36 es 1/37 = 0,027 contra 0,03 del piso, o sea que cerca de la mitad de los niveles se reparte parejo y la otra mitad se junta en el último tramo. Se cruza con las partidas del 2022-11-08, 2024-01-02 y 2025-01-02 (72 combinaciones con 28 semillas, 2.016 corridas). Lo demás es la ganadora de H046: pérdida máxima de 80 USD con el precio en la mitad de abajo del rango visto y de 150 USD fuera, umbral de 75 %, tramo de abajo de 50 % y de arriba de 75 %, techo del tramo de al menos 0,80 veces la media de 200 velas, A de 27,5 USD, factor_B en 1, Δ de 24 horas, 250 niveles al azar y nivel de riesgo 14.',
    'mecanismo': 'En H046 el puntaje promedio por forma subió al bajar el piso: con piso de 10, 5 y 2 % y g de 36 fue 10,41, 14,46 y 17,01 (g de 24: 12,19, 15,35 y 17,11), y la ganadora (g de 36, e de 2 %, partida del 2022-11-08: 23,97, 45.099 USD, peor caída de 61,3 %) quedó en el borde de abajo del piso y de g en 24 a 36, con g0_e0 (parejo) en 7,05. Con piso de 2 % la partida del 2022-11-08 da 24,08 con caída de 65 % y con 5 % 20,86 con 52 %, o sea que bajar el piso compra puntaje con más caída. Antes de formular se midió con 5 semillas por celda (valor final promedio en USD, peor caída promedio y cuentas bajo 3.000 USD, por partida del 2022-11-08, 2024-01-02 y 2025-01-02): con g de 36 y piso de 2, 2,5, 3, 3,5, 4 y 5 %, 2022 da 46.655 y 67 %, 45.334 y 61 %, 44.641 y 58 %, 43.819 y 54 %, 42.774 y 53 % y 41.740 y 50 %; 2024-01-02 da 39.786, 35.808, 34.588, 34.159, 32.404 y 30.395 USD (caída de 78 a 83 %); 2025-01-02 da 11.107, 12.415, 13.457, 14.806, 15.643 y 15.624 USD (caída de 78 a 68 %). O sea que de 2 a 5 % el valor de 2022 baja 5.000 USD y su caída 17 puntos, y la partida del 2025 sube 4.500 USD. Con piso de 0,5 a 1,5 % se hunde la del 2025-01-02 con g de 36 o más (g de 64 y piso de 0,5 %: 283 USD y 92 % de caída, cinco de cinco cuentas bajo 3.000 USD; g de 48 y 0,5 %: 1.459 USD) y la caída de 2022 llega a 84 % con g de 24 y piso de 1 %. Con g de 24, 30 y 48 la tendencia es la misma (g de 48 baja más rápido en 2024-01-02: 36.696 con piso de 2 % a 27.530 USD con 5 %). Son cinco semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es g de 36 con e de 2 %, la ganadora de H046 (23,97 con 61 semillas), con los mismos datos y las mismas semillas del resto. Cuenta como mejora una combinación con puntaje sobre 23,97 y 12 compras al año o más. Mirar el promedio por semilla por g (24, 30, 36 y 48) y por piso (2, 2,5, 3, 3,5, 4 y 5 %), las cuentas hundidas (valor final bajo 3.000 USD), la peor caída por celda y la partida del 2024-01-02, que es la que más quema con piso bajo. Si la ganadora está en un borde de g (24 o 48) o de piso (2 o 5 %) la siguiente lo pasa; si el piso de 3 a 4 % queda sobre el de 2 % el óptimo es interior y la caída baja sin costo de puntaje, y si el puntaje sigue subiendo hacia 2 %, el piso de 1,5 a 2 % con g de 24 a 30 (donde 2025 no se hunde) es lo que sigue. Un solo camino de precios por partida y semillas con el mismo sorteo entre formas, así que las diferencias de menos de un error estándar no cuentan.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 27,5 USD', 'inicial': 27.5, 'rango': (27.5, 27.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 80 USD mientras el precio esté en la mitad de abajo del rango visto y de 150 USD si está más arriba',
                        'inicial': 150.0, 'rango': (80.0, 150.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Forma de los niveles y fecha de partida: "g16_e5@2024-07-01" reparte los niveles al azar entre el mínimo visto y el techo del tramo con peso u^16 + 0,05, donde u va de 0 en el mínimo a 1 en el techo, sin poner niveles hasta el 2024-07-01. El techo es el mayor entre el tramo de abajo (50 % del rango visto mientras el precio esté hasta en el 75 % de abajo del rango, 75 % si está más arriba) y 0,80 veces la media de 200 velas (sma_200); no hay espera',
              'azar': True, 'semilla': 0, 'semillas': 28,
              'opciones': [f'{forma}@{fecha}' for forma in _FORMAS for fecha in _FECHAS]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
K = 0.80
ZONA = 0.50
UMBRAL = 0.75
TRAMO_BAJO = 0.50
TRAMO_ALTO = 0.75
PM_DENTRO = 80.0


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
    pm = PM_DENTRO if (pos is not None and pos <= ZONA) else p.perdida_max
    regla, fecha = p.d.split('@')
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm)
    g_txt, e_txt = regla.split('_')
    g = float(g_txt[1:])
    piso = float(e_txt[1:]) / 100
    # Con el precio hasta en el `UMBRAL` de abajo del rango visto el tramo es el de abajo; arriba, el más alto.
    tramo = TRAMO_BAJO if (pos is None or pos <= UMBRAL) else TRAMO_ALTO
    techo = e.minimo + (e.maximo - e.minimo) * tramo
    media = _media_200(e)
    if media is not None:
        techo = min(max(techo, K * media), e.maximo)
    forma = _forma_de(e.minimo, techo, g, piso)
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan aparte de N: con tope alto la lista puede pasar de 250. Se entregan solo los 250 más cercanos al precio;
    # las OA que quedan fuera siguen abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
