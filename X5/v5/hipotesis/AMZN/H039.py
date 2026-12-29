import pandas as pd

HIPOTESIS = {
    'id': 'H039',
    'activo': 'AMZN',
    'compara_con': 'H038',
    'cambio': 'Se afina el umbral de posición de H038 (el ancho de la banda es angosto mientras el precio esté hasta en cierto porcentaje de abajo del rango visto, y de 30 % arriba) a 86, 88, 89 y 90 % y la banda angosta a 4, 5, 6 y 7 %, en las seis partidas de H038 (2022-12-20, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 96 combinaciones con 10 semillas (960 corridas). Lo demás es lo de H038: A de 15 USD, factor_B de 0,1, pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto (74 dentro), 250 niveles con el 99,5 % en la banda y el resto parejo, al azar, Δ de 3 días y nivel de riesgo 14.',
    'mecanismo': 'En H038 el puntaje subió parejo con el umbral de 70 a 85 % (promedios de 2,23, 2,43, 3,08 y 4,48 sobre seis partidas y dos anchos) y la ganadora quedó en el borde de arriba (85 %, banda de 7 %, 8,791). En la comprobación de una semilla de antes de H038, con umbral de 90 y 95 % se hundían tres de las cinco partidas. El borde entre 85 y 90 % no se había mirado. Antes de formular esta hipótesis se miró con dos semillas (valor final y peor caída en las partidas del 2022-12-20, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01): con umbral de 85 % y banda de 7 % 41.661 USD y 54 % (la otra semilla 41.005 y 54 %), 30.379 y 65 % (29.987 y 62 %), 18.215 y 71 % (19.339 y 68 %), 18.666 y 73 % (19.154 y 70 %) y 17.513 y 45 % (18.510 y 40 %); con 86 % y 7 % la partida del 2024-01-02 se hunde a 2.172 y 1.854 USD con las dos semillas; con 88 % y 7 % se hunde con una de las dos (1.931 USD); con 86 % y 5 % 39.728 y 62 % (38.445 y 62 %), 34.017 y 68 % (33.993 y 67 %), 25.376 y 72 % (27.488 y 70 %), 19.969 y 73 % (22.850 y 70 %) y 15.391 y 45 % (21.895 y 41 %); con 88 % y 5 % 39.436, 33.769, 25.685, 16.797 y 14.776 USD con la primera semilla, sin colapsos; con 89 % y 5 % la partida del 2024-07-01 queda en 1.211 y 1.219 USD y con 90 % se hunden tres de las cinco (1.211, 829 y 3.019 USD). Con dos semillas cada número es un indicio y no una medida. Lo que se ve es que el borde está entre 88 y 89 %, que la banda angosta de 5 a 6 % es más estable que la de 7 % con 86 a 88 % (no se hunde la partida del 2024-01-02), y que con 4 % no se hunde pero 88 % y 4 % da menos valor (36.525 contra 39.436 USD en la primera partida). No se sabe por qué cae justo ahí; una lectura posible, no medida, es que con umbral alto la banda angosta queda activa cuando el precio ya está cerca del máximo y se compran OA que no alcanzan a cerrar antes de una baja. No se miró OA por OA.',
    'comprobacion': 'El control es H038 (8,791; por partida con umbral de 85 % y banda de 7 %: 8,87, 5,89, 5,57, 2,87, 2,92 y 3,28) y H030 (9,829). Cuenta como mejora una combinación con puntaje sobre 9,829 y 12 compras al año o más. Mirar el promedio por umbral (86, 88, 89 y 90 %) y por banda angosta (4, 5, 6 y 7 %), cuántas celdas de partida tienen alguna semilla hundida (valor final bajo 3.000 USD) y el promedio de las tres partidas desde el 2024-07-01: si el promedio sube hasta 88 % y cae en 89 o 90 %, el borde es real; si cae antes, 85 % era lo máximo. Mirar también las compras, el valor final y la peor caída (pesa la mitad). Si la ganadora queda en un borde (umbral de 86 o 90 %, banda de 4 o 7 %) la siguiente lo pasa; con 90 % se espera que la celda se hunda.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 15 USD', 'inicial': 15.0, 'rango': (15.0, 15.0)},
        'factor_b': {'regla': 'Siempre 0,1', 'inicial': 0.1, 'rango': (0.1, 0.1)},
        'perdida_max': {'regla': 'Pérdida máxima fuera de la mitad de arriba del rango visto: siempre 85 USD; dentro vale 74/85 de ese valor, nunca bajo 60 USD',
                        'inicial': 85.0, 'rango': (60.0, 85.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Umbral, banda angosta y fecha de partida: "u88_b5@2024-07-01" es banda de 5 % bajo el precio mientras el precio esté hasta en el 88 % de abajo del rango visto y de 30 % si está más arriba, sin poner niveles hasta el 2024-07-01. '
                       'El 99,5 % de los niveles va en la banda y el resto parejo, al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['u86_b4@2022-12-20', 'u86_b4@2023-06-05', 'u86_b4@2024-01-02', 'u86_b4@2024-07-01', 'u86_b4@2025-01-02', 'u86_b4@2025-07-01', 'u86_b5@2022-12-20', 'u86_b5@2023-06-05', 'u86_b5@2024-01-02', 'u86_b5@2024-07-01', 'u86_b5@2025-01-02', 'u86_b5@2025-07-01', 'u86_b6@2022-12-20', 'u86_b6@2023-06-05', 'u86_b6@2024-01-02', 'u86_b6@2024-07-01', 'u86_b6@2025-01-02', 'u86_b6@2025-07-01', 'u86_b7@2022-12-20', 'u86_b7@2023-06-05', 'u86_b7@2024-01-02', 'u86_b7@2024-07-01', 'u86_b7@2025-01-02', 'u86_b7@2025-07-01', 'u88_b4@2022-12-20', 'u88_b4@2023-06-05', 'u88_b4@2024-01-02', 'u88_b4@2024-07-01', 'u88_b4@2025-01-02', 'u88_b4@2025-07-01', 'u88_b5@2022-12-20', 'u88_b5@2023-06-05', 'u88_b5@2024-01-02', 'u88_b5@2024-07-01', 'u88_b5@2025-01-02', 'u88_b5@2025-07-01', 'u88_b6@2022-12-20', 'u88_b6@2023-06-05', 'u88_b6@2024-01-02', 'u88_b6@2024-07-01', 'u88_b6@2025-01-02', 'u88_b6@2025-07-01', 'u88_b7@2022-12-20', 'u88_b7@2023-06-05', 'u88_b7@2024-01-02', 'u88_b7@2024-07-01', 'u88_b7@2025-01-02', 'u88_b7@2025-07-01', 'u89_b4@2022-12-20', 'u89_b4@2023-06-05', 'u89_b4@2024-01-02', 'u89_b4@2024-07-01', 'u89_b4@2025-01-02', 'u89_b4@2025-07-01', 'u89_b5@2022-12-20', 'u89_b5@2023-06-05', 'u89_b5@2024-01-02', 'u89_b5@2024-07-01', 'u89_b5@2025-01-02', 'u89_b5@2025-07-01', 'u89_b6@2022-12-20', 'u89_b6@2023-06-05', 'u89_b6@2024-01-02', 'u89_b6@2024-07-01', 'u89_b6@2025-01-02', 'u89_b6@2025-07-01', 'u89_b7@2022-12-20', 'u89_b7@2023-06-05', 'u89_b7@2024-01-02', 'u89_b7@2024-07-01', 'u89_b7@2025-01-02', 'u89_b7@2025-07-01', 'u90_b4@2022-12-20', 'u90_b4@2023-06-05', 'u90_b4@2024-01-02', 'u90_b4@2024-07-01', 'u90_b4@2025-01-02', 'u90_b4@2025-07-01', 'u90_b5@2022-12-20', 'u90_b5@2023-06-05', 'u90_b5@2024-01-02', 'u90_b5@2024-07-01', 'u90_b5@2025-01-02', 'u90_b5@2025-07-01', 'u90_b6@2022-12-20', 'u90_b6@2023-06-05', 'u90_b6@2024-01-02', 'u90_b6@2024-07-01', 'u90_b6@2025-01-02', 'u90_b6@2025-07-01', 'u90_b7@2022-12-20', 'u90_b7@2023-06-05', 'u90_b7@2024-01-02', 'u90_b7@2024-07-01', 'u90_b7@2025-01-02', 'u90_b7@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.50
PM_ZONA_REL = 74.0 / 85.0
PM_MIN = 60.0
PESO = 0.995
ANCHO_ALTO = 0.30


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    regla, fecha = p.d.split('@')
    umbral_txt, banda_txt = regla.split('_')
    umbral = int(umbral_txt[1:]) / 100
    pos = _posicion(e)
    # Con el precio abajo en el rango visto (posición hasta el umbral) la banda es angosta; arriba, ancha.
    ancho = int(banda_txt[1:]) / 100 if (pos is not None and pos <= umbral) else ANCHO_ALTO
    pm = p.perdida_max
    # El precio está en la mitad de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = max(PM_MIN, pm * PM_ZONA_REL)
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
