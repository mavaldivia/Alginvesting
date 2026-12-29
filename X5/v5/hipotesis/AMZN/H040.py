import pandas as pd

HIPOTESIS = {
    'id': 'H040',
    'activo': 'AMZN',
    'compara_con': 'H039',
    'cambio': 'La pérdida máxima base (fuera de la mitad de arriba del rango visto; dentro vale 74/85 de ese valor) pasa de 85 USD fijo a 84, 85, 86, 88, 90 o 95 USD, con la banda de 6 % bajo el precio hasta el 86 u 88 % de abajo del rango visto y de 30 % arriba, en las seis partidas de H039 (2022-12-20, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 72 combinaciones con 10 semillas (720 corridas). Lo demás es lo de H039: 250 niveles con el 99,5 % en la banda y el resto parejo, al azar, A de 15 USD, factor_B de 0,1, Δ de 3 días y nivel de riesgo 14.',
    'mecanismo': 'En H039 la pérdida máxima quedó en 85 USD fija y no se movió. La mejor de AMZN, H030, la tiene en ese valor. Antes de formular esta hipótesis se miró con dos semillas (valor final en USD y peor caída, primero la semilla 0 y después la 3) en las partidas del 2022-12-20, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01, con umbral de 87 %, banda de 6 % y ancha de 30 %. Con 85 USD: 45.838 y 55 % (42.447 y 57 %), 30.623 y 68 % (31.421 y 69 %), 22.773 y 71 % (24.450 y 69 %), 17.379 y 73 % (21.598 y 70 %) y 14.921 y 45 % (21.028 y 40 %). Con 70 USD la partida del 2024-01-02 se hunde en las dos semillas (1.940 y 1.908 USD), igual que con 75 USD (1.989 y 1.996); con 80 y 82 USD se hunde en una semilla (2.056 y 2.251 USD) y la del 2025-01-02 en una semilla (860 y 911 USD). Con 88 USD: 45.721 y 54 % (42.236 y 56 %), 30.309 y 66 % (29.911 y 65 %), 22.154 y 69 % (23.851 y 66 %), 16.462 y 72 % (21.429 y 67 %) y 14.047 y 44 % (16.759 y 40 %); con 90 USD 45.908, 30.114, 18.309, 15.943 y 13.657 USD con la semilla 0 y caída de 44 a 70 %; con 95 USD 45.230 y 52 % (41.448 y 54 %), 29.005 y 62 % (28.300 y 60 %), 15.952 y 65 % (19.736 y 63 %), 14.540 y 67 % (16.211 y 64 %) y 12.464 y 43 % (15.089 y 37 %); con 100 USD 42.892 y 51 % (40.818 y 52 %) y las de 2024 y 2025 de 11.573 a 27.791 USD. Con 105, 120 y 150 USD el valor baja más (22.313 USD con 150 en la de 2022). También se miró el ancho de la banda ancha con 85 USD: con 15 y 20 % las partidas del 2024-07-01 y 2025-01-02 se hunden (de 671 a 1.343 USD en una o las dos semillas), con 30, 40 y 45 % quedan parecidas y con 60 % baja algo (44.892 y 39.942 USD en la de 2022, 29.449 y 27.510 en la del 2024-01-02), así que 30 % queda donde está. Con dos semillas cada número es un indicio y no una medida. Lo que se ve es que 85 USD queda justo sobre un borde (de 82 a 85 USD la semilla 0 de las partidas del 2024-01-02 y 2025-01-02 pasa de 2.251 y 911 USD a 30.623 y 17.379 USD) y que subir la pérdida máxima a 95 USD baja la caída de 2 a 9 puntos pero cuesta de 5 a 30 % de valor final en las partidas de 2024 y 2025. No se miró OA por OA.',
    'comprobacion': 'El control es H030 (9,829 con pérdida máxima de 85 USD) y H039 (9,618; por partida con banda de 6 % y umbral de 86 y 88 %: 9,50, 6,76, 5,60, 4,38, 3,26 y 3,35 en promedio). Cuenta como mejora una combinación con puntaje sobre 9,829 y 12 compras al año o más. Mirar el promedio por pérdida máxima (84, 85, 86, 88, 90 y 95 USD), por umbral (86 y 88 %) y por partida, el mínimo entre partidas, las corridas quemadas y las partidas hundidas (valor final bajo 3.000 USD), el valor final y la peor caída (pesa la mitad). Si con 84 USD se hunden partidas y con 86 USD y más no, el borde está entre 84 y 85 USD y 85 queda justo sobre él; si con 90 o 95 USD el promedio de las seis partidas baja menos de 10 % y la caída baja, vale la pena aunque el puntaje de la ganadora no pase a H030. Si la ganadora queda en un borde (pérdida máxima de 84 o 95 USD, umbral de 86 u 88 %), la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 15 USD', 'inicial': 15.0, 'rango': (15.0, 15.0)},
        'factor_b': {'regla': 'Siempre 0,1', 'inicial': 0.1, 'rango': (0.1, 0.1)},
        'perdida_max': {'regla': 'Pérdida máxima base de 84, 85, 86, 88, 90 o 95 USD fuera de la mitad de arriba del rango visto; dentro vale 74/85 de ese valor, nunca bajo 60 USD',
                        'inicial': 85.0, 'rango': (60.0, 95.0), 'opciones': [84.0, 85.0, 86.0, 88.0, 90.0, 95.0]},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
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
