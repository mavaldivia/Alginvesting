import pandas as pd

HIPOTESIS = {
    'id': 'H041',
    'activo': 'AMZN',
    'compara_con': 'H040',
    'cambio': 'A pasa de 15 USD fijo a 14,5, 15, 15,5, 16 o 16,5 USD y el reloj de los niveles de 3 días a 3 o 4 días, con la pérdida máxima base en 85 USD (74 USD dentro de la mitad de arriba del rango visto), la banda de 6 % bajo el precio hasta el 86 u 88 % de abajo del rango visto y de 30 % arriba, en las seis partidas de H040 (2022-12-20, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 120 combinaciones con 10 semillas (1.200 corridas). Lo demás es lo de H040: 250 niveles al azar con el 99,5 % en la banda, factor_B en 0,1 y nivel de riesgo 14.',
    'mecanismo': 'En H040 A de 15 USD y Δ de 3 días quedaron fijos, y la lección de H040 deja pendiente Δ de 2 a 6 días y A de 12 a 18 USD con umbral de 86 % y banda de 6 %. Antes de formular esta hipótesis se miró con dos semillas (la 0 y la 3; valor final en USD y peor caída, umbral de 86 %, banda de 6 %, ancha de 30 %, pérdida máxima de 85 USD) en las partidas del 2022-12-20, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01. Con A de 15 USD y Δ de 3 días: 45.792 y 55 % (42.425 y 57 %), 33.890 y 70 % (33.493 y 66 %), 23.702 y 71 % (25.541 y 69 %), 20.590 y 73 % (21.682 y 70 %) y 17.919 y 45 % (21.013 y 41 %). Con A de 14 USD y Δ de 3 días la partida del 2024-01-02 queda en 1.891 y 1.847 USD con caída de 65 y 64 %, y con 13 y 12 USD en 2.525 y 2.416 y en 2.255 y 2.245; con 14,5 USD en 2.031 y 33.404 USD (una semilla se hunde y la otra no). Con A de 15,5 USD: 39.187 y 61 % (36.634 y 62 %), 34.037 y 70 % (32.097 y 66 %), 23.641 y 71 % (25.138 y 70 %), 20.616 y 74 % (22.003 y 70 %) y 14.563 y 46 % (21.026 y 41 %); con 16 USD 38.605 y 61 % (35.776 y 62 %), 33.225 y 67 % (31.080 y 66 %), 23.184 y 72 % (24.462 y 70 %), 18.256 y 73 % (20.797 y 72 %) y 13.411 y 49 % (20.164 y 44 %). Con A de 17 y 18 USD la partida del 2025-01-02 queda en 870 y 676 USD en una semilla (20.464 y 18.529 en la otra), y con 16,5 USD en 15.535 y 20.859. Con Δ de 4 días y A de 15 USD: 46.254 y 61 % (44.436 y 62 %), 28.818 y 65 % (30.897 y 62 %), 24.962 y 73 % (26.314 y 70 %), 13.891 y 73 % (17.900 y 70 %) y 13.137 y 49 % (15.907 y 44 %); con 14 USD la partida del 2024-01-02 queda en 29.649 y 29.345 USD (no se hunde como con Δ de 3 días), con 15,5 USD la del 2022-12-20 en 40.135 y 3.422 USD y con 16 USD en 29.590 y 42.809. Con Δ de 2 días (A de 15 USD): 34.681 y 70 %, 29.467 y 69 %, 24.222 y 73 %, 14.673 y 71 % y 12.002 y 48 % en la semilla 0; con Δ de 5 días la partida del 2025-01-02 queda en 802 USD en una semilla (21.144 en la otra). Con dos semillas cada número es un indicio y no una medida. Lo que se ve es que con Δ de 3 días A de 15 USD queda justo sobre un borde (14,5 USD hunde una semilla y 14 las dos) y que otro borde está sobre 16,5 USD (con 17 y 18 se hunde una semilla en la partida del 2025-01-02), y que el borde de abajo se mueve con Δ (con 4 días 14 USD no se hunde). No se sabe por qué cae ahí. No se miró OA por OA.',
    'comprobacion': 'El control es H030 (9,829) y H040 (9,473; con A de 15 USD, Δ de 3 días, pérdida máxima de 86 USD y umbral de 88 %). Cuenta como mejora una combinación con puntaje sobre 9,829 y 12 compras al año o más. Mirar el promedio por A (14,5, 15, 15,5, 16 y 16,5 USD), por Δ (3 y 4 días) y por umbral (86 y 88 %), el promedio por partida, el mínimo entre partidas de cada combinación, las cuentas hundidas (valor final bajo 3.000 USD) por A y por Δ, el valor final y la peor caída (pesa la mitad). Si con 14,5 USD y Δ de 3 días se hunde la partida del 2024-01-02 en parte de las 10 semillas y con Δ de 4 días no, el borde de A depende de Δ; si 15 y 15,5 USD no hunden ninguna cuenta, el piso de A en AMZN está entre 14,5 y 15 USD con Δ de 3 días. Si la ganadora queda en un borde (A de 14,5 o 16,5 USD, Δ de 4 días), la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 14,5, 15, 15,5, 16 o 16,5 USD', 'inicial': 15.0, 'rango': (14.5, 16.5), 'opciones': [14.5, 15.0, 15.5, 16.0, 16.5]},
        'factor_b': {'regla': 'Siempre 0,1', 'inicial': 0.1, 'rango': (0.1, 0.1)},
        'perdida_max': {'regla': 'Pérdida máxima base de 85 USD fuera de la mitad de arriba del rango visto; dentro vale 74 USD',
                        'inicial': 85.0, 'rango': (74.0, 85.0)},
        'delta_h': {'regla': 'Cada 3 o 4 días', 'inicial': 72.0, 'rango': (72.0, 96.0), 'opciones': [72.0, 96.0]},
        'd': {'regla': 'Umbral, banda angosta, banda ancha y fecha de partida: "u88_b6_w30@2024-07-01" es banda de 6 % bajo el precio mientras el precio esté hasta en el 88 % de abajo del rango visto y de 30 % si está más arriba, sin poner niveles hasta el 2024-07-01. El 99,5 % de los niveles va en la banda y el resto parejo, al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['u86_b6_w30@2022-12-20', 'u86_b6_w30@2023-06-05', 'u86_b6_w30@2024-01-02', 'u86_b6_w30@2024-07-01', 'u86_b6_w30@2025-01-02', 'u86_b6_w30@2025-07-01', 'u88_b6_w30@2022-12-20', 'u88_b6_w30@2023-06-05', 'u88_b6_w30@2024-01-02', 'u88_b6_w30@2024-07-01', 'u88_b6_w30@2025-01-02', 'u88_b6_w30@2025-07-01']},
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
    umbral_txt, banda_txt, alta_txt = regla.split('_')
    umbral = int(umbral_txt[1:]) / 100
    pos = _posicion(e)
    # Con el precio abajo en el rango visto (posición hasta el umbral) la banda es angosta; arriba, ancha.
    ancho = int(banda_txt[1:]) / 100 if (pos is not None and pos <= umbral) else int(alta_txt[1:]) / 100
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
