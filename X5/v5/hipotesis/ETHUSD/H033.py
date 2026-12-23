HIPOTESIS = {
    'id': 'H033',
    'activo': 'ETHUSD',
    'compara_con': 'H032',
    'cambio': 'El corte en 60, 70, 80, 100 y 130 USD con A de 12 USD y la política de H032 (K de 3, 180 niveles), cada una con 20 '
              'arranques distintos (la política parte 0, 1, 2, ... 19 días después de la primera hora) (5 combinaciones por 20 '
              'arranques, 100 corridas). Lo demás igual a H032: 180 niveles en la mitad de abajo del rango visto, hasta 3 OA en las '
              'primeras 12 horas de exposición y, pasado ese plazo, la pérdida máxima baja al corte, factor_B en 0,2 y '
              'regeneración cada hora.',
    'mecanismo': 'En H032 el puntaje por semilla subió de forma pareja con el corte, de 1,311 con 45 USD a 1,338 con 50 y 1,411 con 55 '
                 '(valor final de 7.263 a 7.662 USD y caída de 17 %), y se desplomó bajo 40 USD, donde el cupo (0,5 x cuenta / '
                 'pérdida máxima) llega a 37 a 50 OA y una caída las corta todas juntas. 55 USD era el borde de lo probado. Con '
                 'un corte mayor el cupo baja: 60 USD son 25 OA, 80 son 18 y 130 son 11, y cada corte pierde más (unos -61, '
                 '-81 y -131 USD). Dos efectos se oponen: menos OA a la vez significa menos caída cuando todo se corta (con 130 '
                 'USD, 11 OA por 131 son unos 1.440 USD, el mismo 48 % de la cuenta que el cupo completo de cualquier corte, '
                 'pero con menos cortes en total) y menos compras; en cambio un corte lejos aguanta rebotes que uno cercano '
                 'cortaría. Con H027 (A de 6) el corte de 60 USD dio 0,825 contra 1,042 con 45, es decir que la zona buena depende de A. '
                 'Se prueba aquí con A de 12. Si la ganadora cae en 130 USD el puntaje seguiría subiendo y el cupo bajo '
                 'ya no se parecería a la política que se está midiendo (11 OA a la vez).',
    'comprobacion': 'El control es H032: con la misma política y 20 arranques, 55 USD dio 7.662 USD, caída de 16,6 % y 1,411 por '
                    'semilla; aquí no hay opción de 55 USD, así que se mira la continuidad: el valor final, la caída y las compras '
                    'de 60 USD tienen que quedar cerca de los de 55 USD (679 compras). Mirar para cada corte el máximo de OA a '
                    'la vez (cupo de 25, 21, 18, 15 y 11), el promedio por semilla, el desvío, la peor caída máxima y los '
                    'resultados de 2022 y 2026. Cuenta como mejora una combinación que suba el puntaje con el error estándar '
                    'contra 1,250 (H032). Si la ganadora cae en 130 USD, borde, sigue otra hipótesis.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 12 USD', 'inicial': 12.0, 'rango': (12.0, 12.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 3 OA (450 USD); después, el '
                                 'corte de 60, 70, 80, 100 o 130 USD',
                        'inicial': 1000.0, 'rango': (60.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Con menos de 3 OA, niveles en la mitad de abajo del rango visto; con 3 OA, al tope del rango. La '
                       'opción es el corte (60, 70, 80, 100 o 130 USD). No hay azar en los niveles: la semilla de cada corrida '
                       '(0 a 19) solo fija cuándo parte la política (1 día por semilla)',
              'azar': True, 'semilla': 0, 'semillas': 20,
              'opciones': ['c60', 'c70', 'c80', 'c100', 'c130']},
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
