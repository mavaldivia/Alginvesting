import pandas as pd

HIPOTESIS = {
    'id': 'H040',
    'activo': 'GOOGL',
    'compara_con': 'H039',
    'cambio': 'A sigue siendo un porcentaje del precio de la hora de actualización (8, 8,5 o 9 %, mínimo 6 USD) y el reloj de los niveles se mueve a Δ de 4, 5, 6 o 7 días, en las seis partidas de H039 (2022-05-23, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 72 combinaciones con 10 semillas (720 corridas). Lo demás es lo de H039: 250 niveles al azar con 99 % de ellos en la banda de 15 % bajo el precio, factor_B en 1, pérdida máxima de 62 USD y nivel de riesgo 14.',
    'mecanismo': 'En H039 A de 8 a 9,5 % del precio con Δ de 3 días sacó la partida del 2025-01-02 del negativo (2,21 con 8 %) pero bajó las de 2024 (3,55 en la del 2024-01-02 contra 5,57 con A fijo en 20 USD), y no se probó otro Δ con ese A. En H037 con A fijo en 20 USD Δ de 3 y 7 días rindieron parecido (3,90 y 3,89 de promedio). Antes de formular esta hipótesis se miró con dos semillas (valor final en USD y peor caída en las seis partidas, primero la semilla 0 y después la 3). Con A de 8 % y Δ de 3 días: 29.023 USD y 49 % (27.204 y 47 %), 29.156 y 55 % (25.969 y 49 %), 19.350 y 70 % (17.446 y 64 %), 15.860 y 70 % (15.054 y 68 %), 12.630 y 70 % (11.369 y 67 %) y 13.028 y 62 % (12.337 y 61 %). Con A de 8 % y Δ de 7 días las partidas de 2024 suben (la del 2024-01-02 de 19.350 a 32.224 USD) pero la del 2025-01-02 queda en 21.013 y 858 USD (una semilla se hunde) y la del 2025-07-01 en 8.680 y 5.252 USD. Con A de 8,5 % y Δ de 5 días: 33.673 y 53 % (33.149 y 62 %), 28.506 y 55 % (25.130 y 52 %), 29.100 y 61 % (23.605 y 60 %), 22.698 y 73 % (22.299 y 70 %), 21.509 y 72 % (19.812 y 70 %) y 21.587 y 45 % (20.574 y 45 %): las seis partidas con las dos semillas quedan sobre 19.800 USD, que no pasó con ningún otro Δ probado con ese A. Con Δ de 10 días las partidas del 2025-01-02 y 2025-07-01 se hunden (de 769 a 3.111 USD con 8 % y de 776 a 2.515 USD con 8,5 %), con Δ de 14 días y 8 % también la del 2024-07-01 (3.110 y 3.666 USD), y con Δ de 4 días y 8,5 % la del 2025-07-01 baja a 3.104 y 3.155 USD. Con A fijo en 20 USD y Δ de 1 y 2 días se hunde la partida del 2024-01-02 (de 1.721 a 1.819 USD en una o las dos semillas) y con nivel de riesgo de 7 y 10 la del 2025-01-02 queda en 1.274 a 1.328 USD igual que con 14. Con dos semillas cada número es un indicio y no una medida. Lo que se ve es que Δ de 5 días con A de 8,5 % es la única combinación probada que deja las seis partidas sobre 19.800 USD con las dos semillas, y que con 8 y 9 % el mismo Δ las deja sobre 11.000 USD salvo una semilla de la partida del 2024-07-01 con 8 % (972 USD). No se sabe por qué Δ de 5 días sirve y los de 4 y 6 días no. No se miró OA por OA.',
    'comprobacion': 'El control es H037 (6,868 con A fijo en 20 USD y Δ de 3 días; por partida 5,92, 4,91, 5,57, 3,46, 0,10 y 2,73) y H039 (5,508 con A de 8 % y Δ de 3 días; 5,60, 4,95, 3,55, 2,96, 2,21 y 2,40). Cuenta como mejora una combinación con puntaje sobre 6,868 y 12 compras al año o más. Mirar el promedio por Δ (4, 5, 6 y 7 días), por porcentaje de A (8, 8,5 y 9 %) y por partida, el mínimo entre las seis partidas de cada combinación, las corridas quemadas, la peor caída (pesa la mitad) y las compras. Si Δ de 5 días da un promedio sobre 2,52 (el de H039 con las tres partidas desde el 2024-07-01) y ninguna partida negativa, la regla sirve para las partidas tardías de GOOGL aunque la ganadora no pase 6,868, porque la ganadora sale casi siempre de la partida de 2022. Si la ganadora queda en un borde (Δ de 4 o 7 días, A de 8 o 9 %), la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre un porcentaje del precio de la hora de actualización (8, 8,5 o 9 %, mínimo 6 USD)', 'inicial': 15.0, 'rango': (6.0, 80.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Siempre 62 USD', 'inicial': 62.0, 'rango': (62.0, 62.0)},
        'delta_h': {'regla': 'Cada 4, 5, 6 o 7 días', 'inicial': 120.0, 'rango': (96.0, 168.0), 'opciones': [96.0, 120.0, 144.0, 168.0]},
        'd': {'regla': 'Porcentaje y fecha de partida: "p0_k85@2024-07-01" es A de 8,5 % del precio de la hora de actualización (mínimo 6 USD), sin poner niveles hasta el 2024-07-01. La banda es de 15 % bajo el precio con 99 % de los niveles en ella y el resto parejo. Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['p0_k80@2022-05-23', 'p0_k80@2023-06-05', 'p0_k80@2024-01-02', 'p0_k80@2024-07-01', 'p0_k80@2025-01-02', 'p0_k80@2025-07-01', 'p0_k85@2022-05-23', 'p0_k85@2023-06-05', 'p0_k85@2024-01-02', 'p0_k85@2024-07-01', 'p0_k85@2025-01-02', 'p0_k85@2025-07-01', 'p0_k90@2022-05-23', 'p0_k90@2023-06-05', 'p0_k90@2024-01-02', 'p0_k90@2024-07-01', 'p0_k90@2025-01-02', 'p0_k90@2025-07-01']},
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
    k = int(k_txt[1:]) / 1000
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
