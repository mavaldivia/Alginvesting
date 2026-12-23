HIPOTESIS = {
    'id': 'H034',
    'activo': 'ETHUSD',
    'compara_con': 'H032',
    'cambio': 'A en 10, 11, 13, 14 y 16 USD con el corte de 55 USD de la ganadora de H032 (K de 3, 180 niveles), cada una con 20 '
              'arranques distintos (la política parte 0, 1, 2, ... 19 días después de la primera hora) (5 combinaciones por 20 '
              'arranques, 100 corridas). Lo demás igual a H032: 180 niveles en la mitad de abajo del rango visto, hasta 3 OA en las '
              'primeras 12 horas de exposición y, pasado ese plazo, la pérdida máxima baja a 55 USD, factor_B en 0,2 y '
              'regeneración cada hora.',
    'mecanismo': 'En H031, con corte de 45 USD, A de 12 era la mejor y A de 12,5 a 14 se caía (0,07 a 0,27 por semilla) por dos '
                 'días de 2026 en los que se cortaron 22 y 16 OA juntas, con el cupo lleno (39 a 40 OA). En H032 se vio que el '
                 'cupo manda: con corte de 50 a 55 USD el cupo baja a 30 y 27 OA y la caída queda en 16 a 17 %. Con un cupo '
                 'menor, A puede ser mayor sin ese riesgo: la OA tarda más en cerrar por trailing stop con un A mayor, y por eso '
                 'se acumulaban, pero con 27 de tope no pasan de ahí. Con A de 14, cada cierre ganado vale +14 y el empate con '
                 'el corte de 55 USD (el corte cuesta unos -56 USD) está en 80 % de aciertos; con A de 16, 78 %; con A de 10, '
                 '85 %. Con A de 12 acierta el 90 %. No se sabe si un A mayor mantiene esa tasa. Es el mismo eje de H030 y H031 '
                 'pero con otro cupo, por eso no repite lo descartado: A de 12,5 a 14 con 45 USD era un precipicio de cupo; '
                 'aquí el cupo es otro.',
    'comprobacion': 'El control es H032: con la misma política, A de 12 y corte de 55 USD dio 7.662 USD, caída de 16,6 % y 1,411 por '
                    'semilla con las mismas 20 semillas; aquí no hay opción de A de 12, así que se mira la continuidad: el '
                    'valor final, la caída y las compras de A de 11 y de 13 tienen que quedar cerca de los de A de 12 (679 compras, '
                    '37 OA a la vez). Mirar para cada A el máximo de OA a la vez (cupo de 27), el promedio por semilla, el desvío, '
                    'la peor caída máxima, la tasa de aciertos y los cortes de 2026-01-31. Cuenta como mejora una combinación que '
                    'suba el puntaje con el error estándar contra 1,250 (H032). Si la ganadora cae en A de 10 o de 16, bordes, '
                    'sigue otra hipótesis.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'A de 10, 11, 13, 14 o 16 USD', 'inicial': 10.0, 'rango': (10.0, 16.0),
              'opciones': [10.0, 11.0, 13.0, 14.0, 16.0]},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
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
