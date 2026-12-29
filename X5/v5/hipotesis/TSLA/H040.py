import pandas as pd

HIPOTESIS = {
    'id': 'H040',
    'activo': 'TSLA',
    'compara_con': 'H039',
    'cambio': 'Se prueba cuántos niveles se reparten (100, 150 o 250) cruzado con A de 27,5, 35 o 45 USD, con el tramo de abajo en 75 % del rango visto (techo extendido de 0,80 veces la media de 200 velas), factor_B en 0,2, pérdida máxima de 150 USD fuera de la mitad de abajo del rango visto (85 USD dentro) y Δ de 24 horas, en las seis partidas de H039 (2022-11-08, 2023-06-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 54 combinaciones con 10 semillas (540 corridas). Lo demás es lo de H039: nivel de riesgo 14.',
    'mecanismo': 'En H039 factor_B de 0,1 a 0,3 y la pérdida máxima de 150 a 260 USD fuera de la zona dejaron la peor caída de la ganadora en 72,8 %, y en la comprobación de una semilla la partida del 2024-01-02 dio 73 % de caída con cualquier factor_B, pérdida máxima y nivel de riesgo de 5 a 14: el precio cae de 246 a 140 USD entre enero y abril del 2024 con 35 OA abiertas, y la pérdida flotante llega a unos 2.150 USD. Ninguna de esas palancas toca la cantidad de OA a la vez. Antes de formular esta hipótesis se miró en una semilla (valor final y peor caída en las partidas del 2022-11-08, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01, con A de 27,5 USD): con 250 niveles 17.186 USD y 77 %, 20.573 y 73 %, 18.652 y 70 %, 12.339 y 77 % y 11.692 y 56 %; con 150 niveles 14.691 y 69 %, 14.640 y 57 %, 13.755 y 61 %, 9.473 y 77 % y 8.877 y 43 %; con 100 niveles 10.887 y 59 %, 10.832 y 50 %, 10.284 y 52 %, 8.585 y 63 % y 7.345 y 37 %. Con A de 45 USD y 250 niveles 14.492 y 76 %, 18.440 y 59 %, 16.631 y 63 %, 10.314 y 73 % y 6.695 y 48 %. Con una semilla cada número es un indicio y no una medida. Lo que se ve es que de 250 a 100 niveles el máximo de OA baja de 58 a 79 hasta 28 a 39, la peor caída baja de 56 a 77 % hasta 37 a 63 % y el valor final queda entre 53 y 70 % del de 250; y que con A de 45 USD y 250 niveles la caída de la partida del 2024-01-02 baja de 73 a 59 % y el valor final de 10 a 43 % menos. No se sabe si el puntaje, que pesa la caída a la mitad, queda más alto con menos niveles; es lo que se mide. Es un camino de precios y no se miró OA por OA.',
    'comprobacion': 'No hay control de 250 niveles con A de 27,5 USD fuera de la propia combinación: la referencia es H039 (10,295 la ganadora con peor caída de 72,8 %; 9,55, 7,51, 10,25, 9,25, 6,10 y 4,86 por partida) y H037 (12,435, caída de 52,3 %). Cuenta como mejora una combinación con puntaje sobre 12,435 y 12 compras al año o más. Mirar el promedio por partida, por niveles (100, 150 y 250) y por A (27,5, 35 y 45 USD), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída (pesa la mitad en el puntaje), el máximo de OA y las compras. Si alguna celda baja la peor caída de la ganadora a menos de 55 % sin bajar el puntaje de las partidas tardías de 4, esos niveles con ese A son lo que sirve para TSLA; si la ganadora queda en un borde (100 niveles o 250, A de 27,5 o 45 USD) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '100, 150 o 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250), 'opciones': [100, 150, 250]},
        'a': {'regla': 'A de 27,5, 35 o 45 USD', 'inicial': 27.5, 'rango': (27.5, 45.0), 'opciones': [27.5, 35.0, 45.0]},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Pérdida máxima de 150 USD fuera de la mitad de abajo del rango visto; dentro de esa mitad vale 85 USD',
                        'inicial': 150.0, 'rango': (85.0, 150.0)},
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
