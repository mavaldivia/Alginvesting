HIPOTESIS = {
    'id': 'H041',
    'activo': 'ETHUSD',
    'compara_con': 'H035',
    'cambio': 'La cantidad de niveles deja de ser fija (N) y pasa a ser la que da un paso fijo en USD entre niveles: un nivel cada 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 20 o 24 USD en la mitad de abajo del rango visto, con a lo más 250 niveles. Cada paso se corre con 40 arranques distintos (la política parte 0, 1, 2, ... 39 días después de la primera hora), 13 pasos por 40 arranques, 520 corridas. Lo demás es H035: A de 12 USD, factor_B de 0,3, hasta 3 OA en las primeras 12 horas de exposición y, pasado ese plazo, la pérdida máxima baja a 55 USD, regeneración cada hora y nivel de riesgo 0.',
    'mecanismo': 'En ETHUSD el puntaje por cantidad de niveles N no es una curva: con N de 100, 140, 180, 200, 210, 220, 230, 240, 260 y 300 da 0,46, 0,52, 1,45, 0,63, 0,51, 1,64, 1,17, 0,56, 0,67 y 0,50 con la grilla regular, y con niveles al azar sube parejo de 0,45 a 0,82 con N de 100 a 250. Con N fijo, el paso entre niveles es la mitad de abajo del rango visto dividida por N y cambia cada vez que cambia el rango, así que el mismo N da pasos distintos en 2022 y en 2026. Antes de formular esta hipótesis se miró con una corrida por celda (arranques de 0 y 7 días): con paso de 8 USD el valor final fue de 5.272 y 5.517 USD con peor caída de 33 y 32 %; con 10 USD de 5.162 y 5.903 USD y 43 y 42 %; con 12 USD de 5.642 y 5.888 USD y 37 y 35 %; con 16 USD de 4.889 y 4.740 USD y 37 y 29 %; con 24 USD de 4.080 y 4.385 USD y 25 y 21 %. En H035 (180 niveles) y H037 (220) el valor final era de 7.873 y 8.766 USD con caída de 17 %, y con niveles al azar de 4.095 a 5.594 USD con caída de 36 a 39 %. Con una o dos corridas por paso es un indicio y no una medida. Lo que se ve es que el paso fijo da valores parecidos al azar y no a la grilla regular de 180 o 220 niveles, lo que apunta a que el resultado de H035 y H037 no se debe a la forma de la grilla sino a cómo cae con los precios de ETH. No se sabe si un paso fijo más fino (5 o 6 USD) cambia eso: con paso de 5 USD el tope de 250 niveles manda desde que la mitad de abajo del rango pasa de 1.250 USD. Las 40 partidas solo mueven cuándo parte la política, no el camino del precio, así que no miden la suerte de ese camino.',
    'comprobacion': 'El control son H035 (1,509 con 180 niveles) y H037 (1,639 con 220, promedio por semilla), y la grilla al azar de H040 (de 0,45 a 0,82 de promedio). Cuenta como mejora una combinación con puntaje sobre 1,509 y 12 compras al año o más. Mirar el promedio por paso: si es parejo sin picos y queda bajo 1, la ventaja de la grilla con N fijo era suerte de cómo cae con los precios y lo que se puede esperar de ETHUSD fuera de esta muestra es de 0,5 a 0,9; si algún paso pasa de 1,5 con un desvío bajo y sus vecinos también suben, hay una zona real. Mirar también el valor final, la peor caída (pesa la mitad), las compras, el máximo de OA a la vez y el resultado por año. Si la ganadora queda en un borde (paso de 5 o 24 USD) la siguiente lo pasa.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Entre 2 y 250 niveles: la mitad de abajo del rango visto dividida por el paso en USD', 'inicial': 180, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 12 USD', 'inicial': 12.0, 'rango': (12.0, 12.0)},
        'factor_b': {'regla': 'Siempre 0,3', 'inicial': 0.3, 'rango': (0.3, 0.3)},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 3 OA (450 USD); después, el '
                                 'corte de 55 USD',
                        'inicial': 1000.0, 'rango': (55.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Paso entre niveles en USD: "p9" es un nivel cada 9 USD en la mitad de abajo del rango visto. No hay azar en los niveles: la semilla de cada corrida solo fija cuándo parte la política (1 día por semilla)',
              'azar': True, 'semilla': 0, 'semillas': 40, 'opciones': ['p5', 'p6', 'p7', 'p8', 'p9', 'p10', 'p11', 'p12', 'p13', 'p14', 'p16', 'p20', 'p24']},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

K = 3
TOPE_N = 250
N_TOPE_RANGO = 180
CORTE = 55.0
PM_CUPO = 450.0
PLAZO = pd.Timedelta(hours=12)
DESFASE = pd.Timedelta(days=1)

# Lo último que vio la política. Se vacía cuando `e.ts` no avanza: el mismo módulo corre varias combinaciones y semillas
# seguidas y sin eso la siguiente partiría con el estado de la anterior.
_visto = {'ts': None, 'inicio': None, 'expuesta_desde': None}


def _ver(e):
    v = _visto
    if v['ts'] is None or e.ts <= v['ts']:
        v.update(inicio=e.ts, expuesta_desde=None)
    v['ts'] = e.ts
    if e.n_oa == 0:
        v['expuesta_desde'] = None
    elif v['expuesta_desde'] is None:
        v['expuesta_desde'] = e.ts


def _tramo_normal(e, p):
    hasta = e.minimo + 0.5 * (e.maximo - e.minimo)
    paso = float(p.d[1:])
    # Con el paso fijo en USD la cantidad de niveles sigue al rango visto, entre 2 y 250.
    n = int(min(TOPE_N, max(2, round((hasta - e.minimo) / paso))))
    return niv.generar(n, e.minimo, e.maximo, forma=niv.tramo(e.minimo, hasta), oa=e.niveles_oa).niveles


def politica(e, p):
    _ver(e)
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente. Hasta el arranque de la
    # semilla tampoco se entregan niveles, así que no hay compras.
    if not e.actualiza or e.minimo is None or e.ts < _visto['inicio'] + p.semilla * DESFASE:
        return None
    if e.n_oa < K:
        niveles = _tramo_normal(e, p)
    else:
        # Con K OA los niveles van al tope del rango (360 ticks bajo el máximo): ahí casi nunca llega el precio.
        desde = max(e.minimo, e.maximo - 2 * N_TOPE_RANGO * niv.TICK)
        niveles = niv.generar(N_TOPE_RANGO, e.minimo, e.maximo, forma=niv.tramo(desde, e.maximo), oa=e.niveles_oa).niveles
    viejo = _visto['expuesta_desde'] is not None and e.ts - _visto['expuesta_desde'] >= PLAZO
    return Ajuste(niveles=niveles, perdida_max=CORTE if viejo else PM_CUPO)
