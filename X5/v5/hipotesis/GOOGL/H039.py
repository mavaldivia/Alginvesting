import pandas as pd

HIPOTESIS = {
    'id': 'H039',
    'activo': 'GOOGL',
    'compara_con': 'H038',
    'cambio': 'A pasa a ser un porcentaje del precio de la hora de actualización de 8, 8,5, 9 o 9,5 %, con piso 0 (siempre el porcentaje) o con piso de 150 USD (A de 20 USD mientras el precio esté bajo 150 USD y el porcentaje sobre eso), en las seis partidas de H038 (2022-05-23, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 48 combinaciones con 12 semillas (576 corridas). Lo demás es lo de H038: 250 niveles al azar con el 99 % en la banda de 15 % bajo el precio, factor_B en 1, pérdida máxima de 62 USD, Δ de 3 días y nivel de riesgo 14.',
    'mecanismo': 'En H038 A de 8 y 9 % del precio sacó la partida del 2025-01-02 de -0,47 a 2,14 y 1,48 y 10 y 11 % la dejaron negativa, pero costó la partida del 2022-05-23 (de 6,92 con A fijo en 20 USD a 5,39 y 4,09). La ventana de 8 a 9 % quedó entre 7 % y menos (que se hundía con una semilla) y 10 % y más. Antes de formular esta hipótesis se miró en una semilla (valor final y peor caída en las partidas del 2022-05-23, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01, y con otra semilla en las tres últimas): con A fijo en 20 USD 34.325 USD y 53 %, 26.963 y 57 %, 20.270 y 70 %, 1.319 y 64 % y 14.314 y 49 %; con 8,5 % siempre 28.770 y 48 %, 22.323 y 62 %, 17.051 y 67 %, 15.649 y 70 % y 15.830 y 54 % (con la otra semilla 18.313, 11.538 y 13.242 USD); con 9,5 % siempre 24.459 y 58 %, 19.306 y 63 %, 13.800 y 68 %, 1.460 y 61 % y 10.647 y 68 %; con piso de 150 USD y 8 % 31.654 y 49 %, 19.376 y 64 %, y las tres últimas iguales a las de 8 % siempre; con piso de 150 y 9 % 26.868 y 51 % y 23.442 y 58 %. Con una o dos semillas cada número es un indicio y no una medida. Lo que se ve es que con 8,5 % la partida del 2025-01-02 queda en 15.649 USD (la más alta de las probadas) sin hundirse, que con 9,5 % se hunde, y que el piso de 150 USD solo cambia las partidas del 2022-05-23 y 2024-01-02 (el precio pasa de 150 USD en el camino) y deja iguales las tres últimas. No se sabe si el piso sube el puntaje de esas dos partidas ni si la ventana de 8 a 9 % es real o suerte de dónde cae el precio. No se miró OA por OA. La prueba mide A como porcentaje del precio en seis partidas con 12 semillas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'El control es A fijo en 20 USD (la ganadora de H037 con 62 USD y Δ de 3 días: 5,92, 4,91, 5,57, 3,46, 0,10 y 2,73 por partida; 6,868) y H038 (3,91 con A fijo, 3,52 con 8 % y 2,93 con 9 % de promedio sobre seis partidas; 2,43, 2,13 con las tres tardías). Cuenta como mejora una combinación con puntaje sobre 6,868 y 12 compras al año o más. Mirar el promedio por partida, por porcentaje (8, 8,5, 9 y 9,5 %) y por piso (0 y 150 USD), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída y las compras. Si el promedio de las tres partidas tardías sube sobre 2,43 (el de H038 con 8 %) sin celdas negativas, el porcentaje fino sirve para las tardías de GOOGL aunque la ganadora no pase de 6,868; si la ganadora queda en un borde (8 o 9,5 %) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 20 USD mientras el precio de la hora de actualización esté bajo el piso; sobre el piso, ese porcentaje del precio (mínimo 6 USD)', 'inicial': 20.0, 'rango': (6.0, 80.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Siempre 62 USD', 'inicial': 62.0, 'rango': (62.0, 62.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Piso, porcentaje y fecha de partida: "p150_k85@2024-07-01" es A de 20 USD con el precio bajo 150 USD y de 8,5 % del precio sobre 150 USD, sin poner niveles hasta el 2024-07-01; con piso 0 es siempre el porcentaje. La banda es de 15 % bajo el precio con 99 % de los niveles en ella y el resto parejo. '
                       'Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 12, 'opciones': ['p0_k80@2022-05-23', 'p0_k80@2023-06-05', 'p0_k80@2024-01-02', 'p0_k80@2024-07-01', 'p0_k80@2025-01-02', 'p0_k80@2025-07-01', 'p0_k85@2022-05-23', 'p0_k85@2023-06-05', 'p0_k85@2024-01-02', 'p0_k85@2024-07-01', 'p0_k85@2025-01-02', 'p0_k85@2025-07-01', 'p0_k90@2022-05-23', 'p0_k90@2023-06-05', 'p0_k90@2024-01-02', 'p0_k90@2024-07-01', 'p0_k90@2025-01-02', 'p0_k90@2025-07-01', 'p0_k95@2022-05-23', 'p0_k95@2023-06-05', 'p0_k95@2024-01-02', 'p0_k95@2024-07-01', 'p0_k95@2025-01-02', 'p0_k95@2025-07-01', 'p150_k80@2022-05-23', 'p150_k80@2023-06-05', 'p150_k80@2024-01-02', 'p150_k80@2024-07-01', 'p150_k80@2025-01-02', 'p150_k80@2025-07-01', 'p150_k85@2022-05-23', 'p150_k85@2023-06-05', 'p150_k85@2024-01-02', 'p150_k85@2024-07-01', 'p150_k85@2025-01-02', 'p150_k85@2025-07-01', 'p150_k90@2022-05-23', 'p150_k90@2023-06-05', 'p150_k90@2024-01-02', 'p150_k90@2024-07-01', 'p150_k90@2025-01-02', 'p150_k90@2025-07-01', 'p150_k95@2022-05-23', 'p150_k95@2023-06-05', 'p150_k95@2024-01-02', 'p150_k95@2024-07-01', 'p150_k95@2025-01-02', 'p150_k95@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.15
PESO = 0.99
A_MIN = 6.0


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    regla, fecha = p.d.split('@')
    piso_txt, k_txt = regla.split('_')
    piso = float(piso_txt[1:])
    k = int(k_txt[1:]) / 1000
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return None
    ancho = ANCHO
    peso = PESO
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    # Con el precio bajo el piso A vale 20 USD; sobre el piso, un porcentaje del precio de esta hora.
    if e.precio > piso:
        return Ajuste(niveles=niveles, a=max(A_MIN, round(k * e.precio, 2)))
    return Ajuste(niveles=niveles, a=20.0)
