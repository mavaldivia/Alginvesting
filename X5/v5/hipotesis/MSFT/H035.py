import pandas as pd

HIPOTESIS = {
    'id': 'H035',
    'activo': 'MSFT',
    'compara_con': 'H034',
    'cambio': 'Se prueba una banda más ancha (20, 30 o 40 % bajo el precio, con 80 % de los niveles en ella y el resto parejo) con A de 30, 38 o 46 USD en las seis partidas de H034 (2022-09-20, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01), contra la banda de 10 % de siempre. Son 54 combinaciones con 10 semillas (540 corridas). '
              'Lo demás es la ganadora de H033 y H034: factor_B en 0,5, pérdida máxima de 100 USD, Δ de 13 días, 90 niveles al azar y nivel de riesgo 14.',
    'mecanismo': 'En H034 la referencia con USD fijos (banda de 10 %, A en 38 USD) dio 6,22 con la partida del 2022-09-20 y de 3,63 a -0,72 con las otras cinco (la cuenta se quemó en 67 a 100 % de las corridas con las partidas desde el 2024), y escalar A y la pérdida máxima por el precio no la salvó. '
                 'En GOOGL (H034) y AMZN (H034) una banda ancha (20 a 40 % y 25 a 50 %) dejó las seis partidas en positivo. '
                 'Antes de formular esta hipótesis se miró en una semilla A de 38 USD con banda de 10, 20, 30 y 40 % en cinco partidas (2022-09-20, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01): con 10 % el valor final fue de 26.075, 1.513, 1.169, 2.271 y 1.526 USD, con 20 % de 15.809, 12.624, 6.525, 7.414 y 476, con 30 % de 13.405, 10.950, 9.764, 7.930 y 2.700 y con 40 % de 11.850, 9.162, 8.244, 7.759 y 3.352. '
                 'Con A de 60 USD las bandas de 30 y 40 % dieron 12.823, 8.739, 7.146, 4.430 y 934 y 11.322, 8.645, 7.454, 5.909 y 711 USD, y con A de 90 USD 11.794, 1.197, 6.536, 5.849 y 828 y 9.710, 6.424, 6.054, 6.217 y 1.816. Con una semilla cada número es un indicio y no una medida: lo que se ve es que con banda de 30 a 40 % y A de 38 o 60 USD las partidas del 2022 al 2025-01 quedan sanas y la del 2025-07-01 (precio de 497,3 USD) rinde poco con todas; A de 30 y 46 USD no se miró antes. '
                 'Con el precio en 242,7 USD A de 38 USD es 15,7 % del precio y con 497,3 USD 7,6 %. Una lectura posible, no medida, es que con el precio alto una banda angosta junta muchas OA y la pérdida máxima las cierra juntas en una baja corta. '
                 'La prueba mide banda y A en seis partidas con 10 semillas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'No hay control de banda de 10 %: la referencia es H034 (6,22, 3,63, 0,13, -0,72, -0,44 y -0,47 por partida con A en 38 USD). Cuenta como mejora una combinación con puntaje sobre 6,120 y 12 compras al año o más. '
                    'Mirar el promedio por partida, por banda (20, 30 y 40 %) y por A (30, 38 y 46 USD), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída y las compras. '
                    'Si alguna celda deja las seis partidas sobre 2 de promedio y la quemada en 0 %, la banda ancha es lo que había que probar para MSFT; si la ganadora queda en un borde (banda de 20 o 40 %, A de 30 o 46 USD) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 90 niveles libres, más las OA abiertas', 'inicial': 90, 'rango': (2, 250)},
        'a': {'regla': 'A fijo de 30, 38 o 46 USD', 'inicial': 38.0, 'rango': (30.0, 46.0), 'opciones': [30.0, 38.0, 46.0]},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 100 USD', 'inicial': 100.0, 'rango': (100.0, 100.0)},
        'delta_h': {'regla': 'Cada 13 días', 'inicial': 312.0, 'rango': (312.0, 312.0)},
        'd': {'regla': 'Banda y fecha de partida: "b30_w80@2024-07-01" es banda de 30 % bajo el precio con 80 % de los niveles en ella y el resto parejo, sin poner niveles hasta el 2024-07-01. '
                       'Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['b20_w80@2022-09-20', 'b20_w80@2023-06-05', 'b20_w80@2024-01-02', 'b20_w80@2024-07-01', 'b20_w80@2025-01-02', 'b20_w80@2025-07-01', 'b30_w80@2022-09-20', 'b30_w80@2023-06-05', 'b30_w80@2024-01-02', 'b30_w80@2024-07-01', 'b30_w80@2025-01-02', 'b30_w80@2025-07-01', 'b40_w80@2022-09-20', 'b40_w80@2023-06-05', 'b40_w80@2024-01-02', 'b40_w80@2024-07-01', 'b40_w80@2025-01-02', 'b40_w80@2025-07-01']},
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
