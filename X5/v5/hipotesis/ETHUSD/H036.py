HIPOTESIS = {
    'id': 'H036',
    'activo': 'ETHUSD',
    'compara_con': 'H035',
    'cambio': 'El plazo antes de bajar la pérdida máxima al corte en 0, 6, 24, 48 y 96 horas (hoy son 12) con factor_B de 0,3, A de 12 '
              'USD y corte de 55 USD de la ganadora de H035 (K de 3, 180 niveles), cada una con 20 arranques distintos (la '
              'política parte 0, 1, 2, ... 19 días después de la primera hora) (5 combinaciones por 20 arranques, 100 '
              'corridas). Lo demás igual a H035: 180 niveles en la mitad de abajo del rango visto, hasta 3 OA mientras dura el '
              'plazo y regeneración cada hora. Con 12 horas es H035.',
    'mecanismo': 'Con la pérdida máxima en 450 USD las primeras 12 horas de cada racha de exposición el cupo es de 3 OA y '
                 'las OA no se cortan hasta perder 450 USD; pasado ese plazo la pérdida máxima baja a 55 USD y el cupo a 27. Se '
                 'vio en H021 (una OA) que sin plazo, 0 horas, el puntaje bajaba de 0,670 a 0,633. Con muchas OA el plazo '
                 'cuenta desde la primera compra de la racha, y las OA nuevas que se compran después heredan el corte de 55 USD '
                 'desde el primer minuto: con un plazo corto una caída de 55 USD de pérdida las corta sin tiempo para rebotar. '
                 'Con un plazo largo (48 o 96 horas) pasan los primeros días de una caída sin cortar: el cupo queda en 3 OA los '
                 'primeros 48 horas, lo que limita cuántas se abren al principio, pero las que ya están pueden perder hasta '
                 '450 USD cada una, el equivalente de 8 cortes. No se sabe de qué lado pesa más; la prueba mide ambos. '
                 'Si la ganadora cae en 96 horas, el plazo sigue creciendo y la política se parece más a una de 3 OA a '
                 'la vez que a una de 27.',
    'comprobacion': 'El control es H035: con factor_B de 0,3, A de 12 y corte de 55 USD, las mismas 20 semillas dieron 7.873 USD, caída '
                    'de 16,8 %, 700 compras y 1,454 por semilla; aquí no hay opción de 12 horas, así que se mira la continuidad: '
                    'los resultados de 6 y de 24 horas tienen que quedar cerca de esos números si el efecto es parejo. Mirar para '
                    'cada plazo el máximo de OA a la vez, la tasa de aciertos, la peor caída máxima, el resultado de 2022 y de '
                    '2026 y el promedio por semilla con su desvío. Cuenta como mejora una combinación que suba el puntaje con el '
                    'error estándar contra 1,348 (H035). Si la ganadora cae en 0 horas o en 96, bordes, sigue otra hipótesis.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 12 USD', 'inicial': 12.0, 'rango': (12.0, 12.0)},
        'factor_b': {'regla': 'Siempre 0,3', 'inicial': 0.3, 'rango': (0.3, 0.3)},
        'perdida_max': {'regla': 'Hasta el plazo (0, 6, 24, 48 o 96 horas de exposición), la que da el cupo de 3 OA (450 USD); '
                                 'después, el corte de 55 USD',
                        'inicial': 1000.0, 'rango': (55.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Con menos de 3 OA, niveles en la mitad de abajo del rango visto; con 3 OA, al tope del rango. La '
                       'opción es el plazo en horas. No hay azar en los niveles: la semilla de cada corrida (0 a 19) solo '
                       'fija cuándo parte la política (1 día por semilla)',
              'azar': True, 'semilla': 0, 'semillas': 20,
              'opciones': ['h0', 'h6', 'h24', 'h48', 'h96']},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

K = 3
CORTE = 55.0
PM_CUPO = 450.0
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
    viejo = _visto['expuesta_desde'] is not None and e.ts - _visto['expuesta_desde'] >= pd.Timedelta(hours=int(p.d[1:]))
    return Ajuste(niveles=niveles, perdida_max=CORTE if viejo else PM_CUPO)
