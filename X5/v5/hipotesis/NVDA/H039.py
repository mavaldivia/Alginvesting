import pandas as pd

HIPOTESIS = {
    'id': 'H039',
    'activo': 'NVDA',
    'compara_con': 'H038',
    'cambio': 'Se prueba cuántos niveles se reparten (50, 100 o 250) cruzado con A en 8, 12 o 16 % del precio de la hora de actualización, con la banda de 100 % bajo el precio (99 % de los niveles en ella), en las seis partidas de H038 (2022-01-24, 2023-09-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 54 combinaciones con 10 semillas (540 corridas). Lo demás es lo de H038: factor_B en 0,7, pérdida máxima de 65 USD que baja a 40 USD en la zona de 30 % de arriba del rango visto, espera de 35 % del rango visto, Δ de 2 días y nivel de riesgo 14.',
    'mecanismo': 'En H038 la banda de 100 % con 99 % de los niveles dejó las seis partidas entre 0,07 y 0,59 de puntaje (promedio de 0,36): ya no se hunde, pero rinde poco; una semilla de comprobación con A en 6 USD dio valores finales de 5.100 a 6.700 USD con peores caídas de 31 a 48 % en las tres partidas desde el 2024-07-01. Antes de formular esta hipótesis se miró en una semilla, con esa banda y A en 6 USD, qué parámetro mueve esas tres partidas (valor final y peor caída con la base: 6.687 USD y 33 %, 5.551 y 48 %, 5.097 y 31 %): pérdida máxima en 40 USD 6.520 y 33 %, 5.218 y 45 %, 5.074 y 28 %; factor_B en 0,3 5.216 y 35 %, 4.589 y 45 %, 3.970 y 39 %; Δ de 7 días 7.597 y 31 %, 6.528 y 38 %, 4.169 y 45 %; 100 niveles 4.557 y 19 %, 4.438 y 24 %, 4.246 y 15 %. Con 100 niveles la peor caída baja de 31 a 48 % a 15 a 24 % y el valor final cae a 4.200 a 4.600 USD; la caída pesa la mitad en el puntaje, así que no se sabe si el puntaje mejora. Con A como porcentaje del precio y la misma banda, en cinco partidas (2022-01-24, 2023-09-01, 2024-07-01, 2025-01-02 y 2025-07-01) con 250 niveles y A en 8 % el valor final fue de 8.463, 7.198, 5.359, 4.997 y 3.386 USD con caídas de 26, 29, 37, 56 y 48 %; con 100 niveles y 8 % 5.434, 4.897, 4.073, 3.890 y 3.340 USD con 23, 21, 25, 27 y 29 %; y con 50 niveles y 8 % 3.965, 3.414, 3.243, 3.363 y 3.216 USD con 18, 12, 12, 11 y 11 %. Con una semilla cada número es un indicio y no una medida. Lo que se ve es que con menos niveles el valor final baja y la caída baja a menos de la mitad, y que A de 12 y 16 % con 250 niveles termina en 1.816 y 2.041 USD con la partida del 2025-07-01 (caídas de 73 y 75 %). Los precios de partida son 22,9, 49,2, 49,0, 121,5, 136,4 y 156,5 USD; A de 6 USD es el 26 % del precio de la primera y el 3,8 % de la última, y la ganancia de las partidas de 2022 con 6 USD fijos (36.015 USD en una semilla) viene en parte de esa razón entre A y precio. Una lectura posible, no medida, es que con A en 8 % del precio con el precio alto un nivel gana en dólares lo mismo que con el precio bajo y gana menos que A fija en la partida del 2022; no se miró OA por OA. La prueba mide niveles y A en seis partidas con 10 semillas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'No hay control de A fija en 6 USD: la referencia es H038 (de -0,41 a 0,95 por partida con A en 6 USD y la banda de 50 a 100 %; 0,14 de promedio con la banda de 100 % en las tres partidas desde el 2024-07-01). Cuenta como mejora una combinación con puntaje sobre 3,324 y 12 compras al año o más. Mirar el promedio por partida, por niveles (50, 100 y 250) y por A (8, 12 y 16 %), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída (pesa la mitad en el puntaje) y las compras. Si alguna celda deja las seis partidas sobre 1 de promedio con 0 % quemadas, ese número de niveles con ese A es lo que sirve para NVDA con el precio alto; si la ganadora queda en un borde (50 o 250 niveles, 8 o 16 %) la siguiente lo pasa; si todo queda bajo 1, NVDA con estas reglas no rinde con el precio alto y la palanca es otra.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '50, 100 o 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 100, 'rango': (2, 250), 'opciones': [50, 100, 250]},
        'a': {'regla': 'A en 8, 12 o 16 % del precio de la hora de actualización (etiqueta "a08", "a12" o "a16")', 'inicial': 6.0, 'rango': (0.6, 40.0)},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD; baja a 40 USD en la zona de 30 % de arriba del rango visto',
                        'inicial': 65.0, 'rango': (40.0, 65.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'A y fecha de partida: "a12@2024-07-01" es A en 12 % del precio de la hora de actualización, sin poner niveles hasta el 2024-07-01, además de la espera de 35 % del rango visto. '
                       'El 99 % de los niveles va en la banda de 100 % bajo el precio y el resto parejo; los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['a8@2022-01-24', 'a8@2023-09-01', 'a8@2024-01-02', 'a8@2024-07-01', 'a8@2025-01-02', 'a8@2025-07-01', 'a12@2022-01-24', 'a12@2023-09-01', 'a12@2024-01-02', 'a12@2024-07-01', 'a12@2025-01-02', 'a12@2025-07-01', 'a16@2022-01-24', 'a16@2023-09-01', 'a16@2024-01-02', 'a16@2024-07-01', 'a16@2025-01-02', 'a16@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.30
PM_ZONA = 40.0
ESPERA = 0.35
PESO = 0.99
ANCHO = 1.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    a_txt, fecha = p.d.split('@')
    a = int(a_txt[1:]) / 100 * e.precio
    pos = _posicion(e)
    pm = PM_ZONA if (pos is not None and pos >= 1.0 - ZONA) else p.perdida_max
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando aunque el rango visto
    # baje del umbral porque el precio subió.
    if not e.actualiza or e.ts < pd.Timestamp(fecha) or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda ancha pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, a=a, perdida_max=pm)
