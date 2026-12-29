import pandas as pd

HIPOTESIS = {
    'id': 'H034',
    'activo': 'GOOGL',
    'compara_con': 'H033',
    'cambio': 'Se prueba una banda más ancha (20, 30 o 40 % bajo el precio, con 99 % de los niveles en ella) y A más grande (9, 12 o 15 USD) en las seis partidas de H033 (2022-05-23, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 54 combinaciones con 10 semillas (540 corridas). '
              'Lo demás es la referencia de H030 a H033: 250 niveles al azar, pérdida máxima fija de 70 USD, Δ de 7 días, factor_B en 1 y nivel de riesgo 14.',
    'mecanismo': 'En H033 la referencia (banda de 10 %, A en 3,5 USD) dio 5,31 con la partida del 2022-05-23 y entre -0,22 y 1,25 con las del 2024 y 2025 (la cuenta se quemó en 97 a 100 % de las corridas con tres de ellas). '
                 'Antes de formular esta hipótesis se miró en una semilla qué parámetro mueve las partidas tardías, cambiando uno a la vez con las partidas del 2024-07-01 y 2025-01-02 (valor final con la base: 2.246 y 1.012 USD): A en 12 USD 3.013 y 9.459, factor_B en 0,25 2.549 y 4.458, 100 niveles en vez de 250 8.493 y 2.054, pérdida máxima de 140 y 250 USD 2.283 y 969 / 2.364 y 1.016, Δ de 1, 3 y 14 días 1.987 y 2.017 / 2.481 y 2.295 / 1.766 y 990, y la banda de 30 % 8.772 y 5.486. '
                 'Con una semilla y dos partidas cada número es un indicio y no una medida. Con las combinaciones de A en 3,5, 7 y 12 USD y banda de 10, 20, 30 y 40 % en cinco partidas (una semilla), A en 12 USD con banda de 20 a 40 % deja las cinco partidas entre 3.787 y 23.015 USD; A en 3,5 USD con banda de 10 % deja de 1.012 a 27.251. '
                 'Con el precio en 109,6 USD (2022-05-23) A de 12 USD es 11 % del precio y con 191,0 USD (2025-01-02) 6,3 %. Una lectura posible, no medida, es que con el precio alto hace falta más distancia entre niveles y más rango en la banda para no quedar con las OA al tope en una baja corta. '
                 'La prueba mide A y banda en seis partidas con 10 semillas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'No hay control de A en 3,5 USD y banda de 10 %: la referencia es H033 (5,31, 3,33, -0,22, -0,18, -0,19 y 1,25 por partida). Cuenta como mejora una combinación con puntaje sobre 6,232 y 12 compras al año o más. '
                    'Mirar el promedio por partida y por A (9, 12 y 15 USD) y por banda (20, 30 y 40 %), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída y las compras. '
                    'Si alguna celda deja las seis partidas sobre 2 de promedio y la quemada en 0 %, la banda ancha con A grande es lo que había que probar para GOOGL; si el mínimo sigue bajo 1, falta otro parámetro. '
                    'Si la ganadora queda en un borde (A de 9 o 15 USD, banda de 20 o 40 %) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A fijo de 9, 12 o 15 USD', 'inicial': 12.0, 'rango': (9.0, 15.0), 'opciones': [9.0, 12.0, 15.0]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 70 USD', 'inicial': 70.0, 'rango': (70.0, 70.0)},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'Banda y fecha de partida: "b30_w99@2024-07-01" es banda de 30 % bajo el precio con 99 % de los niveles en ella y el resto parejo, sin poner niveles hasta el 2024-07-01. '
                       'Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['b20_w99@2022-05-23', 'b20_w99@2023-06-05', 'b20_w99@2024-01-02', 'b20_w99@2024-07-01', 'b20_w99@2025-01-02', 'b20_w99@2025-07-01', 'b30_w99@2022-05-23', 'b30_w99@2023-06-05', 'b30_w99@2024-01-02', 'b30_w99@2024-07-01', 'b30_w99@2025-01-02', 'b30_w99@2025-07-01', 'b40_w99@2022-05-23', 'b40_w99@2023-06-05', 'b40_w99@2024-01-02', 'b40_w99@2024-07-01', 'b40_w99@2025-01-02', 'b40_w99@2025-07-01']},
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
