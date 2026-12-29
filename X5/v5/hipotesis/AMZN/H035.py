import pandas as pd

HIPOTESIS = {
    'id': 'H035',
    'activo': 'AMZN',
    'compara_con': 'H034',
    'cambio': 'Se prueba una banda entre las de H034 (28, 30 o 33 % bajo el precio, con 99,5 % de los niveles en ella) con A de 12, 15 o 19 USD en las seis partidas de H034 (2022-12-20, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 54 combinaciones con 10 semillas (540 corridas). '
              'Lo demás es lo de H034: 250 niveles al azar, factor_B en 0,1, pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto y 74 USD dentro, Δ de 3 días y nivel de riesgo 14.',
    'mecanismo': 'En H034 la banda de 25 % dio la partida del 2025-01-02 en 0,02 de promedio y la de 35 % en 0,76; la de 25 % ganó en las otras cinco partidas (4,23, 3,55, 2,60, 1,36 y 1,62 contra 3,32, 2,86, 2,02, 1,24 y 1,39 con 35 %). '
                 'Antes de formular esta hipótesis se miró en una semilla A de 8, 11 y 15 USD con banda de 12, 20 y 30 % en cinco partidas (2022-12-20, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01): con A de 15 USD y banda de 12 % el valor final fue de 35.671, 25.405, 909, 631 y 9.368 USD, con 20 % de 25.576, 19.067, 14.029, 688 y 8.895 y con 30 % de 21.092, 16.304, 11.242, 11.298 y 9.657 USD. '
                 'Con A de 8 USD la banda de 30 % dio 17.904, 13.548, 8.789, 10.442 y 10.127 y con 11 USD 18.408, 14.096, 9.414, 10.203 y 9.881 USD; con banda de 12 o 20 % y A de 8 u 11 USD las partidas del 2024-07-01 y 2025-01-02 quedaron entre 641 y 1.195 USD salvo una (10.730 USD). '
                 'Con una semilla cada número es un indicio y no una medida: lo que se ve es que con 30 % las cinco partidas quedan sobre 8.700 USD con los tres A y que con las bandas de 12 y 20 % la partida del 2025-01-02 queda en la cuenta casi inicial (unos 600 a 1.200 USD). '
                 'Con el precio en 84,8 USD (2022-12-20) A de 15 USD es 17,7 % del precio y con 219,2 USD (2025-07-01) 6,8 %. Una lectura posible, no medida, es que una banda angosta junta las OA con el precio alto y la pérdida máxima las cierra juntas en una baja corta; no se sabe por qué el umbral queda entre 25 y 30 %. '
                 'La prueba mide banda y A en seis partidas con 10 semillas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'No hay control de banda de 25 %: la referencia es H034 (4,220 con A en 15 USD, banda de 25 % y partida del 2022-12-20; de 0,02 a 4,23 por partida con banda de 25 %). Cuenta como mejora una combinación con puntaje sobre 9,829 y 12 compras al año o más. '
                    'Mirar el promedio por partida, por banda (28, 30 y 33 %) y por A (12, 15 y 19 USD), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída y las compras. '
                    'Si alguna celda deja las seis partidas sobre 1 de promedio con 0 % quemadas y sube la partida del 2025-01-02 sobre 1, la banda de 30 % es lo que había que probar; si la ganadora queda en un borde (banda de 28 o 33 %, A de 12 o 19 USD) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A fijo de 12, 15 o 19 USD', 'inicial': 15.0, 'rango': (12.0, 19.0), 'opciones': [12.0, 15.0, 19.0]},
        'factor_b': {'regla': 'Siempre 0,1', 'inicial': 0.1, 'rango': (0.1, 0.1)},
        'perdida_max': {'regla': 'Pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto; dentro vale 74 USD',
                        'inicial': 85.0, 'rango': (74.0, 85.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Ancho de la banda y fecha de partida: "p30@2024-07-01" es banda de 30 % bajo el precio, sin poner niveles hasta el 2024-07-01. '
                       'El 99,5 % de los niveles va en la banda y el resto parejo, al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['p28@2022-12-20', 'p28@2023-06-05', 'p28@2024-01-02', 'p28@2024-07-01', 'p28@2025-01-02', 'p28@2025-07-01', 'p30@2022-12-20', 'p30@2023-06-05', 'p30@2024-01-02', 'p30@2024-07-01', 'p30@2025-01-02', 'p30@2025-07-01', 'p33@2022-12-20', 'p33@2023-06-05', 'p33@2024-01-02', 'p33@2024-07-01', 'p33@2025-01-02', 'p33@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.50
PM_ZONA = 74.0
PESO = 0.995


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    banda_txt, fecha = p.d.split('@')
    ancho = int(banda_txt[1:]) / 100
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = PM_ZONA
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
