import pandas as pd

HIPOTESIS = {
    'id': 'H035',
    'activo': 'GOOGL',
    'compara_con': 'H034',
    'cambio': 'Se prueba A entre 18 y 24 USD (18, 20 y 24) con una banda de 15, 20 o 25 % bajo el precio (99 % de los niveles en ella) en las seis partidas de H034 (2022-05-23, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 54 combinaciones con 10 semillas (540 corridas). '
              'Lo demás es lo de H034: 250 niveles al azar, pérdida máxima fija de 70 USD, Δ de 7 días, factor_B en 1 y nivel de riesgo 14.',
    'mecanismo': 'En H034 A subió el puntaje en cada paso (de 0,59 con 9 USD a 2,07 con 12 y 2,55 con 15) y la ganadora quedó en A de 15 USD, el borde de lo probado; la banda de 20 % le fue mejor que la de 40 % (1,99 contra 1,49 de promedio). '
                 'Antes de formular esta hipótesis se miró en una semilla A de 15, 20 y 30 USD con banda de 15, 20 y 25 % en cinco partidas (2022-05-23, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01): con A de 15 USD y banda de 15 % el valor final fue de 25.347, 23.208, 12.853, 12.259 y 8.935 USD, con A de 20 USD y banda de 15 % de 28.055, 29.958, 21.069, 18.740 y 11.010, con banda de 20 % de 24.867, 27.845, 18.324, 17.830 y 9.124 y con banda de 25 % de 21.106, 24.579, 16.563, 17.301 y 9.289 USD. '
                 'Con A de 30 USD y banda de 15 % cayó a 26.019, 11.850, 7.123, 2.965 y 2.279 USD y con 25 % a 20.615, 19.699, 10.834, 11.058 y 3.000. '
                 'Con una semilla cada número es un indicio y no una medida: lo que se ve es que A en 20 USD queda sobre los 9.000 USD en las cinco partidas con las tres bandas y que A en 30 USD ya no sirve con banda de 15 %. '
                 'Con el precio en 109,6 USD (2022-05-23) A de 20 USD es 18 % del precio y con 191,0 USD (2025-01-02) 10,5 %. Una lectura posible, no medida, es que hay un A donde la OA queda lo bastante lejos para sobrevivir una baja corta y lo bastante cerca para que se compre seguido, y que está entre 15 y 30 USD. '
                 'La prueba mide A y banda en seis partidas con 10 semillas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'No hay control de A en 15 USD: la referencia es H034 (4,290 con A en 15 USD, banda de 20 % y partida del 2022-05-23, 10 semillas; de 0,42 a 3,25 por partida con banda de 20 %). Cuenta como mejora una combinación con puntaje sobre 6,232 y 12 compras al año o más. '
                    'Mirar el promedio por partida, por A (18, 20 y 24 USD) y por banda (15, 20 y 25 %), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída y las compras. '
                    'Si la ganadora queda en un borde (A de 18 o 24 USD, banda de 15 o 25 %) la siguiente lo pasa; si la partida del 2025-07-01 sigue bajo 1, falta otro parámetro (la pérdida máxima o el Δ).',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A fijo de 18, 20 o 24 USD', 'inicial': 20.0, 'rango': (18.0, 24.0), 'opciones': [18.0, 20.0, 24.0]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 70 USD', 'inicial': 70.0, 'rango': (70.0, 70.0)},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'Banda y fecha de partida: "b20_w99@2024-07-01" es banda de 20 % bajo el precio con 99 % de los niveles en ella y el resto parejo, sin poner niveles hasta el 2024-07-01. '
                       'Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['b15_w99@2022-05-23', 'b15_w99@2023-06-05', 'b15_w99@2024-01-02', 'b15_w99@2024-07-01', 'b15_w99@2025-01-02', 'b15_w99@2025-07-01', 'b20_w99@2022-05-23', 'b20_w99@2023-06-05', 'b20_w99@2024-01-02', 'b20_w99@2024-07-01', 'b20_w99@2025-01-02', 'b20_w99@2025-07-01', 'b25_w99@2022-05-23', 'b25_w99@2023-06-05', 'b25_w99@2024-01-02', 'b25_w99@2024-07-01', 'b25_w99@2025-01-02', 'b25_w99@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    regla, fecha = p.d.split('@')
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return None
    ancho_txt, peso_txt = regla.split('_')
    ancho = int(ancho_txt[1:]) / 100
    peso = int(peso_txt[1:]) / 10 ** (len(peso_txt) - 1)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles)
