HIPOTESIS = {
    'id': 'H034',
    'activo': 'TSLA',
    'compara_con': 'H031',
    'cambio': 'Se sigue la cresta de A contra el tramo de abajo: A en 25, 27,5, 30 o 32,5 USD con el tramo en 46, 48 o 50 % del rango visto (12 combinaciones). '
              'Lo demás es la ganadora de H029 y H031: techo extendido de 0,80 veces la media de 200 velas, pérdida máxima de 85 USD dentro de la mitad de abajo del rango visto y 150 USD fuera, 250 niveles al azar, factor_B en 1, Δ de 24 horas, espera de 100 % antes de poner niveles y nivel de riesgo 14. Cada combinación corre 45 semillas (540 corridas).',
    'mecanismo': 'En H030 A de 20, 25 y 30 USD con tramo de 48, 50 y 52 % dieron una cresta: con 48 % 9,16, 11,73 y 12,06; con 50 % 25 USD dio 12,19 (la mejor celda); con 52 % 9,90, 11,51 y 9,95; o sea que a menos tramo le va mejor A mayor. '
                 'No se probó A entre 25 y 30 USD (27,5) ni más allá de 30, ni el tramo bajo 48 %. Con tramo de 50 % el techo de los niveles es 300 USD (292 con 48 %); con A de 30 USD las compras son 539 contra 683 y el 2022 mejora (-269 contra -954) pero el 2023 baja de +8.133 a +5.783 (H030). '
                 'No se sabe si el máximo de la cresta (12,19 con 50 % y 25 USD; 12,06 con 48 % y 30 USD) es uno solo con ruido o una línea; esta prueba mide A de 27,5 y 32,5 con los tres tramos. '
                 'Es un camino de precios y la espera de 100 % parte el 2022-11-08.',
    'comprobacion': 'La combinación de A en 25 USD y tramo de 50 % es la ganadora de H029 y H031 otra vez (12,183 y 12,313; el promedio de su control fue 12,185 con 60 semillas en H030) y tiene que dar parecido con 45 semillas. Cuenta como mejora una combinación con puntaje sobre 12,313 y 12 compras al año o más. '
                    'Mirar el promedio por A (25, 27,5, 30 y 32,5 USD) y por tramo (46, 48 y 50 %), las celdas con su mínimo y desvío, el resultado por año (el 2023 y el 2022), la peor caída (pesa la mitad en el puntaje), las compras y las corridas quemadas. '
                    'Si la mejor queda en un borde (A de 25 o 32,5 USD, tramo de 46 %) la siguiente lo pasa; si gana 25 USD con 50 %, la cresta queda en un punto.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A fijo de 25, 27,5, 30 o 32,5 USD', 'inicial': 25.0, 'rango': (25.0, 32.5), 'opciones': [25.0, 27.5, 30.0, 32.5]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 150 USD fuera de la mitad de abajo del rango visto; dentro vale 85 USD',
                        'inicial': 150.0, 'rango': (85.0, 150.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Tramo de abajo: "t48" pone los niveles al azar desde el mínimo visto hasta el mayor entre el 48 % del rango visto y 0,80 veces la media de 200 velas (sma_200), '
                       'con espera de 100 % antes de poner niveles (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 45, 'opciones': ['t46', 't48', 't50']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
K = 0.80
ZONA = 0.50
ESPERA = 1.0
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
    tramo = int(p.d[1:]) / 100
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de abajo del rango visto (posición hasta 0,50).
    if pos is not None and pos <= ZONA:
        pm = PM_ZONA
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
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
