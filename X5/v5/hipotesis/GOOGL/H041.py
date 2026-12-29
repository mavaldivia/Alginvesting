import pandas as pd

HIPOTESIS = {
    'id': 'H041',
    'activo': 'GOOGL',
    'compara_con': 'H040',
    'cambio': 'La pérdida máxima pasa de 62 USD fijos a 59, 60, 61, 62, 63 y 64 USD y A por 8,25, 8,5 y 8,75 % del precio de la hora de actualización (mínimo 6 USD), con Δ de 5 días fijo, en las seis partidas de H040 (2022-05-23, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 108 combinaciones con 10 semillas (1.080 corridas). Lo demás es lo de H040: 250 niveles al azar, banda de 15 % bajo el precio con 99 % de los niveles en ella, factor_B en 1 y nivel de riesgo 14.',
    'mecanismo': 'En H040 Δ de 5 días con A de 8,5 % y pérdida máxima de 62 USD dejó las seis partidas positivas y sin quemadas, y quedó pendiente la pérdida máxima: con 55 USD en la comprobación de dos semillas antes de H040 la partida del 2025-01-02 se hundió a 845 y 1.001 USD. Antes de formular esta hipótesis se miró con dos semillas (la 0 y la 3; valor final en USD y peor caída, Δ de 5 días y A de 8,5 %) en las seis partidas. Con 62 USD: 33.673 y 53 % (33.149 y 62 %), 28.506 y 55 % (25.130 y 52 %), 29.100 y 61 % (23.605 y 60 %), 22.698 y 73 % (22.299 y 70 %), 21.509 y 72 % (19.812 y 70 %) y 21.587 y 45 % (20.574 y 45 %). Con 60 USD: 34.035 y 53 % (33.572 y 62 %), 28.713 y 55 % (24.849 y 52 %), 29.781 y 62 % (23.439 y 61 %), 23.428 y 74 % (22.689 y 70 %), 21.887 y 74 % (20.303 y 72 %) y 22.072 y 44 % (21.208 y 45 %). Con 58 USD la partida del 2024-07-01 queda en 987 USD y 76 % en una semilla (22.738 y 73 % en la otra), y con 56 USD en 960 y 77 % en una semilla y la del 2025-01-02 en 853 y 868 USD en las dos. Con 64 USD: 32.859 y 53 % (33.330 y 62 %), 27.761 y 54 % (25.733 y 53 %), 28.747 y 60 % (23.785 y 59 %), 22.586 y 65 % (22.159 y 70 %), 19.511 y 71 % (15.792 y 68 %) y 19.691 y 48 % (20.641 y 46 %). Con 74 USD la del 2025-01-02 queda en 13.171 y 11.898 USD y con 90 USD en 6.259 y 7.891, o sea que subir la pérdida máxima baja las partidas tardías de a poco y bajar de 58 USD las hunde. Con 60 a 62 USD el valor final es parecido, y bajo 59 USD hay un borde. Con A de 8,25 % y 62 USD: 35.305 y 55 % (33.714 y 61 %), 26.600 y 58 % (23.724 y 58 %), 28.522 y 63 % (24.766 y 60 %), 24.110 y 73 % (23.411 y 70 %), 23.125 y 73 % (21.088 y 69 %) y 22.830 y 45 % (12.476 y 61 %); con 8,75 % y 62 USD: 32.327 y 54 % (31.006 y 54 %), 25.107 y 56 % (24.128 y 55 %), 28.065 y 62 % (23.542 y 59 %), 21.601 y 68 % (19.750 y 70 %), 18.830 y 73 % (11.048 y 70 %) y 20.631 y 47 % (14.259 y 59 %). Con dos semillas cada número es un indicio y no una medida (en H040 la comprobación de dos semillas exageró una partida). Lo que se ve es que la pérdida máxima tiene un borde cerca de 58 a 59 USD y un tramo plano de 60 a 62, y que A de 8,25 % da más en 2022 y 2024 que 8,5 y 8,75 %. No se sabe por qué el borde cae ahí. No se miró OA por OA.',
    'comprobacion': 'El control es H040 (5,758 la mejor; Δ de 5 días con A de 8,5 % y pérdida máxima de 62 USD da por partida 5,86, 4,40, 4,21, 3,31, 2,84 y 3,21, promedio de 3,97) y H037 (6,868). Cuenta como mejora una combinación con puntaje sobre 6,868 y 12 compras al año o más. Mirar el promedio por pérdida máxima (59, 60, 61, 62, 63 y 64 USD) y por A (8,25, 8,5 y 8,75 %), el mínimo entre partidas de cada combinación, las corridas quemadas, el valor final y la peor caída (pesa la mitad). Si con 59 o 60 USD se queman cuentas en las partidas del 2024-07-01 o 2025-01-02, el borde está entre 59 y 61 USD y 62 queda con poco margen; si 60 y 61 USD dan promedio igual o mayor que 62 sin quemadas, el tramo plano llega hasta 60. Si la ganadora queda en un borde (pérdida máxima de 59 o 64 USD, A de 8,25 u 8,75 %), la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre un porcentaje del precio de la hora de actualización (8,25, 8,5 u 8,75 %, mínimo 6 USD)', 'inicial': 15.0, 'rango': (6.0, 80.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 59, 60, 61, 62, 63 o 64 USD', 'inicial': 62.0, 'rango': (59.0, 64.0), 'opciones': [59.0, 60.0, 61.0, 62.0, 63.0, 64.0]},
        'delta_h': {'regla': 'Cada 5 días', 'inicial': 120.0, 'rango': (120.0, 120.0)},
        'd': {'regla': 'Porcentaje y fecha de partida: "p0_k850@2024-07-01" es A de 8,5 % del precio de la hora de actualización (mínimo 6 USD), sin poner niveles hasta el 2024-07-01. La banda es de 15 % bajo el precio con 99 % de los niveles en ella y el resto parejo; los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['p0_k825@2022-05-23', 'p0_k825@2023-06-05', 'p0_k825@2024-01-02', 'p0_k825@2024-07-01', 'p0_k825@2025-01-02', 'p0_k825@2025-07-01', 'p0_k850@2022-05-23', 'p0_k850@2023-06-05', 'p0_k850@2024-01-02', 'p0_k850@2024-07-01', 'p0_k850@2025-01-02', 'p0_k850@2025-07-01', 'p0_k875@2022-05-23', 'p0_k875@2023-06-05', 'p0_k875@2024-01-02', 'p0_k875@2024-07-01', 'p0_k875@2025-01-02', 'p0_k875@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.15
PESO = 0.99
A_MIN = 6.0


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    regla, fecha = p.d.split('@')
    piso_txt, k_txt = regla.split('_')
    piso = float(piso_txt[1:])
    k = int(k_txt[1:]) / 10000
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return None
    ancho = ANCHO
    peso = PESO
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    # Con el precio bajo el piso A vale 20 USD; sobre el piso, un porcentaje del precio de esta hora.
    if e.precio > piso:
        return Ajuste(niveles=niveles, a=max(A_MIN, round(k * e.precio, 2)))
    return Ajuste(niveles=niveles, a=20.0)
