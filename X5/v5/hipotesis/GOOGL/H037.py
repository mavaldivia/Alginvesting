import pandas as pd

HIPOTESIS = {
    'id': 'H037',
    'activo': 'GOOGL',
    'compara_con': 'H036',
    'cambio': 'Se prueba la pérdida máxima fija en 55, 62 o 70 USD cruzada con Δ de 3, 5 o 7 días, con 250 niveles, A en 20 USD, factor_B en 1 y la banda de 15 % bajo el precio (99 % de los niveles en ella), en las seis partidas de H036 (2022-05-23, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 54 combinaciones con 10 semillas (540 corridas). Lo demás es lo de H036: nivel de riesgo 14.',
    'mecanismo': 'En H036 el puntaje subió con más niveles (2,50, 2,94 y 3,23 con 100, 150 y 250) y con menos pérdida máxima (3,33 con 70 USD contra 2,44 con 100), y la ganadora quedó en los dos bordes (250 niveles y 70 USD). La ficha deja 250 niveles como tope y 55 USD como piso de la pérdida máxima. Antes de formular esta hipótesis se miró en una semilla (valor final y peor caída en las partidas del 2022-05-23, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01): con Δ de 3 días y 55 USD 37.813 USD y 51 %, 24.202 y 58 %, 18.175 y 77 %, 1.311 y 64 % y 13.527 y 51 %; con Δ de 3 días y 70 USD 30.979 y 50 %, 27.076 y 53 %, 21.386 y 63 %, 1.326 y 63 % y 15.142 y 48 %; con Δ de 7 días y 55 USD 28.666 y 61 %, 33.790 y 64 %, 22.394 y 68 %, 910 y 74 % y 11.255 y 56 %; con Δ de 7 días y 70 USD 28.055 y 56 %, 29.958 y 60 %, 21.069 y 59 %, 18.740 y 74 % y 11.010 y 62 %. Con una semilla cada número es un indicio y no una medida. Lo que se ve es que 8 de las 45 celdas probadas (tres Δ por tres pérdidas máximas por cinco partidas) terminan bajo 1.400 USD, siete de ellas con la partida del 2025-01-02 y una con la del 2024-07-01, y que con Δ de 3 días el valor final de la partida del 2022-05-23 sube de 28.055 a 30.979 USD (con 70 USD) y a 37.813 (con 55 USD). En H036 la partida del 2025-01-02 con 70 USD sí dio 18.740 USD con la misma semilla y Δ de 7 días, o sea que una celda de una semilla puede ser un tropiezo y no la regla. Una lectura posible, no medida, es que con Δ más corto los niveles siguen más de cerca al precio y por eso cambia dónde queda cada OA; no se miró OA por OA. La prueba mide pérdida máxima y Δ en seis partidas con 10 semillas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'No hay control de Δ de 7 días con 70 USD fuera de la propia combinación: la referencia es H036 (4,00, 3,33, 4,19, 2,48, 1,93 y 1,39 por partida; 6,232 la mejor de GOOGL, H029). Cuenta como mejora una combinación con puntaje sobre 6,232 y 12 compras al año o más. Mirar el promedio por partida, por pérdida máxima (55, 62 y 70 USD) y por Δ (3, 5 y 7 días), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída (pesa la mitad en el puntaje), el máximo de OA y las compras. Si la ganadora queda en un borde de Δ (3 o 7 días) la siguiente lo pasa; si queda en 55 USD no hay nada más abajo que probar (es el piso de la ficha) y se mira la caída antes de seguir.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 20 USD', 'inicial': 20.0, 'rango': (20.0, 20.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 55, 62 o 70 USD', 'inicial': 70.0, 'rango': (55.0, 70.0), 'opciones': [55.0, 62.0, 70.0]},
        'delta_h': {'regla': 'Cada 3, 5 o 7 días', 'inicial': 168.0, 'rango': (72.0, 168.0), 'opciones': [72.0, 120.0, 168.0]},
        'd': {'regla': 'Banda y fecha de partida: "b15_w99@2024-07-01" es banda de 15 % bajo el precio con 99 % de los niveles en ella y el resto parejo, sin poner niveles hasta el 2024-07-01. '
                       'Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['b15_w99@2022-05-23', 'b15_w99@2023-06-05', 'b15_w99@2024-01-02', 'b15_w99@2024-07-01', 'b15_w99@2025-01-02', 'b15_w99@2025-07-01']},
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
