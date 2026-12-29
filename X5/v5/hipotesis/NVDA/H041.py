import pandas as pd

HIPOTESIS = {
    'id': 'H041',
    'activo': 'NVDA',
    'compara_con': 'H040',
    'cambio': 'Se prueba cuántos niveles se reparten (150, 200 o 250) cruzado con A de 7,5, 9 o 10,5 USD, con la banda de 100 % bajo el precio (99 % de los niveles en ella), factor_B en 0,7 y pérdida máxima de 65 USD (40 en el 30 % de arriba del rango visto), en las seis partidas de H040 (2022-01-24, 2023-09-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 54 combinaciones con 10 semillas (540 corridas). Lo demás es lo de H040: Δ de 2 días, espera de 35 % del rango visto y nivel de riesgo 14.',
    'mecanismo': 'En H040 el puntaje subió un poco con los niveles (0,282, 0,290 y 0,308 con 70, 100 y 150) y con A (0,280 con 6 USD y 0,306 con 9), y la ganadora (150 niveles, A de 9 USD) quedó en el borde de arriba de las dos; ninguna partida tardía pasó de 0,3. En H038 con 250 niveles y A de 6 USD la banda de 100 % dio 0,14 con las tres partidas desde el 2024-07-01. Antes de formular esta hipótesis se miró en una semilla (valor final y peor caída en las partidas del 2022-01-24, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01): con 150 niveles y A de 7,5 USD 8.553 USD y 23 %, 7.189 y 23 %, 5.664 y 23 %, 5.353 y 37 % y 4.899 y 19 %; con A de 9 USD 8.343 y 18 %, 6.766 y 23 %, 5.338 y 24 %, 5.166 y 36 % y 4.535 y 22 %; con A de 10,5 USD 7.680 y 17 %, 6.243 y 22 %, 5.226 y 24 %, 4.688 y 36 % y 4.077 y 28 %; con 250 niveles y A de 7,5 USD 11.181 y 26 %, 9.512 y 33 %, 7.413 y 33 %, 6.347 y 63 % y 5.832 y 27 %; con A de 9 USD 11.108 y 24 %, 9.001 y 31 %, 6.801 y 33 %, 6.245 y 56 % y 4.940 y 34 %. Con una semilla (y otra para las dos últimas partidas) cada número es un indicio y no una medida. Lo que se ve es que con A más chico sube el valor final de 8 a 20 % (150 niveles, de 10,5 a 7,5 USD) con la caída casi igual, salvo la partida del 2022-01-24 (23 contra 17 %), y que de 150 a 250 niveles el valor final sube de 9 a 33 % y la caída sube de 6 a 20 puntos, sobre todo con la partida del 2025-01-02 (de 36 a 56 a 63 %). No se sabe si el puntaje, que pesa la caída a la mitad, sube con A chico y con muchos niveles a la vez; es lo que se mide. La prueba mide niveles y A en seis partidas con 10 semillas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'No hay control fuera de las combinaciones: la referencia es H040 (0,519 la ganadora; 0,39, 0,38, 0,34, 0,28, 0,18 y 0,20 por partida) y H034 (3,324, con banda angosta y partida del 2022, no probado con esta banda). Cuenta como mejora una combinación con puntaje sobre 0,519 y 12 compras al año o más. Mirar el promedio por partida, por niveles (150, 200 y 250) y por A (7,5, 9 y 10,5 USD), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída y las compras. Si la ganadora queda en un borde (150 o 250 niveles, A de 7,5 o 10,5 USD) la siguiente lo pasa; si el promedio de las partidas del 2025-01-02 y 2025-07-01 sigue bajo 0,3, estos dos parámetros no son lo que limita las partidas tardías de NVDA.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '150, 200 o 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 200, 'rango': (2, 250), 'opciones': [150, 200, 250]},
        'a': {'regla': 'A de 7,5, 9 o 10,5 USD', 'inicial': 9.0, 'rango': (7.5, 10.5), 'opciones': [7.5, 9.0, 10.5]},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD; baja a 40 USD en la zona de 30 % de arriba del rango visto',
                        'inicial': 65.0, 'rango': (40.0, 65.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Fecha de partida: "sin@2024-07-01" es sin poner niveles hasta el 2024-07-01, además de la espera de 35 % del rango visto. '
                       'Los niveles son al azar, con el 99 % en la banda de 100 % bajo el precio y el 1 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['sin@2022-01-24', 'sin@2023-09-01', 'sin@2024-01-02', 'sin@2024-07-01', 'sin@2025-01-02', 'sin@2025-07-01']},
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
