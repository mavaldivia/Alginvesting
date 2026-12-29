import pandas as pd

HIPOTESIS = {
    'id': 'H038',
    'activo': 'GOOGL',
    'compara_con': 'H037',
    'cambio': 'A deja de ser fijo en 20 USD y pasa a ser un porcentaje del precio de la hora de actualización: 8, 9, 10 u 11 % (con 0 queda en 20 USD fijos, el control), cruzado con las seis partidas de H037 (2022-05-23, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 30 combinaciones con 18 semillas (540 corridas). Lo demás es lo de H037: 250 niveles al azar con el 99 % en la banda de 15 % bajo el precio, factor_B en 1, pérdida máxima de 62 USD, Δ de 3 días y nivel de riesgo 14.',
    'mecanismo': 'En H037 la partida del 2025-01-02 quedó en 0,10 de promedio y en una semilla terminó en 1.319 USD: el valor subió a 3.515 USD con el precio en 204 USD y en un mes el precio cayó a 169 USD, con 69 OA abiertas y el valor en 1.319 USD. Con A de 20 USD, el precio de 191 USD de ese día es 10,5 % de A, y con el de 109,6 USD de la partida del 2022-05-23 es 18 %. Antes de formular esta hipótesis se miró en una semilla (valor final y peor caída en las partidas del 2022-05-23, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01, y con otra semilla en las dos últimas): con A fijo en 20 USD 34.325 USD y 53 %, 26.963 y 57 %, 20.270 y 70 %, 1.319 y 64 % y 14.314 y 49 % (1.285 y 14.379 con la otra semilla); con 8 % 29.023 y 49 %, 19.350 y 70 %, 15.860 y 70 %, 12.630 y 70 % y 13.028 y 62 % (11.327 y 11.938); con 9 % 27.009 y 58 %, 20.700 y 62 %, 18.293 y 68 %, 14.427 y 71 % y 14.883 y 56 % (11.175 y 13.315); con 10 % 24.382 y 58 %, 21.054 y 58 %, 11.443 y 70 %, 1.348 y 63 % y 13.204 y 60 % (1.341 y 10.139). Con una o dos semillas cada número es un indicio y no una medida. Lo que se ve es que con 8 y 9 % ninguna celda terminó bajo 11.000 USD, y que con 5, 6, 7, 10, 12 y 14 % (probados también) entre una y tres de las siete celdas terminaron bajo 1.400 USD. Con 8 y 9 % el valor final de la partida del 2022-05-23 baja de 34.325 a 29.023 y 27.009 USD, o sea que se paga algo de la mejor partida. Una lectura posible, no medida, es que con A de 20 USD la partida del 2025-01-02 está muy cerca del precio y con 17 a 19 USD (9 a 10 %) ya no; no se sabe si es A o el camino de esa semana, y no se miró OA por OA. La prueba mide A como porcentaje del precio en seis partidas con 18 semillas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'El control es k0 (A fijo en 20 USD, la ganadora de H037 con 62 USD y Δ de 3 días): la referencia es H037 (5,92, 4,91, 5,57, 3,46, 0,10 y 2,73 por partida; 6,868 la ganadora). Cuenta como mejora una combinación con puntaje sobre 6,868 y 12 compras al año o más. Mirar el promedio por partida y por porcentaje (0, 8, 9, 10 y 11 %), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída (pesa la mitad en el puntaje), el máximo de OA y las compras. Si el promedio de la partida del 2025-01-02 sube de 0,10 a más de 1,5 con 8 o 9 %, A atado al precio sirve para las partidas tardías de GOOGL aunque la ganadora siga siendo k0; si la ganadora queda en un borde (8 u 11 %) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 20 USD fijos si el porcentaje es 0; si no, ese porcentaje del precio de la hora de actualización (mínimo 6 USD)', 'inicial': 20.0, 'rango': (6.0, 80.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Siempre 62 USD', 'inicial': 62.0, 'rango': (62.0, 62.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'A y fecha de partida: "k10@2024-07-01" es A de 10 % del precio, sin poner niveles hasta el 2024-07-01; "k0" es A fijo en 20 USD. La banda es de 15 % bajo el precio con 99 % de los niveles en ella y el resto parejo. '
                       'Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 18, 'opciones': ['k0@2022-05-23', 'k0@2023-06-05', 'k0@2024-01-02', 'k0@2024-07-01', 'k0@2025-01-02', 'k0@2025-07-01', 'k8@2022-05-23', 'k8@2023-06-05', 'k8@2024-01-02', 'k8@2024-07-01', 'k8@2025-01-02', 'k8@2025-07-01', 'k9@2022-05-23', 'k9@2023-06-05', 'k9@2024-01-02', 'k9@2024-07-01', 'k9@2025-01-02', 'k9@2025-07-01', 'k10@2022-05-23', 'k10@2023-06-05', 'k10@2024-01-02', 'k10@2024-07-01', 'k10@2025-01-02', 'k10@2025-07-01', 'k11@2022-05-23', 'k11@2023-06-05', 'k11@2024-01-02', 'k11@2024-07-01', 'k11@2025-01-02', 'k11@2025-07-01']},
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
    k = int(regla[1:]) / 100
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
    # Con k en 0 queda el A de 20 USD de la combinación; si no, A sigue al precio de esta hora.
    if k > 0:
        return Ajuste(niveles=niveles, a=max(A_MIN, round(k * e.precio, 2)))
    return Ajuste(niveles=niveles)
