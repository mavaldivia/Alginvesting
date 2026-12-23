HIPOTESIS = {
    'id': 'H031',
    'activo': 'ETHUSD',
    'compara_con': 'H030',
    'cambio': 'A en 12,5, 13, 13,5 y 14 USD con la política de H030 (K de 3, corte de 45 USD, 180 niveles), cada una con 30 arranques '
              'distintos (la política parte 0, 1, 2, ... 29 días después de la primera hora) (4 combinaciones por 30 arranques, '
              '120 corridas). Lo demás igual a H030: 180 niveles en la mitad de abajo del rango visto, hasta 3 OA en las '
              'primeras 12 horas de exposición y, pasado ese plazo, la pérdida máxima baja a 45 USD, factor_B en 0,2 y '
              'regeneración cada hora.',
    'mecanismo': 'En H030 A de 12 USD fue la mejor (1,311 por semilla, desvío de 0,025, 7.263 USD, caída de 17,5 %), con 595 '
                 'trailing stops de +12,2 USD y 65 cortes de -45,8 USD: acierta el 90 % y el empate está en 79 %. En H029 A de 14 '
                 'dio 0,007 (3.105 USD, caída de 45 %, 2026 en -1.732 USD) con 10 arranques de 3 días. De 12 a 14 el '
                 'resultado cae del mejor al peor de lo probado, y con A de 11 ya había bajado a 0,846 con desvío de 0,237. '
                 'No se sabe si entre 12 y 14 hay una meseta y un salto, o varios saltos chicos. Con A de 12,5, 13 y 13,5 se '
                 've dónde está el salto y cuánto se aleja el 12 de él: si 12,5 y 13 siguen cerca de 1,2, el 12 queda en una '
                 'zona ancha y vale más; si 12,5 ya cae a 0,5, el 12 está pegado a un borde y puede ser suerte de esta '
                 'historia. Cada USD de A son 10 USD de precio con 0,1 ETH, un 0,3 % con ETH en 3.000, así que los saltos son '
                 'entre estrategias casi iguales. Con A de 14 se repite H029 con otros arranques (30 en vez de 10, de a 1 '
                 'día): si da distinto, el 0,007 era un arranque. B queda en 0,2 de A (2,5 a 2,8 USD).',
    'comprobacion': 'Con A de 14 y la semilla 0 tiene que dar lo mismo que la semilla 0 de A de 14 en H029 (la semilla 0 no desfasa '
                    'nada); si no calza, la política está mal. Mirar para cada A el promedio por semilla, el desvío, la peor '
                    'caída máxima, la tasa de aciertos y el resultado de 2026. Cuenta como mejora una combinación que suba el '
                    'puntaje con el error estándar contra 1,218 (H030). Si la ganadora cae en A de 12,5 o de 14, bordes, sigue '
                    'otra hipótesis.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'A de 12,5, 13, 13,5 o 14 USD', 'inicial': 12.5, 'rango': (12.5, 14.0),
              'opciones': [12.5, 13.0, 13.5, 14.0]},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 3 OA (450 USD); después, el '
                                 'corte de 45 USD',
                        'inicial': 1000.0, 'rango': (45.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Con menos de 3 OA, niveles en la mitad de abajo del rango visto; con 3 OA, al tope del rango. No hay '
                       'azar en los niveles: la semilla de cada corrida (0 a 29) solo fija cuándo parte la política (1 día '
                       'por semilla)',
              'azar': True, 'semilla': 0, 'semillas': 30},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

K = 3
CORTE = 45.0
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
