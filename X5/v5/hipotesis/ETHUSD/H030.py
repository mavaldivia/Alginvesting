HIPOTESIS = {
    'id': 'H030',
    'activo': 'ETHUSD',
    'compara_con': 'H029',
    'cambio': 'A en 9, 10, 11 y 12 USD con la política de H029 (K de 3, corte de 45 USD, 180 niveles), cada una con 30 arranques '
              'distintos (la política parte 0, 1, 2, ... 29 días después de la primera hora) (4 combinaciones por 30 arranques, '
              '120 corridas). Lo demás igual a H029: 180 niveles en la mitad de abajo del rango visto, hasta 3 OA en las '
              'primeras 12 horas de exposición y, pasado ese plazo, la pérdida máxima baja a 45 USD, factor_B en 0,2 y '
              'regeneración cada hora. El desfase pasa de 3 días a 1 día por semilla para que 30 arranques no lleguen a los '
              '90 días.',
    'mecanismo': 'En H029 A de 10 USD dio el mejor promedio por semilla (1,152 con 10 arranques de 3 días), con los cinco años en '
                 'ganancia, y quedó entre A de 8 (0,952) y de 14 (0,007). Con solo cinco valores de A no se sabe si es una '
                 'meseta o un pico angosto: con 14 el 2026 pasa de +442 a -1.732 USD, un salto muy brusco para cuatro USD '
                 'más de A. Con A de 9, 11 y 12 se ve cuánto aguanta el resultado alrededor del 10; si 9 y 11 dan 1,10 a 1,15 '
                 'es una meseta, y si 11 ya cae a 0,6 es un pico. Además, el puntaje descuenta el error estándar entre '
                 'semillas: con 10 arranques de A de 10 queda en 0,924 y con 30 el mismo desvío de 0,036 baja el descuento '
                 'de 0,23 a 0,13 y el puntaje sube a unos 1,02; mejora la medición, no la política. Dos hechos por '
                 'confirmar: que la tasa de aciertos de A de 10 (91 %, empate en 82 %) sea lo que decide, y que 12 horas de '
                 'plazo y 45 USD de corte sigan calzando con este A.',
    'comprobacion': 'Con A de 10 y la semilla 0 tiene que dar lo mismo que H029: 7.117 USD, 829 compras y caída de 24,0 % (las semillas 1 a '
                    '29 ya no son las de H029 porque el desfase pasó de 3 a 1 día); si no calza, la política está mal. Mirar '
                    'para cada A el promedio por semilla, el desvío, la peor caída máxima, la tasa de aciertos y el resultado de '
                    '2026. Cuenta como mejora una combinación que suba el puntaje con el error estándar contra 1,047; esperado '
                    'para A de 10: unos 1,02. Si la ganadora cae en A de 9 o de 12, bordes, sigue otra hipótesis.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'A de 9, 10, 11 o 12 USD', 'inicial': 10.0, 'rango': (9.0, 12.0),
              'opciones': [9.0, 10.0, 11.0, 12.0]},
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
