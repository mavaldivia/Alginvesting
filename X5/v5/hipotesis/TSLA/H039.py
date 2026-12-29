import pandas as pd

HIPOTESIS = {
    'id': 'H039',
    'activo': 'TSLA',
    'compara_con': 'H038',
    'cambio': 'Se prueba factor_B en 0,1, 0,2 o 0,3 cruzado con la pérdida máxima fuera de la mitad de abajo del rango visto en 150, 200 o 260 USD (dentro de esa mitad sigue en 85 USD), con el tramo de abajo en 75 % del rango visto (techo extendido de 0,80 veces la media de 200 velas) y A en 27,5 USD, en las seis partidas de H038 (2022-11-08, 2023-06-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 54 combinaciones con 10 semillas (540 corridas). Lo demás es lo de H038: 250 niveles al azar, Δ de 24 horas y nivel de riesgo 14.',
    'mecanismo': 'En H038 el tramo de 75 % con factor_B entre 0,3 y 0,7 dejó las seis partidas sobre 4 de puntaje (el promedio por factor_B subió al bajarlo: 6,28, 6,83 y 6,95 con 0,7, 0,5 y 0,3, o sea que 0,3 era el borde), pero la ganadora tuvo una peor caída de 80 %. Antes de formular esta hipótesis se miró en una semilla (valor final y peor caída en las partidas del 2022-11-08, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01, con tramo de 75 %, factor_B en 0,2 y pérdida máxima de 85 USD dentro de la zona): con 150 USD fuera de la zona 17.186 USD y 77 %, 20.573 y 73 %, 18.652 y 70 %, 12.339 y 77 % y 11.692 y 56 %; con 200 USD 17.838 y 73 %, 21.144 y 73 %, 18.756 y 62 %, 12.936 y 69 % y 9.046 y 42 %; con 120 USD 16.416 y 78 %, 19.991 y 73 %, 17.977 y 76 %, 11.187 y 84 % y 12.406 y 54 %. Con factor_B en 0,1 y 0,3 y 200 USD el patrón fue parecido (de 42 a 75 % de caída). Con una semilla cada número es un indicio y no una medida. Lo que se ve es que 200 USD baja la caída de tres partidas (del 2024-07-01, 2025-01-02 y 2025-07-01) en 8 a 14 puntos y deja el valor final parecido salvo en la última (9.046 contra 11.692 USD). El nivel de riesgo de 5 a 14 no bajó la caída con la partida del 2024-01-02 (73 % en las cuatro pruebas): en esa partida el precio cae de 246 a 140 USD entre enero y abril del 2024 con 35 OA abiertas y una pérdida flotante de unos 2.150 USD (de 3.060 USD de pico a 812 de valle), o sea que esa caída viene de tener muchas OA abiertas en una baja larga y ninguna de estas palancas la toca. Con 200 USD fuera de la zona el tope de OA baja de 19 a 14 (floor(0,99 x 3.000 / pérdida máxima) con la pérdida máxima de afuera), y una lectura posible, no medida, es que con menos OA a la vez la caída es menor. La prueba mide factor_B y pérdida máxima en seis partidas con 10 semillas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'No hay control de factor_B en 0,5: la referencia es H038 (de 4,02 a 9,46 por partida con tramo de 75 % y factor_B en 0,3, 0,5 y 0,7; 10,045 la ganadora con peor caída de 80 %). Cuenta como mejora una combinación con puntaje sobre 12,435 y 12 compras al año o más, aunque lo que se mira es la caída. Mirar el promedio por partida, por factor_B (0,1, 0,2 y 0,3) y por pérdida máxima (150, 200 y 260 USD), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída (pesa la mitad en el puntaje) y el máximo de OA. Si alguna combinación baja la peor caída de la ganadora a menos de 65 % sin bajar el puntaje de las partidas tardías de 4, esa es la que sirve para TSLA; si la ganadora queda en un borde (factor_B de 0,1 o 0,3, pérdida máxima de 150 o 260 USD) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 27,5 USD', 'inicial': 27.5, 'rango': (27.5, 27.5)},
        'factor_b': {'regla': 'factor_B de 0,1, 0,2 o 0,3', 'inicial': 0.2, 'rango': (0.1, 0.3), 'opciones': [0.1, 0.2, 0.3]},
        'perdida_max': {'regla': 'Pérdida máxima de 150, 200 o 260 USD fuera de la mitad de abajo del rango visto; dentro de esa mitad vale 85 USD',
                        'inicial': 150.0, 'rango': (85.0, 260.0), 'opciones': [150.0, 200.0, 260.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Tramo y fecha de partida: "t80@2024-07-01" es tramo de abajo de 80 % del rango visto, sin poner niveles hasta el 2024-07-01. '
                       'Los niveles son al azar desde el mínimo visto hasta el mayor entre ese tramo y 0,80 veces la media de 200 velas (sma_200); no hay espera por el rango visto (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['t75@2022-11-08', 't75@2023-06-01', 't75@2024-01-02', 't75@2024-07-01', 't75@2025-01-02', 't75@2025-07-01']},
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
