HIPOTESIS = {
    'id': 'H032',
    'activo': 'ETHUSD',
    'compara_con': 'H030',
    'cambio': 'El corte en 30, 35, 40, 50 y 55 USD con A de 12 USD y la política de H030 (K de 3, 180 niveles), cada una con 20 '
              'arranques distintos (la política parte 0, 1, 2, ... 19 días después de la primera hora) (5 combinaciones por 20 '
              'arranques, 100 corridas). Lo demás igual a H030: 180 niveles en la mitad de abajo del rango visto, hasta 3 OA en las '
              'primeras 12 horas de exposición y, pasado ese plazo, la pérdida máxima baja al corte, factor_B en 0,2 y '
              'regeneración cada hora. Con corte de 45 USD es H030 con 20 de sus 30 arranques.',
    'mecanismo': 'En H030 A de 12 con corte de 45 USD fue la mejor (1,311 por semilla, 7.263 USD, caída de 17,5 %), con 595 trailing '
                 'stops de +12,2 USD y 65 cortes de -45,8 USD; en H031 se vio que está pegada a un precipicio de A y que la '
                 'diferencia con A de 12,5 sale de dos días de 2026 (2026-01-31 y 2026-02-05, con 22 y 16 cortes juntos). El '
                 'corte es lo que fija cuánto cuesta cada una de esas OA y, por el cupo (0,5 x cuenta / pérdida máxima), cuántas '
                 'caben a la vez: con 30 USD el cupo es de 50 OA y cada corte pierde unos -31 USD, con 55 USD son 27 y -56. Una '
                 'caída que corta todo el cupo pierde lo mismo en cualquiera (la mitad de la cuenta, 1.500 USD), pero con un '
                 'corte menor se cortan más OA que habrían rebotado, y con uno mayor se aguantan más rebotes y las que no '
                 'rebotan pierden más. En H024 con A de 6 el corte de 45 dio 1,047 y los de 15 y 30 USD 0,588 y 0,626, pero '
                 'con una sola corrida y otro A. Aquí con A de 12 y 20 arranques se ve si el 45 es una zona buena o el '
                 'pico de esa grilla. Acierta el 90 % y el empate con 45 USD está en 79 %: con 30 USD el empate baja a 72 % '
                 'de aciertos (menos exigente), pero se cortan más OA.',
    'comprobacion': 'No hay una opción de corte de 45 USD aquí; el control es H030: con las semillas 0 a 19 de H030 con A de 12 (que '
                    'son las mismas de esta prueba) se compara el promedio de puntaje de cada corte contra el de ese subconjunto '
                    '(1,311 con las 30 semillas). Mirar para cada corte el promedio por semilla, el desvío, la peor caída máxima, '
                    'el máximo de OA a la vez (tiene que quedar cerca del cupo: 50, 43, 37, 30 o 27), la tasa de aciertos y el '
                    'resultado de 2026. Cuenta como mejora una combinación que suba el puntaje con el error estándar contra 1,218 '
                    '(H030). Si la ganadora cae en el corte de 30 o de 55 USD, bordes, sigue otra hipótesis.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 12 USD', 'inicial': 12.0, 'rango': (12.0, 12.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 3 OA (450 USD); después, el '
                                 'corte de 30, 35, 40, 50 o 55 USD',
                        'inicial': 1000.0, 'rango': (30.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Con menos de 3 OA, niveles en la mitad de abajo del rango visto; con 3 OA, al tope del rango. La '
                       'opción es el corte (30, 35, 40, 50 o 55 USD). No hay azar en los niveles: la semilla de cada corrida '
                       '(0 a 19) solo fija cuándo parte la política (1 día por semilla)',
              'azar': True, 'semilla': 0, 'semillas': 20,
              'opciones': ['c30', 'c35', 'c40', 'c50', 'c55']},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

K = 3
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
    return Ajuste(niveles=niveles, perdida_max=float(p.d[1:]) if viejo else PM_CUPO)
