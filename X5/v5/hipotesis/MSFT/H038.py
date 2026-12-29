import pandas as pd

HIPOTESIS = {
    'id': 'H038',
    'activo': 'MSFT',
    'compara_con': 'H037',
    'cambio': 'Se prueba el ancho de la banda bajo el precio (40, 55 o 70 %) cruzado con la parte de los niveles que va en ella (80 o 99 %), en las seis partidas de H037 (2022-09-20, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 36 combinaciones con 15 semillas (540 corridas). Lo demás es lo de H037: 150 niveles al azar, Δ de 13 días, A en 38 USD, factor_B en 0,5, pérdida máxima de 100 USD y nivel de riesgo 14.',
    'mecanismo': 'En H035 la banda de 20 a 40 % con 80 % de los niveles dejó las partidas del 2024-07-01 y 2025-01-02 en positivo, y la de 40 % fue la mejor en las tres partidas más nuevas, o sea que con el precio alto una banda más ancha iba mejor; no se probó más ancha de 40 % ni con más de 80 % de los niveles en ella. En H037 la partida del 2025-07-01 quedó en -0,65 de promedio. Antes de formular esta hipótesis se miró en una semilla (valor final y peor caída en las partidas del 2022-09-20, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01, con 150 niveles): con banda de 40 % y 80 % de los niveles 19.084 USD y 32 %, 8.970 y 66 %, 6.032 y 71 %, 7.279 y 66 % y 1.253 y 66 %; con 55 % y 80 % 17.857 y 34 %, 11.578 y 55 %, 7.759 y 66 %, 8.200 y 59 % y 372 y 90 %; con 55 % y 99 % 17.943 y 26 %, 12.545 y 43 %, 7.436 y 64 %, 7.529 y 60 % y 1.130 y 86 %; con 70 % y 99 % 17.818 y 26 %, 12.504 y 43 %, 7.362 y 64 %, 7.950 y 59 % y 512 y 85 %. Con una semilla cada número es un indicio y no una medida. Lo que se ve es que con banda de 55 y 70 % la partida del 2024-01-02 sube de 8.970 a entre 11.488 y 12.545 USD con la caída de 66 a 43 a 55 %, y las del 2024-07-01 y 2025-01-02 suben algo, y que la del 2025-07-01 sigue hundida (de 337 a 1.130 USD; con otra semilla de 2.056 a 3.451 con 55 y 70 %). La banda de 100 % dio los mismos números que la de 70 % en esa semilla, por eso no se cruza; no se sabe por qué, y una lectura posible, no medida, es que el mínimo visto queda dentro de la banda. La partida del 2025-07-01 parte con el precio cerca de su máximo (561 USD el 2025-07-31) y cae a 349 USD hacia junio del 2026: no se sabe si algún ancho de banda la arregla. La prueba mide ancho y peso en seis partidas con 15 semillas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'No hay control de banda de 40 % con 99 % de los niveles fuera de su propia celda: la referencia es H037 (3,17, 2,57, 2,05, 1,29, 1,32 y -0,65 por partida con banda de 40 % y 80 %, promedio de niveles y Δ; 4,131 la ganadora) y H034 (6,120). Cuenta como mejora una combinación con puntaje sobre 6,120 y 12 compras al año o más. Mirar el promedio por partida, por banda (40, 55 y 70 %) y por peso (80 y 99 %), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída y las compras. Si el promedio de la partida del 2025-07-01 pasa de -0,65 a más de 0, el ancho de la banda sirve para esa partida; si la ganadora queda en un borde (40 o 70 %, 80 o 99 %) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 150 niveles libres, más las OA abiertas', 'inicial': 150, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 38 USD', 'inicial': 38.0, 'rango': (38.0, 38.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 100 USD', 'inicial': 100.0, 'rango': (100.0, 100.0)},
        'delta_h': {'regla': 'Cada 13 días', 'inicial': 312.0, 'rango': (312.0, 312.0)},
        'd': {'regla': 'Banda, peso y fecha de partida: "b55_w99@2024-07-01" es banda de 55 % bajo el precio con 99 % de los niveles en ella y el resto parejo, sin poner niveles hasta el 2024-07-01. '
                       'Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 15, 'opciones': ['b40_w80@2022-09-20', 'b40_w80@2023-06-05', 'b40_w80@2024-01-02', 'b40_w80@2024-07-01', 'b40_w80@2025-01-02', 'b40_w80@2025-07-01', 'b40_w99@2022-09-20', 'b40_w99@2023-06-05', 'b40_w99@2024-01-02', 'b40_w99@2024-07-01', 'b40_w99@2025-01-02', 'b40_w99@2025-07-01', 'b55_w80@2022-09-20', 'b55_w80@2023-06-05', 'b55_w80@2024-01-02', 'b55_w80@2024-07-01', 'b55_w80@2025-01-02', 'b55_w80@2025-07-01', 'b55_w99@2022-09-20', 'b55_w99@2023-06-05', 'b55_w99@2024-01-02', 'b55_w99@2024-07-01', 'b55_w99@2025-01-02', 'b55_w99@2025-07-01', 'b70_w80@2022-09-20', 'b70_w80@2023-06-05', 'b70_w80@2024-01-02', 'b70_w80@2024-07-01', 'b70_w80@2025-01-02', 'b70_w80@2025-07-01', 'b70_w99@2022-09-20', 'b70_w99@2023-06-05', 'b70_w99@2024-01-02', 'b70_w99@2024-07-01', 'b70_w99@2025-01-02', 'b70_w99@2025-07-01']},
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
