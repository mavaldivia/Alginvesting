import pandas as pd

HIPOTESIS = {
    'id': 'H040',
    'activo': 'NVDA',
    'compara_con': 'H038',
    'cambio': 'Se prueba cuántos niveles se reparten (70, 100 o 150) cruzado con A de 6 o 9 USD, con la banda de 100 % bajo el precio (99 % de los niveles en ella), factor_B en 0,7 y pérdida máxima de 65 USD (40 en el 30 % de arriba del rango visto), en las seis partidas de H038 (2022-01-24, 2023-09-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 36 combinaciones con 15 semillas (540 corridas). Lo demás es lo de H038: Δ de 2 días, espera de 35 % del rango visto y nivel de riesgo 14. La diferencia con H038 es que allí los niveles eran siempre 250 y A siempre 6 USD.',
    'mecanismo': 'En H038 (250 niveles, A de 6 USD) la banda de 100 % con 99 % de los niveles dejó las partidas tardías cerca de cero (promedio 0,14 con las tres desde el 2024-07-01, y 0,07 con la del 2025-01-02), y en H039 (A en % del precio) el puntaje promedio subió al bajar los niveles (0,20, 0,15 y 0,06 con 50, 100 y 250). Con A fija en 6 USD no se miró el número de niveles con esta banda. Antes de formular esta hipótesis se miró en una semilla (valor final y peor caída en las partidas del 2022-01-24, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01, con A de 6 USD): con 70 niveles 4.808 USD y 17 %, 4.061 y 8 %, 3.528 y 10 %, 3.590 y 9 % y 3.519 y 8 %; con 100 niveles 6.875 y 21 %, 5.753 y 17 %, 4.557 y 19 %, 4.438 y 24 % y 4.246 y 15 %; con 150 niveles 7.743 y 20 %, 6.549 y 22 %, 5.006 y 24 %, 4.876 y 32 % y 4.584 y 21 %; con 250 niveles 10.075 y 21 %, 8.577 y 28 %, 6.687 y 33 %, 5.551 y 48 % y 5.097 y 31 %. Con una semilla cada número es un indicio y no una medida. Lo que se ve es que con menos niveles la caída baja más que el valor final: de 250 a 70 niveles el valor final de las tres partidas tardías baja a entre la mitad y dos tercios y la caída a entre un quinto y un tercio. No se sabe si el puntaje, que pesa la caída a la mitad, queda más alto con pocos niveles; es lo que se mide. Con A de 9 USD en la misma semilla el valor final cambió entre -5 y +9 % respecto de 6 USD y la caída de la partida del 2022-01-24 bajó de 17 a 10 % con 70 niveles y de 21 a 15 % con 100. La pérdida máxima de 100 USD en lugar de 65 casi no movió nada en esa semilla (con 100 niveles dio el mismo valor final en tres de las cinco partidas, y en las otras dos 6.558 contra 6.875 y 4.679 contra 4.557 USD), por eso no se cruza. Es un camino de precios.',
    'comprobacion': 'No hay control con 250 niveles: la referencia es H038 (banda de 100 % con 99 % de los niveles, 0,14 de promedio con las tres partidas desde el 2024-07-01). Cuenta como señal que el promedio de esas tres partidas pase de 0,14 y que ninguna de las 36 celdas quede bajo cero; superar a la mejor (H034, 3,324) pasa por la partida del 2022-01-24 y no se probó con esta banda. Mirar el promedio por partida, por niveles (70, 100 y 150) y por A (6 y 9 USD), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída y las compras al año (12 o más para contar como mejor). Si la ganadora queda en un borde (70 o 150 niveles, A de 9 USD) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '70, 100 o 150 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 100, 'rango': (2, 250), 'opciones': [70, 100, 150]},
        'a': {'regla': 'A de 6 o 9 USD', 'inicial': 6.0, 'rango': (6.0, 9.0), 'opciones': [6.0, 9.0]},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD; baja a 40 USD en la zona de 30 % de arriba del rango visto',
                        'inicial': 65.0, 'rango': (40.0, 65.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Fecha de partida: "sin@2024-07-01" es sin poner niveles hasta el 2024-07-01, además de la espera de 35 % del rango visto. '
                       'Los niveles son al azar, con el 99 % en la banda de 100 % bajo el precio y el 1 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 15, 'opciones': ['sin@2022-01-24', 'sin@2023-09-01', 'sin@2024-01-02', 'sin@2024-07-01', 'sin@2025-01-02', 'sin@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO = 0.99
ANCHO = 1.0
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
    pos = _posicion(e)
    pm = PM_ZONA if (pos is not None and pos >= 1.0 - ZONA) else p.perdida_max
    fecha = p.d.split('@')[1]
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or e.ts < pd.Timestamp(fecha) or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
