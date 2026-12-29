import pandas as pd

HIPOTESIS = {
    'id': 'H042',
    'activo': 'NVDA',
    'compara_con': 'H041',
    'cambio': 'El ancho de la banda bajo el precio deja de ser fijo y sigue dónde está el precio dentro del rango visto: banda de 6 % con 80 % de los niveles mientras el precio esté hasta en el 50, 60 o 70 % de abajo del rango, y banda ancha (50 o 100 %) con 99 % de los niveles si está más arriba, en las seis partidas de H041 (2022-01-24, 2023-09-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). A en 6 o 9 USD y 250 niveles. Son 72 combinaciones con 10 semillas (720 corridas). Lo demás es lo de H041: factor_B en 0,7, pérdida máxima de 65 USD (40 USD en el 30 % de arriba del rango visto), espera de 35 % del rango visto, Δ de 2 días y nivel de riesgo 14.',
    'mecanismo': 'En NVDA la banda de 6 % de H034 (3,324) rinde con la partida del 2022-01-24 y las del 2024-07-01 en adelante dan de -0,53 a -0,89 con A y pérdida máxima fijas en USD; y las bandas de 50 a 100 % de H038 a H041 sacan las partidas tardías de negativo hacia 0,1 a 0,3 pero dejan 2022 en 0,6 a 0,9. Con una banda fija hay que elegir una de las dos cosas. Atar el ancho a dónde está el precio dentro del rango visto (0 en el mínimo y 1 en el máximo) deja tener la angosta cuando el precio está abajo y la ancha cuando está arriba. Antes de formular esta hipótesis se miró con dos semillas (valor final y peor caída en las partidas del 2022-01-24, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01): con la banda angosta siempre 36.015 USD y 46 % (la otra semilla 35.461 y 46 %), 30.696 y 72 % (2.268 y 73 %), 624 y 80 % (615 y 80 %), 1.004 y 68 % (999 y 68 %) y 2.800 y 62 % (2.903 y 61 %); con la ancha de 100 % siempre 10.075 y 21 % (7.598 y 29 %), 8.577 y 28 % (6.451 y 18 %), 6.687 y 33 % (5.384 y 19 %), 5.551 y 48 % (5.026 y 23 %) y 5.097 y 31 % (4.738 y 18 %); con la angosta hasta el 60 % del rango y la ancha de 100 % arriba 10.434 y 38 % (8.340 y 39 %), 8.883 y 40 % (7.079 y 44 %), 7.820 y 46 % (6.311 y 32 %), 5.333 y 60 % (5.147 y 57 %) y 4.780 y 65 % (4.604 y 63 %); con el 75 % 14.739 y 41 % (12.861 y 43 %), 12.068 y 44 % (11.360 y 46 %), 7.788 y 54 % (7.893 y 53 %), 4.032 y 64 % (4.714 y 62 %) y 2.540 y 72 % (991 y 79 %). Con dos semillas cada número es un indicio y no una medida. Lo que se ve es que con umbral de 60 % las cinco partidas quedan entre 4.600 y 10.400 USD, sin colapsar como con la banda angosta, y con 75 % las dos últimas bajan; la partida del 2022-01-24 pierde la mayor parte del valor de la banda angosta (de 36.000 a 8.300 a 10.400 USD). No se sabe cuánto pesa el umbral entre 50 y 70 %. No se miró OA por OA.',
    'comprobacion': 'El control es H034 (3,324 con la banda de 6 % y la partida del 2022-01-24; por partida 1,77, 1,26, 0,11, -0,53, -0,89 y -0,75 con tres pérdidas máximas en H036) y H041 (0,740; por partida 0,61, 0,53, 0,44, 0,31, 0,05 y 0,14). Cuenta como mejora una combinación con puntaje sobre 3,324 y 12 compras al año o más. Mirar el promedio por partida, por umbral (50, 60 y 70 %), por banda ancha (50 y 100 %) y por A (6 y 9 USD), las corridas quemadas, el valor final, la peor caída y las compras. Si el promedio de las tres partidas desde el 2024-07-01 sube sobre 0,16 (el de H041) sin que ninguna quede negativa, el ancho atado a la posición sirve para NVDA aunque la ganadora no pase de 3,324; si el puntaje de 2022 cae bajo 1 con todos los umbrales, el precio de esa partida pide la angosta. Si la ganadora queda en un borde (umbral de 50 o 70 %, ancha de 50 o 100 %, A de 6 o 9 USD) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 6 o 9 USD', 'inicial': 6.0, 'rango': (6.0, 9.0), 'opciones': [6.0, 9.0]},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD; baja a 40 USD en la zona de 30 % de arriba del rango visto',
                        'inicial': 65.0, 'rango': (40.0, 65.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Umbral, banda ancha y fecha de partida: "u70_w100@2024-07-01" es banda de 6 % bajo el precio con 80 % de los niveles mientras el precio esté hasta en el 70 % de abajo del rango visto, y banda de 100 % con 99 % de los niveles si está más arriba, sin poner niveles hasta el 2024-07-01, además de la espera de 35 % del rango visto. Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['u50_w50@2022-01-24', 'u50_w50@2023-09-01', 'u50_w50@2024-01-02', 'u50_w50@2024-07-01', 'u50_w50@2025-01-02', 'u50_w50@2025-07-01', 'u50_w100@2022-01-24', 'u50_w100@2023-09-01', 'u50_w100@2024-01-02', 'u50_w100@2024-07-01', 'u50_w100@2025-01-02', 'u50_w100@2025-07-01', 'u60_w50@2022-01-24', 'u60_w50@2023-09-01', 'u60_w50@2024-01-02', 'u60_w50@2024-07-01', 'u60_w50@2025-01-02', 'u60_w50@2025-07-01', 'u60_w100@2022-01-24', 'u60_w100@2023-09-01', 'u60_w100@2024-01-02', 'u60_w100@2024-07-01', 'u60_w100@2025-01-02', 'u60_w100@2025-07-01', 'u70_w50@2022-01-24', 'u70_w50@2023-09-01', 'u70_w50@2024-01-02', 'u70_w50@2024-07-01', 'u70_w50@2025-01-02', 'u70_w50@2025-07-01', 'u70_w100@2022-01-24', 'u70_w100@2023-09-01', 'u70_w100@2024-01-02', 'u70_w100@2024-07-01', 'u70_w100@2025-01-02', 'u70_w100@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO_ANGOSTA = 0.8
ANCHO_ANGOSTA = 0.06
PESO_ANCHA = 0.99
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
    regla, fecha = p.d.split('@')
    umbral_txt, ancha_txt = regla.split('_')
    umbral = int(umbral_txt[1:]) / 100
    # Con el precio hasta en el `umbral` de abajo del rango visto la banda es la angosta de siempre; arriba, la ancha.
    if pos is None or pos <= umbral:
        ancho, peso = ANCHO_ANGOSTA, PESO_ANGOSTA
    else:
        ancho, peso = int(ancha_txt[1:]) / 100, PESO_ANCHA
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or e.ts < pd.Timestamp(fecha) or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
