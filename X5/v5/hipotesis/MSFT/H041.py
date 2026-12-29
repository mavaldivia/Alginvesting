import pandas as pd

HIPOTESIS = {
    'id': 'H041',
    'activo': 'MSFT',
    'compara_con': 'H040',
    'cambio': 'El umbral del rango visto baja de 65 % (el borde de abajo en H040) a 58, 60, 62, 63 y 64 %, con 65 % de control, la banda angosta pasa por 6, 8 y 10 % (8 % ganó en H040) y la banda ancha queda en 70 %, en las seis partidas de H040 (2022-09-20, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 108 combinaciones con 10 semillas (1.080 corridas). Lo demás es lo de H040: 150 niveles al azar con el 99 % en la banda, A de 38 USD, factor_B en 0,5, pérdida máxima fija de 100 USD, Δ de 13 días y nivel de riesgo 14.',
    'mecanismo': 'En H040 el umbral de 65 % era el borde de abajo de lo probado y quedó mejor que 70 y 75 % (promedio de 3,76, 3,44 y 2,14). La partida del 2025-07-01, con el precio cerca del máximo, quedó quemada en 292 de 300 corridas con cualquier umbral y banda. Antes de formular esta hipótesis se miró con dos semillas (la 0 y la 3; valor final en USD y peor caída, banda ancha de 70 %) en las partidas del 2022-09-20, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01. Con umbral de 65 % y banda angosta de 8 %: 39.037 y 32 % (40.615 y 30 %), 18.899 y 60 % (19.665 y 61 %), 9.882 y 63 % (17.683 y 46 %), 8.701 y 66 % (13.458 y 57 %) y 680 y 80 % (1.093 y 67 %). Con umbral de 62 % y banda de 8 %: 32.743 y 38 % (31.946 y 36 %), 20.598 y 50 % (19.057 y 45 %), 8.797 y 63 % (15.763 y 46 %), 8.701 y 66 % (13.458 y 57 %) y 1.816 y 82 % (4.684 y 60 %). Con 63 % da lo mismo que con 62 %, y con 64 % lo mismo que con 65 %: entre 63 y 64 % hay un salto de un régimen a otro. Con 60 %: 32.291 y 38 % (29.021 y 36 %), 18.097 y 50 % (16.580 y 45 %), 8.596 y 63 % (14.433 y 46 %), 8.701 y 66 % (10.821 y 58 %) y 1.816 y 82 % (4.685 y 60 %). Con 55 %: 29.494 y 33 % (27.440 y 32 %), 17.805 y 48 % (16.387 y 43 %), 7.405 y 63 % (14.386 y 45 %), 7.712 y 60 % (10.521 y 52 %) y 545 y 84 % (4.146 y 60 %). Con 50 %: 19.051 y 24 % (15.371 y 20 %), 12.504 y 43 % (9.965 y 33 %), 7.362 y 64 % (9.617 y 38 %), 7.950 y 59 % (10.521 y 52 %) y 551 y 84 % (3.999 y 60 %). Con banda de 6 % y umbral de 65 %: 38.173 y 36 % (37.462 y 36 %), 16.859 y 64 % (19.259 y 64 %), 9.501 y 63 % (16.733 y 46 %), 8.782 y 67 % (13.039 y 59 %) y 717 y 79 % (1.113 y 68 %); con 5 % la partida del 2024-01-02 queda en 3.724 y 65 % en una semilla (18.493 y 62 % en la otra), por eso 5 % no entra. Con banda de 10 % y umbral de 65 %: 35.943 y 32 % (36.771 y 28 %), 18.737 y 57 % (19.026 y 57 %), 9.364 y 63 % (18.511 y 45 %), 8.772 y 65 % (13.704 y 54 %) y 685 y 80 % (1.121 y 66 %). Con dos semillas cada número es un indicio y no una medida. Lo que se ve es que bajar el umbral a 62 % o menos sube la partida del 2025-07-01 de 680 y 1.093 a 1.816 y 4.684 USD a costa de la de 2022 (de 39.037 y 40.615 a 32.743 y 31.946 USD), que con 55 y 50 % todas las partidas rinden menos que con 60 %, y que el cambio entre 63 y 64 % es un salto. No se sabe qué decide el salto; una lectura posible, no medida, es que con Δ de 13 días hay pocas regeneraciones y el umbral cae en una de ellas, donde el precio está justo en 63 a 64 % del rango. No se miró OA por OA.',
    'comprobacion': 'El control es H040 (10,118; la mejor combinación, umbral de 65 % con banda angosta de 8 %, da por partida 10,17, 7,19, 4,24, 3,26, 2,24 y -0,79, promedio de 4,39) y H034 (6,120). Cuenta como mejora una combinación con puntaje sobre 10,118 y 12 compras al año o más. Mirar el promedio por umbral (58, 60, 62, 63, 64 y 65 %) y por banda angosta (6, 8 y 10 %), el promedio de las seis partidas de cada combinación, las cuentas hundidas (valor final bajo 3.000 USD) de la partida del 2025-07-01 por umbral, el valor final y la peor caída (pesa la mitad). Si con 62 o 63 % el promedio de las seis partidas pasa de 4,39 y la partida del 2025-07-01 sube de -0,79, bajar el umbral sirve aunque el puntaje de la ganadora de 2022 baje; si el promedio baja porque pierde en 2022 y 2023 sin ganar en 2025, 65 % queda mejor. Si 62 y 63 % dan lo mismo y 64 y 65 % también, el salto entre 63 y 64 % es de una sola regeneración. Si la ganadora queda en un borde (umbral de 58 o 65 %, banda de 6 o 10 %), la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 150 niveles libres, más las OA abiertas', 'inicial': 150, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 38 USD', 'inicial': 38.0, 'rango': (38.0, 38.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 100 USD', 'inicial': 100.0, 'rango': (100.0, 100.0)},
        'delta_h': {'regla': 'Cada 13 días', 'inicial': 312.0, 'rango': (312.0, 312.0)},
        'd': {'regla': 'Umbral, banda angosta, banda ancha y fecha de partida: "u62_n8_w70@2024-07-01" es banda de 8 % bajo el precio mientras el precio esté hasta en el 62 % de abajo del rango visto y de 70 % si está más arriba, sin poner niveles hasta el 2024-07-01. El 99 % de los niveles va en la banda y el resto parejo; los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['u58_n6_w70@2022-09-20', 'u58_n6_w70@2023-06-05', 'u58_n6_w70@2024-01-02', 'u58_n6_w70@2024-07-01', 'u58_n6_w70@2025-01-02', 'u58_n6_w70@2025-07-01', 'u58_n8_w70@2022-09-20', 'u58_n8_w70@2023-06-05', 'u58_n8_w70@2024-01-02', 'u58_n8_w70@2024-07-01', 'u58_n8_w70@2025-01-02', 'u58_n8_w70@2025-07-01', 'u58_n10_w70@2022-09-20', 'u58_n10_w70@2023-06-05', 'u58_n10_w70@2024-01-02', 'u58_n10_w70@2024-07-01', 'u58_n10_w70@2025-01-02', 'u58_n10_w70@2025-07-01', 'u60_n6_w70@2022-09-20', 'u60_n6_w70@2023-06-05', 'u60_n6_w70@2024-01-02', 'u60_n6_w70@2024-07-01', 'u60_n6_w70@2025-01-02', 'u60_n6_w70@2025-07-01', 'u60_n8_w70@2022-09-20', 'u60_n8_w70@2023-06-05', 'u60_n8_w70@2024-01-02', 'u60_n8_w70@2024-07-01', 'u60_n8_w70@2025-01-02', 'u60_n8_w70@2025-07-01', 'u60_n10_w70@2022-09-20', 'u60_n10_w70@2023-06-05', 'u60_n10_w70@2024-01-02', 'u60_n10_w70@2024-07-01', 'u60_n10_w70@2025-01-02', 'u60_n10_w70@2025-07-01', 'u62_n6_w70@2022-09-20', 'u62_n6_w70@2023-06-05', 'u62_n6_w70@2024-01-02', 'u62_n6_w70@2024-07-01', 'u62_n6_w70@2025-01-02', 'u62_n6_w70@2025-07-01', 'u62_n8_w70@2022-09-20', 'u62_n8_w70@2023-06-05', 'u62_n8_w70@2024-01-02', 'u62_n8_w70@2024-07-01', 'u62_n8_w70@2025-01-02', 'u62_n8_w70@2025-07-01', 'u62_n10_w70@2022-09-20', 'u62_n10_w70@2023-06-05', 'u62_n10_w70@2024-01-02', 'u62_n10_w70@2024-07-01', 'u62_n10_w70@2025-01-02', 'u62_n10_w70@2025-07-01', 'u63_n6_w70@2022-09-20', 'u63_n6_w70@2023-06-05', 'u63_n6_w70@2024-01-02', 'u63_n6_w70@2024-07-01', 'u63_n6_w70@2025-01-02', 'u63_n6_w70@2025-07-01', 'u63_n8_w70@2022-09-20', 'u63_n8_w70@2023-06-05', 'u63_n8_w70@2024-01-02', 'u63_n8_w70@2024-07-01', 'u63_n8_w70@2025-01-02', 'u63_n8_w70@2025-07-01', 'u63_n10_w70@2022-09-20', 'u63_n10_w70@2023-06-05', 'u63_n10_w70@2024-01-02', 'u63_n10_w70@2024-07-01', 'u63_n10_w70@2025-01-02', 'u63_n10_w70@2025-07-01', 'u64_n6_w70@2022-09-20', 'u64_n6_w70@2023-06-05', 'u64_n6_w70@2024-01-02', 'u64_n6_w70@2024-07-01', 'u64_n6_w70@2025-01-02', 'u64_n6_w70@2025-07-01', 'u64_n8_w70@2022-09-20', 'u64_n8_w70@2023-06-05', 'u64_n8_w70@2024-01-02', 'u64_n8_w70@2024-07-01', 'u64_n8_w70@2025-01-02', 'u64_n8_w70@2025-07-01', 'u64_n10_w70@2022-09-20', 'u64_n10_w70@2023-06-05', 'u64_n10_w70@2024-01-02', 'u64_n10_w70@2024-07-01', 'u64_n10_w70@2025-01-02', 'u64_n10_w70@2025-07-01', 'u65_n6_w70@2022-09-20', 'u65_n6_w70@2023-06-05', 'u65_n6_w70@2024-01-02', 'u65_n6_w70@2024-07-01', 'u65_n6_w70@2025-01-02', 'u65_n6_w70@2025-07-01', 'u65_n8_w70@2022-09-20', 'u65_n8_w70@2023-06-05', 'u65_n8_w70@2024-01-02', 'u65_n8_w70@2024-07-01', 'u65_n8_w70@2025-01-02', 'u65_n8_w70@2025-07-01', 'u65_n10_w70@2022-09-20', 'u65_n10_w70@2023-06-05', 'u65_n10_w70@2024-01-02', 'u65_n10_w70@2024-07-01', 'u65_n10_w70@2025-01-02', 'u65_n10_w70@2025-07-01']},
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
