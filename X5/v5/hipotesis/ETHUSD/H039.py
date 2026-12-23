HIPOTESIS = {
    'id': 'H039',
    'activo': 'ETHUSD',
    'compara_con': 'H037',
    'cambio': 'Los niveles de abajo se reparten al azar entre el mínimo y la mitad del rango visto, en vez de en forma regular, con N en 100, 140, '
              '180, 220 y 300 niveles, factor_B de 0,3, A de 12 USD y corte de 55 USD de H037 (K de 3, plazo de 12 horas). Cada '
              'combinación corre 20 semillas: la semilla fija el reparto al azar (el mismo en todas las horas de esa corrida) y '
              'también cuándo parte la política (1 día por semilla, como en H037) (5 combinaciones por 20 semillas, 100 '
              'corridas). Lo demás igual a H037: hasta 3 OA en las primeras 12 horas de exposición y regeneración cada hora.',
    'mecanismo': 'En H037 y H038 el puntaje de N no fue una curva: 0,46 con 100, 0,52 con 140, 1,45 con 180, 0,63 con 200, '
                 '0,51 con 210, 1,64 con 220, 1,17 con 230, 0,56 con 240, 0,67 con 260 y 0,50 con 300. Los 20 arranques de esos '
                 'tests solo cambian cuándo parte la política, no la grilla de niveles, y la grilla regular con N niveles es una sola '
                 'por cada N: el desvío entre semillas era de 0,01 a 0,03 y el salto entre dos N vecinas de 1,1. Una hipótesis es que '
                 'cada N cae bien o mal según cómo quedan los niveles frente a los precios de ETH (los máximos y mínimos de '
                 'meses pasados), y que eso es suerte de la grilla. Si es así, con 20 repartos al azar por cada N el puntaje '
                 'promedio debería quedar parejo entre N y bajo lo que dieron 180 y 220 con la grilla regular, y el desvío entre '
                 'semillas sería grande. Si en cambio 220 sigue ganando con azar, N de 220 tiene algo real. No se sabe cuál de '
                 'las dos es. Con el azar el error estándar F3 mide la suerte de la grilla, así que el puntaje de esta '
                 'hipótesis es el que se puede esperar fuera de la muestra mejor que el de H037.',
    'comprobacion': 'El control son H035 (N de 180) y H037 (los otros cuatro N): con la grilla regular las mismas 20 semillas '
                    'dieron 0,464, 0,520, 1,454, 1,639 y 0,495 por semilla para N de 100, 140, 180, 220 y 300. Aquí se '
                    'compara cada N contra su regular, semilla a semilla (la semilla es la misma). Mirar para cada N el promedio '
                    'por semilla con su desvío, el mejor y el peor valor final, la peor caída máxima y el resultado de 2022 y de '
                    '2026. Cuenta como mejora una combinación que suba el puntaje con el error estándar contra 1,511 (H037); '
                    'se espera que ninguna lo haga. Si la ganadora cae en N de 100 o de 300, bordes, sigue otra hipótesis.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'N de 100, 140, 180, 220 o 300 niveles', 'inicial': 100, 'rango': (2, 300),
              'opciones': [100, 140, 180, 220, 300]},
        'a': {'regla': 'Siempre 12 USD', 'inicial': 12.0, 'rango': (12.0, 12.0)},
        'factor_b': {'regla': 'Siempre 0,3', 'inicial': 0.3, 'rango': (0.3, 0.3)},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 3 OA (450 USD); después, el '
                                 'corte de 55 USD',
                        'inicial': 1000.0, 'rango': (55.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Con menos de 3 OA, niveles al azar en la mitad de abajo del rango visto (la semilla fija el reparto); con '
                       '3 OA, al tope del rango. La semilla de cada corrida (0 a 19) también fija cuándo parte la política '
                       '(1 día por semilla)',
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
    return niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(e.minimo, hasta), modo='azar', semilla=p.semilla,
                       oa=e.niveles_oa).niveles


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
