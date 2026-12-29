import pandas as pd

HIPOTESIS = {
    'id': 'H039',
    'activo': 'MSFT',
    'compara_con': 'H038',
    'cambio': 'El ancho de la banda bajo el precio deja de ser fijo y sigue dónde está el precio dentro del rango visto: angosta (20 o 30 %) mientras el precio esté hasta en el 60, 65, 70 o 75 % de abajo del rango, y ancha (55 o 70 %) si está más arriba, en las seis partidas de H038 (2022-09-20, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 96 combinaciones con 10 semillas (960 corridas). Lo demás es lo de H038: 150 niveles con el 99 % en la banda y el resto parejo, al azar, A de 38 USD, factor_B de 0,5, pérdida máxima fija de 100 USD, Δ de 13 días y nivel de riesgo 14.',
    'mecanismo': 'En H035 la banda de 20 % ganó en las tres partidas más antiguas (precio de 242,7 a 373,0 USD) y la de 40 % en las tres más nuevas (precio de 448,7 a 497,3 USD); y en H038 una banda más ancha que 40 % siguió sin sacar de negativo la del 2025-07-01. Con una banda fija hay que elegir: la angosta rinde con el precio bajo y se hunde con el alto, y la ancha al revés. Atar el ancho a dónde está el precio dentro del rango visto (0 en el mínimo y 1 en el máximo) permite tener las dos. Antes de formular esta hipótesis se miró con dos semillas (valor final y peor caída en las partidas del 2022-09-20, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01): con banda fija de 20 % 27.768 USD y 41 % (la otra semilla 25.638 y 40 %), 1.450 y 71 % (1.360 y 74 %), 1.247 y 65 % (1.202 y 67 %), 2.157 y 84 % (2.868 y 77 %) y 1.499 y 62 % (1.264 y 66 %); con banda fija de 40 % 17.977 y 29 % (15.039 y 32 %), 11.385 y 60 % (11.789 y 45 %), 1.034 y 72 % (9.461 y 55 %), 7.389 y 64 % (6.401 y 60 %) y 417 y 89 % (3.472 y 69 %); con 20 % hasta el 70 % del rango y 55 % arriba 24.651 y 29 % (21.103 y 34 %), 17.089 y 44 % (15.798 y 45 %), 8.298 y 66 % (13.139 y 53 %), 8.489 y 63 % (13.778 y 47 %) y 563 y 84 % (4.777 y 66 %). Con dos semillas cada número es un indicio y no una medida. Lo que se ve es que la regla ata lo bueno de las dos bandas: se queda cerca de la angosta en 2022 y supera a la ancha en las cuatro partidas siguientes, y que con umbral de 60 a 70 % y bandas de 20 a 30 % y 55 a 70 % el resultado es parecido, mientras con 80 o 85 % de umbral se rompen las partidas tardías. La del 2025-07-01 sigue baja en todas (de 417 a 4.777 USD). No se sabe si el umbral es un punto o una meseta. No se miró OA por OA.',
    'comprobacion': 'El control son H038 (4,19, 2,92, 2,41, 1,12, 1,08 y -0,82 por partida con banda fija de 40 % y 80 % de los niveles; 4,131 la ganadora) y H034 (6,120). Cuenta como mejora una combinación con puntaje sobre 6,120 y 12 compras al año o más. Mirar el promedio por partida, por umbral (60, 65, 70 y 75 %), por banda angosta (20 y 30 %) y por banda ancha (55 y 70 %), las corridas quemadas, el valor final, la peor caída y las compras. Si el promedio de las tres partidas desde el 2024-07-01 sube sobre 0,46 (el de la banda fija de 40 % en H038) sin que la del 2025-07-01 quede peor que -0,82, el ancho atado a la posición sirve para MSFT aunque la ganadora no pase de 6,120; si 75 % se hunde y 60 % no, el umbral es un borde. Si la ganadora queda en un borde (umbral de 60 o 75 %, banda angosta de 20 o 30 %, ancha de 55 o 70 %) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 150 niveles libres, más las OA abiertas', 'inicial': 150, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 38 USD', 'inicial': 38.0, 'rango': (38.0, 38.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 100 USD', 'inicial': 100.0, 'rango': (100.0, 100.0)},
        'delta_h': {'regla': 'Cada 13 días', 'inicial': 312.0, 'rango': (312.0, 312.0)},
        'd': {'regla': 'Umbral, banda angosta, banda ancha y fecha de partida: "u70_n20_w55@2024-07-01" es banda de 20 % bajo el precio mientras el precio esté hasta en el 70 % de abajo del rango visto y de 55 % si está más arriba, sin poner niveles hasta el 2024-07-01. El 99 % de los niveles va en la banda y el resto parejo; los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['u60_n20_w55@2022-09-20', 'u60_n20_w55@2023-06-05', 'u60_n20_w55@2024-01-02', 'u60_n20_w55@2024-07-01', 'u60_n20_w55@2025-01-02', 'u60_n20_w55@2025-07-01', 'u60_n20_w70@2022-09-20', 'u60_n20_w70@2023-06-05', 'u60_n20_w70@2024-01-02', 'u60_n20_w70@2024-07-01', 'u60_n20_w70@2025-01-02', 'u60_n20_w70@2025-07-01', 'u60_n30_w55@2022-09-20', 'u60_n30_w55@2023-06-05', 'u60_n30_w55@2024-01-02', 'u60_n30_w55@2024-07-01', 'u60_n30_w55@2025-01-02', 'u60_n30_w55@2025-07-01', 'u60_n30_w70@2022-09-20', 'u60_n30_w70@2023-06-05', 'u60_n30_w70@2024-01-02', 'u60_n30_w70@2024-07-01', 'u60_n30_w70@2025-01-02', 'u60_n30_w70@2025-07-01', 'u65_n20_w55@2022-09-20', 'u65_n20_w55@2023-06-05', 'u65_n20_w55@2024-01-02', 'u65_n20_w55@2024-07-01', 'u65_n20_w55@2025-01-02', 'u65_n20_w55@2025-07-01', 'u65_n20_w70@2022-09-20', 'u65_n20_w70@2023-06-05', 'u65_n20_w70@2024-01-02', 'u65_n20_w70@2024-07-01', 'u65_n20_w70@2025-01-02', 'u65_n20_w70@2025-07-01', 'u65_n30_w55@2022-09-20', 'u65_n30_w55@2023-06-05', 'u65_n30_w55@2024-01-02', 'u65_n30_w55@2024-07-01', 'u65_n30_w55@2025-01-02', 'u65_n30_w55@2025-07-01', 'u65_n30_w70@2022-09-20', 'u65_n30_w70@2023-06-05', 'u65_n30_w70@2024-01-02', 'u65_n30_w70@2024-07-01', 'u65_n30_w70@2025-01-02', 'u65_n30_w70@2025-07-01', 'u70_n20_w55@2022-09-20', 'u70_n20_w55@2023-06-05', 'u70_n20_w55@2024-01-02', 'u70_n20_w55@2024-07-01', 'u70_n20_w55@2025-01-02', 'u70_n20_w55@2025-07-01', 'u70_n20_w70@2022-09-20', 'u70_n20_w70@2023-06-05', 'u70_n20_w70@2024-01-02', 'u70_n20_w70@2024-07-01', 'u70_n20_w70@2025-01-02', 'u70_n20_w70@2025-07-01', 'u70_n30_w55@2022-09-20', 'u70_n30_w55@2023-06-05', 'u70_n30_w55@2024-01-02', 'u70_n30_w55@2024-07-01', 'u70_n30_w55@2025-01-02', 'u70_n30_w55@2025-07-01', 'u70_n30_w70@2022-09-20', 'u70_n30_w70@2023-06-05', 'u70_n30_w70@2024-01-02', 'u70_n30_w70@2024-07-01', 'u70_n30_w70@2025-01-02', 'u70_n30_w70@2025-07-01', 'u75_n20_w55@2022-09-20', 'u75_n20_w55@2023-06-05', 'u75_n20_w55@2024-01-02', 'u75_n20_w55@2024-07-01', 'u75_n20_w55@2025-01-02', 'u75_n20_w55@2025-07-01', 'u75_n20_w70@2022-09-20', 'u75_n20_w70@2023-06-05', 'u75_n20_w70@2024-01-02', 'u75_n20_w70@2024-07-01', 'u75_n20_w70@2025-01-02', 'u75_n20_w70@2025-07-01', 'u75_n30_w55@2022-09-20', 'u75_n30_w55@2023-06-05', 'u75_n30_w55@2024-01-02', 'u75_n30_w55@2024-07-01', 'u75_n30_w55@2025-01-02', 'u75_n30_w55@2025-07-01', 'u75_n30_w70@2022-09-20', 'u75_n30_w70@2023-06-05', 'u75_n30_w70@2024-01-02', 'u75_n30_w70@2024-07-01', 'u75_n30_w70@2025-01-02', 'u75_n30_w70@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


PESO = 0.99


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    regla, fecha = p.d.split('@')
    umbral_txt, angosta_txt, ancha_txt = regla.split('_')
    umbral = int(umbral_txt[1:]) / 100
    pos = _posicion(e)
    # Con el precio hasta en el `umbral` de abajo del rango visto la banda es angosta; arriba, ancha.
    ancho = int(angosta_txt[1:]) / 100 if (pos is None or pos <= umbral) else int(ancha_txt[1:]) / 100
    peso = PESO
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles)
