HIPOTESIS = {
    'id': 'H031',
    'activo': 'TSLA',
    'compara_con': 'H029',
    'cambio': 'La pérdida máxima pasa a depender de cuánto lleva caída la cuenta: cuando el valor de la cuenta está a 15, 25 o 35 % o más bajo su máximo, la pérdida máxima vale 60, 110 o 140 USD en vez de la de siempre (85 USD dentro de la mitad de abajo del rango visto y 150 USD fuera), contra una combinación sin la regla (10 combinaciones). '
              'Lo demás es la ganadora de H029: tramo de abajo de 50 % con techo extendido de 0,80 veces la media de 200 velas, 250 niveles al azar, A en 25 USD, factor_B en 1, Δ de 24 horas, espera de 100 % antes de poner niveles y nivel de riesgo 14. Cada combinación corre 54 semillas (540 corridas).',
    'mecanismo': 'En la corrida guardada de H030 (una semilla) la cuenta pasa 749 de 12.565 horas (6 %) con 30 % o más de caída bajo su máximo, y ahí hay en promedio 59,2 OA con un tope de 62,0 y las OA están al tope el 41 % de las horas, contra 2 % con menos de 30 % de caída (46,1 OA con tope de 92,2 entre 10 y 30 %). '
                 'Esas horas son con el precio bajo (156 USD en promedio contra 324 con menos de 10 % de caída) y la peor caída anual de la corrida es 50,3 % en 2023 y 56,0 % en 2024 (el 2024-04-22 con el precio en 140,3 USD y 81 OA contra un tope de 58). '
                 'El tope de OA es floor(0,99 x valor / pérdida máxima) con nivel 14, así que la pérdida máxima es lo que decide cuántas OA caben: con 5.000 USD de cuenta, 82, 58, 45 y 35 OA con 60, 85, 110 y 140 USD. Subirla en la caída frena la acumulación de OA pero deja que cada OA pierda más antes de cerrar, y bajarla hace lo contrario; '
                 'no se sabe cuál de los dos efectos pesa en TSLA. En NVDA (H022) atar A a la caída de la cuenta no mejoró, y en TSLA no se ha probado una regla con la cuenta. Es un camino de precios y la espera de 100 % parte el 2022-11-08.',
    'comprobacion': 'La combinación sin la regla (x) es la ganadora de H029 y H030 otra vez (12,183 y 12,092; el promedio de sus 60 semillas en H030 fue 12,185) y tiene que dar parecido con 54 semillas. Cuenta como mejora una combinación con puntaje sobre 12,183 y 12 compras al año o más. '
                    'Mirar el promedio por umbral de caída (15, 25 y 35 %) y por pérdida máxima en la caída (60, 110 y 140 USD), el resultado de 2023 y 2024 (donde está la peor caída), la peor caída (pesa la mitad en el puntaje), el máximo de OA, las compras y las corridas quemadas. '
                    'Si la ganadora queda en un borde (umbral de 15 o 35 %, 60 o 140 USD) la siguiente lo pasa; si gana x, la pérdida máxima por zona queda como la regla.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 25 USD', 'inicial': 25.0, 'rango': (25.0, 25.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 150 USD fuera de la mitad de abajo del rango visto; dentro vale 85 USD; con la regla de caída, vale 60, 110 o 140 USD mientras la cuenta esté a 15, 25 o 35 % o más bajo su máximo (va en la etiqueta d)',
                        'inicial': 150.0, 'rango': (60.0, 150.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Regla de caída: "g25_p110" cambia la pérdida máxima a 110 USD mientras el valor de la cuenta esté 25 % o más bajo su máximo; "x" no cambia nada. '
                       'Los niveles son al azar desde el mínimo visto hasta el mayor entre el 50 % del rango visto y 0,80 veces la media de 200 velas (sma_200), con espera de 100 % antes de poner niveles (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 54, 'opciones': ['x', 'g15_p060', 'g15_p110', 'g15_p140', 'g25_p060', 'g25_p110', 'g25_p140', 'g35_p060', 'g35_p110', 'g35_p140']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
TRAMO = 0.50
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
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de abajo del rango visto (posición hasta 0,50).
    if pos is not None and pos <= ZONA:
        pm = PM_ZONA
    if p.d != 'x':
        umbral_txt, pm_txt = p.d.split('_')
        # drawdown = 0,25 es la cuenta 25 % bajo su máximo.
        if e.drawdown >= int(umbral_txt[1:]) / 100:
            pm = float(pm_txt[1:])
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    techo = e.minimo + (e.maximo - e.minimo) * TRAMO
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
