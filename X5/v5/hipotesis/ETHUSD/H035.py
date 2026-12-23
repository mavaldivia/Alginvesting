HIPOTESIS = {
    'id': 'H035',
    'activo': 'ETHUSD',
    'compara_con': 'H032',
    'cambio': 'factor_B en 0,1, 0,3, 0,5 y 0,8 con A de 12 USD y el corte de 55 USD de la ganadora de H032 (K de 3, 180 niveles), cada '
              'una con 20 arranques distintos (la política parte 0, 1, 2, ... 19 días después de la primera hora) (4 '
              'combinaciones por 20 arranques, 80 corridas). Lo demás igual a H032: 180 niveles en la mitad de abajo del rango '
              'visto, hasta 3 OA en las primeras 12 horas de exposición y, pasado ese plazo, la pérdida máxima baja a 55 USD y '
              'regeneración cada hora. Con factor_B de 0,2 es H032.',
    'mecanismo': 'Con factor_B de 0,2 y A de 12 el stop del trailing queda a 2,4 USD del máximo (unos 24 USD de precio con 0,1 ETH, '
                 'menos de un 1 % con ETH en 3.000) y la OA cierra con unos +12,2 USD: el stop sale apenas el precio retrocede. '
                 'En la época de una sola OA (H017) factor_B no movió el puntaje, pero entonces las ganancias venían de '
                 'cientos de cierres de +6 y lo que decidía eran dos OA colgadas. Ahora hay 595 a 700 cierres con unos +12 y '
                 '65 cortes de -46 a -56 USD, y cada trailing stop que deja correr una subida un poco más pesa distinto: con '
                 'factor_B de 0,5 el stop queda a 6 USD (60 USD de precio) del máximo y una OA que sube 100 USD y se da vuelta '
                 'cierra con +4 en vez de +9; si la subida sigue, cierra con +40 en vez de +12 y de eso sale una ganancia mayor. '
                 'Con factor_B de 0,1 pasa lo contrario: el stop queda a 1,2 USD y los cierres son más seguros pero más chicos. '
                 'No se sabe de qué lado pesa más: el 90 % de aciertos de A de 12 se podría perder si el stop queda lejos, y el '
                 'empate con el corte de 55 USD está en 79 %. B queda sobre el piso de 0,25 USD con 0,1 (1,2 USD).',
    'comprobacion': 'El control es H032: con factor_B de 0,2 las mismas 20 semillas dieron 7.662 USD, caída de 16,6 %, 679 compras y '
                    '1,411 por semilla; aquí no hay opción de 0,2, así que se mira la continuidad: los resultados de 0,1 y de '
                    '0,3 tienen que quedar cerca de esos números si el efecto es parejo. Mirar para cada factor_B la tasa de '
                    'aciertos (cierres por trailing stop sobre el total), la ganancia media por cierre, el valor final, la peor '
                    'caída máxima y el promedio por semilla con su desvío. Cuenta como mejora una combinación que suba el '
                    'puntaje con el error estándar contra 1,250 (H032). Si la ganadora cae en factor_B de 0,1 o de 0,8, bordes, '
                    'sigue otra hipótesis.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 12 USD', 'inicial': 12.0, 'rango': (12.0, 12.0)},
        'factor_b': {'regla': 'factor_B de 0,1, 0,3, 0,5 o 0,8', 'inicial': 0.1, 'rango': (0.1, 0.8),
                     'opciones': [0.1, 0.3, 0.5, 0.8]},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 3 OA (450 USD); después, el '
                                 'corte de 55 USD',
                        'inicial': 1000.0, 'rango': (55.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Con menos de 3 OA, niveles en la mitad de abajo del rango visto; con 3 OA, al tope del rango. No hay '
                       'azar en los niveles: la semilla de cada corrida (0 a 19) solo fija cuándo parte la política (1 día '
                       'por semilla)',
              'azar': True, 'semilla': 0, 'semillas': 20},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

K = 3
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
    return niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(e.minimo, hasta), oa=e.niveles_oa).niveles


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
        desde = max(e.minimo, e.maximo - 2 * p.n * niv.TICK)
        niveles = niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(desde, e.maximo), oa=e.niveles_oa).niveles
    viejo = _visto['expuesta_desde'] is not None and e.ts - _visto['expuesta_desde'] >= PLAZO
    return Ajuste(niveles=niveles, perdida_max=CORTE if viejo else PM_CUPO)
