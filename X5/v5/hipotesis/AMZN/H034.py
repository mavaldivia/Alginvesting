import pandas as pd

HIPOTESIS = {
    'id': 'H034',
    'activo': 'AMZN',
    'compara_con': 'H033',
    'cambio': 'Se prueba una banda más ancha (25, 35 o 50 % bajo el precio, con 99,5 % de los niveles en ella) con A de 15 o 20 USD en las seis partidas de H033 (2022-12-20, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 36 combinaciones con 15 semillas (540 corridas). '
              'Lo demás es la referencia de H030 y H031: 250 niveles al azar, factor_B en 0,1, pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto y 74 USD dentro, Δ de 3 días y nivel de riesgo 14.',
    'mecanismo': 'En H033 la referencia (banda de 7 %, A en 15 USD) dio 9,73 con la partida del 2022-12-20 y de -1,43 a 4,90 con las otras cinco (la cuenta se quemó en 86 a 100 % de las corridas con tres de ellas), y escalar A y la pérdida máxima por el precio evitó que se quemara pero casi sin ganancia. '
                 'En GOOGL (H034) una banda de 20 a 40 % con A de 9 a 15 USD dejó las seis partidas en positivo (de 0,42 a 3,25). '
                 'Antes de formular esta hipótesis se miró en una semilla A de 15, 25 y 35 USD con banda de 7, 15, 25 y 35 % en cinco partidas (2022-12-20, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01): con A de 15 USD y banda de 7 % el valor final fue de 44.397, 2.377, 1.499, 1.244 y 8.801 USD, y con banda de 35 % de 19.453, 15.036, 11.016, 10.704 y 10.233 USD. '
                 'Con A de 25 USD la banda de 25 % dio 22.119, 15.900, 12.192, 953 y 10.219 USD y con 35 USD 20.561, 16.563, 11.779, 1.131 y 10.522 USD. Con una semilla cada número es un indicio y no una medida; lo que se ve es que bandas de 25 a 35 % dan cuentas sanas en cuatro o cinco de las cinco partidas con los tres A. '
                 'Con el precio en 84,8 USD (2022-12-20) A de 15 USD es 17,7 % del precio y con 219,2 USD (2025-07-01) 6,8 %. Una lectura posible, no medida, es que con el precio alto una banda angosta deja demasiadas OA juntas y la pérdida máxima las cierra a todas con una baja corta. '
                 'La prueba mide banda y A en seis partidas con 15 semillas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'No hay control de banda de 7 %: la referencia es H033 (9,73, 4,90, -0,24, -1,29, -1,43 y 0,10 por partida). Cuenta como mejora una combinación con puntaje sobre 9,829 y 12 compras al año o más. '
                    'Mirar el promedio por partida, por banda (25, 35 y 50 %) y por A (15 y 20 USD), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída y las compras. '
                    'Si alguna celda deja las seis partidas sobre 2 de promedio y la quemada en 0 %, la banda ancha es lo que había que probar para AMZN; si la ganadora queda en un borde (banda de 25 o 50 %, A de 15 o 20 USD) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A fijo de 15 o 20 USD', 'inicial': 15.0, 'rango': (15.0, 20.0), 'opciones': [15.0, 20.0]},
        'factor_b': {'regla': 'Siempre 0,1', 'inicial': 0.1, 'rango': (0.1, 0.1)},
        'perdida_max': {'regla': 'Pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto; dentro vale 74 USD',
                        'inicial': 85.0, 'rango': (74.0, 85.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Ancho de la banda y fecha de partida: "p35@2024-07-01" es banda de 35 % bajo el precio, sin poner niveles hasta el 2024-07-01. '
                       'El 99,5 % de los niveles va en la banda y el resto parejo, al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 15, 'opciones': ['p25@2022-12-20', 'p25@2023-06-05', 'p25@2024-01-02', 'p25@2024-07-01', 'p25@2025-01-02', 'p25@2025-07-01', 'p35@2022-12-20', 'p35@2023-06-05', 'p35@2024-01-02', 'p35@2024-07-01', 'p35@2025-01-02', 'p35@2025-07-01', 'p50@2022-12-20', 'p50@2023-06-05', 'p50@2024-01-02', 'p50@2024-07-01', 'p50@2025-01-02', 'p50@2025-07-01']},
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
