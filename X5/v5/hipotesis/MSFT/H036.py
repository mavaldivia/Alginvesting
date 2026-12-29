import pandas as pd

HIPOTESIS = {
    'id': 'H036',
    'activo': 'MSFT',
    'compara_con': 'H035',
    'cambio': 'Se prueba cuántos niveles se reparten (30, 45 o 90) y cada cuánto se regeneran (7, 13 o 28 días) con la banda de 40 % bajo el precio (80 % de los niveles en ella) en las seis partidas de H035 (2022-09-20, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 54 combinaciones con 10 semillas (540 corridas). '
              'Lo demás es lo de H035: A en 38 USD, factor_B en 0,5, pérdida máxima de 100 USD y nivel de riesgo 14.',
    'mecanismo': 'En H035 la banda de 40 % dejó las partidas tardías en 1,32 (2024-07-01), 0,97 (2025-01-02) y -0,31 (2025-07-01); la del 2025-07-01 fue negativa con las tres bandas. '
                 'Antes de formular esta hipótesis se miró en una semilla, con A de 38 USD y banda de 40 %, qué parámetro mueve las partidas del 2022-09-20, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01 (valor final con la base de 90 niveles y Δ de 13 días: 11.850, 9.162, 8.244, 7.759 y 3.352 USD): 45 niveles 6.883, 5.903, 6.010, 4.814 y 4.126, 150 niveles 19.084, 8.970, 6.032, 7.279 y 1.253, 250 niveles 28.821, 1.397, 1.197, 2.426 y 1.524, Δ de 3 días 9.530, 5.757, 5.333, 5.572 y 2.444, Δ de 7 días 10.099, 7.235, 6.447, 5.967 y 2.300, Δ de 28 días 10.232, 8.359, 8.779, 6.518 y 2.263 y factor_B en 0,3 9.592, 6.656, 5.499, 4.471 y 3.168. '
                 'Con la pérdida máxima en 350 USD las tres partidas más nuevas dieron 4.058, 4.375 y 3.105 USD y con A en 20 USD 5.035, 4.043 y 3.782 USD (contra 8.244, 7.759 y 3.352 de la base). '
                 'Con una semilla cada número es un indicio y no una medida; lo que se ve es que con 45 niveles la partida del 2025-07-01 sube (4.126 contra 3.352) y las de 2022 y 2024 bajan, y que con 250 niveles las de 2024 en adelante se hunden (de 1.197 a 2.426). '
                 'Los precios de partida son 242,7, 333,6, 373,0, 448,7, 427,2 y 497,3 USD; con 90 niveles entre el mínimo y el máximo visto el espacio entre niveles crece con el precio, y con 45 el doble. Una lectura posible, no medida, es que con pocos niveles hay menos OA a la vez y la pérdida máxima las cierra menos juntas en una baja; no se sabe. '
                 'La prueba mide niveles y Δ en seis partidas con 10 semillas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'No hay control de 90 niveles con Δ de 13 días y banda de 40 %: la referencia es H035 (2,66, 2,00, 1,62, 1,32, 0,97 y -0,31 por partida con esa banda, sobre los tres A). Cuenta como mejora una combinación con puntaje sobre 6,120 y 12 compras al año o más. '
                    'Mirar el promedio por partida, por niveles (30, 45 y 90) y por Δ (7, 13 y 28 días), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída y las compras. '
                    'Si alguna celda deja la partida del 2025-07-01 sobre 1 con las otras cinco sobre 1 de promedio, ese número de niveles es lo que había que probar para MSFT; si la ganadora queda en un borde (30 niveles, Δ de 7 o 28 días) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '30, 45 o 90 niveles libres, más las OA abiertas', 'inicial': 90, 'rango': (2, 250), 'opciones': [30, 45, 90]},
        'a': {'regla': 'Siempre 38 USD', 'inicial': 38.0, 'rango': (38.0, 38.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 100 USD', 'inicial': 100.0, 'rango': (100.0, 100.0)},
        'delta_h': {'regla': 'Cada 7, 13 o 28 días', 'inicial': 312.0, 'rango': (168.0, 672.0), 'opciones': [168.0, 312.0, 672.0]},
        'd': {'regla': 'Banda y fecha de partida: "b40_w80@2024-07-01" es banda de 40 % bajo el precio con 80 % de los niveles en ella y el resto parejo, sin poner niveles hasta el 2024-07-01. '
                       'Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['b40_w80@2022-09-20', 'b40_w80@2023-06-05', 'b40_w80@2024-01-02', 'b40_w80@2024-07-01', 'b40_w80@2025-01-02', 'b40_w80@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    regla, fecha = p.d.split('@')
    ancho_txt, peso_txt = regla.split('_')
    ancho = int(ancho_txt[1:]) / 100
    peso = int(peso_txt[1:]) / 100
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles)
