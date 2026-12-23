HIPOTESIS = {
    'id': 'H037',
    'activo': 'ETHUSD',
    'compara_con': 'H035',
    'cambio': 'N en 100, 140, 220 y 300 niveles con factor_B de 0,3, A de 12 USD y corte de 55 USD de la ganadora de H035 (K de 3, '
              'plazo de 12 horas), cada una con 20 arranques distintos (la política parte 0, 1, 2, ... 19 días después de la '
              'primera hora) (4 combinaciones por 20 arranques, 80 corridas). Lo demás igual a H035: niveles en la mitad de abajo '
              'del rango visto, hasta 3 OA en las primeras 12 horas de exposición y regeneración cada hora. Con N de 180 es '
              'H035.',
    'mecanismo': 'En H026 y H027 (A de 6 y corte de 45 USD) N de 180 fue el mejor entre 10 y 720: con 80 y con 360 el puntaje por '
                 'semilla bajaba a 0,58 y 0,13, y con N de 360 se juntaban hasta 37 OA a la vez en grillas más finas que A. Con '
                 'A de 12, corte de 55 USD y factor_B de 0,3 las cuentas son otras: cada nivel gana unos +12 USD en vez de +6, '
                 'y con 27 OA de cupo la grilla de 180 niveles sobre la mitad de abajo del rango (digamos 1.500 USD, un '
                 'nivel cada 8 USD) queda más fina que A de 12 (120 USD de precio con 0,1 ETH): hay unos 15 niveles dentro del '
                 'mismo rebote de A. Con N de 100 el nivel cae cada 15 USD y con 300 cada 5 USD. Menos niveles reducen las '
                 'compras juntas en una hora de caída (y el golpe del 2026-01-31); más niveles dan más compras por rebote. '
                 'Con 1 OA a la vez N no movía nada (H013); con el cupo de 27 sí. Como los otros ejes quedaron en una meseta '
                 'o en un pico, aquí se ve si 180 sigue siendo el mejor con los parámetros nuevos.',
    'comprobacion': 'El control es H035: con N de 180 las mismas 20 semillas dieron 7.873 USD, caída de 16,8 %, 700 compras y '
                    '1,454 por semilla; aquí no hay opción de 180, así que se mira la continuidad: los resultados de 140 y de '
                    '220 tienen que quedar cerca de esos números si el efecto es parejo. Mirar para cada N el máximo de OA a la '
                    'vez (no puede pasar de N), las compras, la tasa de aciertos, la peor caída máxima y el promedio por semilla '
                    'con su desvío. Cuenta como mejora una combinación que suba el puntaje con el error estándar contra 1,348 '
                    '(H035). Si la ganadora cae en N de 100 o de 300, bordes, sigue otra hipótesis.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'N de 100, 140, 220 o 300 niveles', 'inicial': 100, 'rango': (100, 300),
              'opciones': [100, 140, 220, 300]},
        'a': {'regla': 'Siempre 12 USD', 'inicial': 12.0, 'rango': (12.0, 12.0)},
        'factor_b': {'regla': 'Siempre 0,3', 'inicial': 0.3, 'rango': (0.3, 0.3)},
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
