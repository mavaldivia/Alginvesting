import pandas as pd

HIPOTESIS = {
    'id': 'H038',
    'activo': 'NVDA',
    'compara_con': 'H034',
    'cambio': 'Se prueba una banda mucho más ancha que la de 6 % de siempre (50, 70 o 100 % bajo el precio) con 80 o 99 % de los niveles en ella, en las seis partidas de H036 (2022-01-24, 2023-09-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 36 combinaciones con 15 semillas (540 corridas). '
              'Lo demás es la ganadora de H034: A en 6 USD, factor_B en 0,7, pérdida máxima de 65 USD que baja a 40 USD en la zona de 30 % de arriba del rango visto, espera de 35 % del rango visto, Δ de 2 días, 250 niveles al azar y nivel de riesgo 14.',
    'mecanismo': 'En NVDA ni A y pérdida máxima fijas (H036) ni como porcentaje del precio (H037) arreglaron las partidas tardías: con las tres desde el 2024-07-01 las seis combinaciones de H037 dieron negativo. '
                 'En GOOGL, AMZN y MSFT una banda de 20 a 50 % dejó las partidas tardías en positivo; en NVDA la banda de 6 % se calibró con partidas de 2022. '
                 'Antes de formular esta hipótesis se miró en una semilla A de 6, 9 y 12 USD con banda de 6, 15, 30 y 50 % (80 % de los niveles en ella) en las seis partidas: con A de 6 USD y banda de 6 % el valor final fue de 36.015, 2.131, 30.696, 624, 1.004 y 2.800 USD, con 15 % de 24.515, 24.630, 20.530, 846, 1.882 y 5.937, con 30 % de 18.462, 17.020, 15.827, 654, 1.342 y 6.433 y con 50 % de 13.191, 13.279, 11.261, 9.219, 789 y 4.494. '
                 'Con A de 6 USD y banda de 70 y 100 % (80 % en ella) quedó en 11.178, 11.178, 9.526, 8.488, 4.820 y 4.305 y en 9.944, 10.094, 8.355, 7.899, 4.864 y 4.383 USD, y con 99 % de los niveles en la banda de 70 % en 12.057, 10.392, 10.502, 7.940, 6.678 y 6.206 USD. '
                 'Con una semilla cada número es un indicio y no una medida; lo que se ve es que con banda de 70 a 100 % las seis partidas quedaron sobre 4.300 USD (las dos últimas partidas de 6 USD con 6 % quedaron en 1.004 y 2.800), y que con A de 9 USD el patrón es parecido. '
                 'Los precios de partida son 22,9, 49,2, 49,0, 121,5, 136,4 y 156,5 USD, o sea A de 6 USD es el 26 % del precio de la primera y el 3,8 % de la última. '
                 'Una lectura posible, no medida, es que con el precio alto una banda angosta junta las OA en una zona y la pérdida máxima de 65 USD las cierra juntas en una baja corta. '
                 'La prueba mide banda y peso en seis partidas con 15 semillas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'No hay control de banda de 6 %: la referencia es H034 (3,324 con la partida del 2022-01-24) y los promedios por partida de H036 y H037 (de -0,9 a 1,8). Cuenta como mejora una combinación con puntaje sobre 3,324 y 12 compras al año o más. '
                    'Mirar el promedio por partida, por banda (50, 70 y 100 %) y por peso (80 y 99 %), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída y las compras. '
                    'Si alguna celda deja las seis partidas sobre 2 de promedio con 0 % quemadas, la banda ancha es lo que había que probar para NVDA; si la ganadora queda en un borde (banda de 50 o 100 %, peso de 80 o 99 %) la siguiente lo pasa; si la partida del 2025-01-02 sigue negativa, falta otro parámetro.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD; baja a 40 USD en la zona de 30 % de arriba del rango visto',
                        'inicial': 65.0, 'rango': (40.0, 65.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Banda y fecha de partida: "b70_w99@2024-07-01" es banda de 70 % bajo el precio con 99 % de los niveles en ella y el resto parejo, sin poner niveles hasta el 2024-07-01, además de la espera de 35 % del rango visto. '
                       'Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 15, 'opciones': ['b50_w80@2022-01-24', 'b50_w80@2023-09-01', 'b50_w80@2024-01-02', 'b50_w80@2024-07-01', 'b50_w80@2025-01-02', 'b50_w80@2025-07-01', 'b50_w99@2022-01-24', 'b50_w99@2023-09-01', 'b50_w99@2024-01-02', 'b50_w99@2024-07-01', 'b50_w99@2025-01-02', 'b50_w99@2025-07-01', 'b70_w80@2022-01-24', 'b70_w80@2023-09-01', 'b70_w80@2024-01-02', 'b70_w80@2024-07-01', 'b70_w80@2025-01-02', 'b70_w80@2025-07-01', 'b70_w99@2022-01-24', 'b70_w99@2023-09-01', 'b70_w99@2024-01-02', 'b70_w99@2024-07-01', 'b70_w99@2025-01-02', 'b70_w99@2025-07-01', 'b100_w80@2022-01-24', 'b100_w80@2023-09-01', 'b100_w80@2024-01-02', 'b100_w80@2024-07-01', 'b100_w80@2025-01-02', 'b100_w80@2025-07-01', 'b100_w99@2022-01-24', 'b100_w99@2023-09-01', 'b100_w99@2024-01-02', 'b100_w99@2024-07-01', 'b100_w99@2025-01-02', 'b100_w99@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.30
PM_ZONA = 40.0
ESPERA = 0.35


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    regla, fecha = p.d.split('@')
    ancho_txt, peso_txt = regla.split('_')
    ancho = int(ancho_txt[1:]) / 100
    peso = int(peso_txt[1:]) / 100
    pos = _posicion(e)
    pm = PM_ZONA if (pos is not None and pos >= 1.0 - ZONA) else p.perdida_max
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando aunque el rango visto
    # baje del umbral porque el precio subió.
    if not e.actualiza or e.ts < pd.Timestamp(fecha) or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
