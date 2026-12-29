import pandas as pd

HIPOTESIS = {
    'id': 'H037',
    'activo': 'TSLA',
    'compara_con': 'H036',
    'cambio': 'Se prueba cuánto del rango visto cubren los niveles (el tramo de abajo: 50, 70 u 80 % entre el mínimo y el máximo visto, con techo extendido de 0,80 veces la media de 200 velas) en las seis partidas de H036 (2022-11-08, 2023-06-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 18 combinaciones con 30 semillas (540 corridas). '
              'Lo demás es la ganadora de H034: A en 27,5 USD, 250 niveles al azar, factor_B en 1, pérdida máxima de 85 USD dentro de la mitad de abajo del rango visto y 150 USD fuera, Δ de 24 horas y nivel de riesgo 14.',
    'mecanismo': 'En H036 la ganadora de H034 (tramo de 50 %) dio de 12,45 con la partida del 2022-11-08 a 1,87 con la del 2025-07-01, sin cuentas quemadas salvo 25,6 % con la del 2024-01-02; con las cuatro partidas desde el 2024-01-02 la cuenta queda entre 1,87 y 3,90 de puntaje y no se hunde, pero rinde mucho menos. '
                 'Antes de formular esta hipótesis se miró en una semilla qué parámetro mueve las partidas tardías, cambiando uno a la vez con las partidas del 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01 (valor final con la base: 11.276, 7.559, 6.727 y 3.709 USD): A en 40 USD 12.166, 7.151, 5.999 y 3.416, A en 15 USD 9.986, 13.911, 6.039 y 3.611, Δ de 3 días 11.613, 8.104, 7.064 y 4.046, Δ de 7 días 11.670, 7.920, 6.695 y 4.103, 100 niveles 10.395, 7.974, 5.398 y 3.381, factor_B en 0,5 13.236, 8.916, 6.391 y 3.615 y el tramo de 80 % 15.754, 11.945, 5.672 y 7.936. '
                 'Con una semilla cada número es un indicio y no una medida; solo el tramo de 80 % sube tres de las cuatro partidas por encima de 1.000 USD y deja la última en 7.936. '
                 'Con las seis partidas y una semilla el valor final fue, con tramo de 50 %, de 24.327, 19.325, 11.276, 7.559, 6.727 y 3.709 USD, con 65 % de 13.428, 8.899, 213, 9.018, 7.444 y 6.410, con 80 % de 16.335, 11.169, 15.754, 11.945, 5.672 y 7.936 y con 95 % de 2.853, 446, 2.337, 637, 84 y 623 USD. '
                 'No sube de forma pareja: con 65 % una partida terminó en 213 USD y con 95 % las seis quedaron bajo 2.900 USD. Una lectura posible, no medida, es que un tramo ancho deja niveles donde el precio ya subió y la pérdida máxima los cierra en una baja, y que con 80 % el techo de 0,80 veces la media de 200 velas deja el límite en una zona que sirve. '
                 'Los precios de partida son 198,1 (2022-11-08), 202,2 (2023-06-01), 246,2 (2024-01-02), 200,7 (2024-07-01), 410,8 (2025-01-02) y 304,1 USD (2025-07-01). Es un camino de precios y las fechas son del mismo periodo.',
    'comprobacion': 'No hay control de A ni de Δ: la referencia es H036 (12,45, 8,25, 3,78, 3,90, 2,88 y 1,87 por partida con tramo de 50 %). Cuenta como mejora una combinación con puntaje sobre 12,380 y 12 compras al año o más, aunque lo que se mira es si sube las partidas tardías. '
                    'Mirar el promedio por partida y por tramo (50, 70 y 80 %), el mínimo entre partidas de cada tramo, las corridas quemadas, el valor final, la peor caída (pesa la mitad en el puntaje) y las compras. '
                    'Si el tramo de 80 % deja las seis partidas sobre 3 de promedio con 0 % quemadas, ese es el tramo para TSLA con el precio alto; si queda en el borde, la siguiente prueba 90 % con la media de 200 velas; si las quemadas suben, el techo de 80 % no sirve.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 27,5 USD', 'inicial': 27.5, 'rango': (27.5, 27.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 150 USD fuera de la mitad de abajo del rango visto; dentro vale 85 USD',
                        'inicial': 150.0, 'rango': (85.0, 150.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Tramo y fecha de partida: "t80@2024-07-01" es tramo de abajo de 80 % del rango visto, sin poner niveles hasta el 2024-07-01. '
                       'Los niveles son al azar desde el mínimo visto hasta el mayor entre ese tramo y 0,80 veces la media de 200 velas (sma_200); no hay espera por el rango visto (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 30, 'opciones': ['t50@2022-11-08', 't50@2023-06-01', 't50@2024-01-02', 't50@2024-07-01', 't50@2025-01-02', 't50@2025-07-01', 't70@2022-11-08', 't70@2023-06-01', 't70@2024-01-02', 't70@2024-07-01', 't70@2025-01-02', 't70@2025-07-01', 't80@2022-11-08', 't80@2023-06-01', 't80@2024-01-02', 't80@2024-07-01', 't80@2025-01-02', 't80@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
K = 0.80
ZONA = 0.50
PM_ZONA = 85.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def _media_200(e):
    """Media de 200 velas de X3; None si aún no la trae."""
    m = e.mercado.get('sma_200') if e.mercado else None
    if m is None or m != m:
        return None
    return float(m)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de abajo del rango visto (posición hasta 0,50).
    if pos is not None and pos <= ZONA:
        pm = PM_ZONA
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(p.d.split('@')[1]):
        return Ajuste(perdida_max=pm)
    tramo_txt, fecha = p.d.split('@')
    tramo = int(tramo_txt[1:]) / 100
    techo = e.minimo + (e.maximo - e.minimo) * tramo
    media = _media_200(e)
    if media is not None:
        techo = min(max(techo, K * media), e.maximo)
    forma = niv.tramo(e.minimo, techo)
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan aparte de N: con tope alto la lista puede pasar de 250. Se entregan solo los 250 más cercanos al precio;
    # las OA que quedan fuera siguen abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
