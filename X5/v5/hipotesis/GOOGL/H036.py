import pandas as pd

HIPOTESIS = {
    'id': 'H036',
    'activo': 'GOOGL',
    'compara_con': 'H035',
    'cambio': 'Se prueba cuántos niveles se reparten (100, 150 o 250) cruzado con la pérdida máxima (70 o 100 USD), con A en 20 USD y la banda de 15 % bajo el precio (99 % de los niveles en ella), en las seis partidas de H035 (2022-05-23, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 36 combinaciones con 15 semillas (540 corridas). '
              'Lo demás es lo de H035: Δ de 7 días, factor_B en 1 y nivel de riesgo 14.',
    'mecanismo': 'En H035 las bandas de 15 a 25 % con A de 18 a 24 USD dejaron las seis partidas sobre 0,9 de puntaje, pero con A en 20 USD y banda de 15 % se vieron peores caídas de 50 a 75 % en una semilla de comprobación (28.055 USD y 56 % con la partida del 2022-05-23, 29.958 y 60 % con la del 2024-01-02, 21.069 y 59 % con la del 2024-07-01, 18.740 y 74 % con la del 2025-01-02 y 11.010 y 62 % con la del 2025-07-01); la peor caída pesa la mitad en el puntaje y es lo que más preocupa si fuera dinero real. '
                 'Antes de formular esta hipótesis se miró en una semilla qué parámetro baja esa caída (valor final y peor caída en las mismas cinco partidas): 100 niveles 18.387 y 33 %, 21.889 y 38 %, 13.204 y 50 %, 11.603 y 57 % y 8.062 y 44 %; pérdida máxima de 100 USD 22.196 y 44 %, 22.270 y 44 %, 12.332 y 54 %, 4.556 y 69 % y 6.651 y 68 %; Δ de 3 días 30.979 y 50 %, 27.076 y 53 %, 21.386 y 63 %, 1.326 y 63 % y 15.142 y 48 %; factor_B en 0,5 21.071 y 51 %, 12.640 y 66 %, 12.139 y 69 %, 10.243 y 74 % y 3.195 y 61 %. '
                 'Con una semilla cada número es un indicio y no una medida: lo que se ve es que 100 niveles baja la caída a 33 a 57 % y deja el valor final entre 8.062 y 21.889 USD, y que la pérdida máxima de 100 USD la baja con las dos primeras partidas pero no con las últimas. '
                 'Con el precio en 109,6 USD (2022-05-23) A de 20 USD es 18 % del precio y con 191,0 USD (2025-01-02) 10,5 %. Una lectura posible, no medida, es que con menos niveles hay menos OA a la vez y la baja que las cierra pesa menos; no se miró OA por OA. '
                 'La prueba mide niveles y pérdida máxima en seis partidas con 15 semillas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'No hay control de 250 niveles con pérdida máxima de 70 USD: la referencia es H035 (de 0,92 a 4,70 por partida con banda de 15 a 25 %; la banda de 15 % sobre los tres A da entre 1,02 y 4,70). Cuenta como mejora una combinación con puntaje sobre 6,232 y 12 compras al año o más. '
                    'Mirar el promedio por partida, por niveles (100, 150 y 250) y por pérdida máxima (70 y 100 USD), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída (pesa la mitad en el puntaje), el máximo de OA y las compras. '
                    'Si alguna celda baja la peor caída de la ganadora a menos de 45 % sin bajar el puntaje de las partidas tardías de 2, ese número de niveles con esa pérdida máxima es lo que sirve para GOOGL; si la ganadora queda en un borde (100 o 250 niveles, 70 o 100 USD) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '100, 150 o 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250), 'opciones': [100, 150, 250]},
        'a': {'regla': 'Siempre 20 USD', 'inicial': 20.0, 'rango': (20.0, 20.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 70 o 100 USD', 'inicial': 70.0, 'rango': (70.0, 100.0), 'opciones': [70.0, 100.0]},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'Banda y fecha de partida: "b15_w99@2024-07-01" es banda de 15 % bajo el precio con 99 % de los niveles en ella y el resto parejo, sin poner niveles hasta el 2024-07-01. '
                       'Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 15, 'opciones': ['b15_w99@2022-05-23', 'b15_w99@2023-06-05', 'b15_w99@2024-01-02', 'b15_w99@2024-07-01', 'b15_w99@2025-01-02', 'b15_w99@2025-07-01']},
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
