HIPOTESIS = {
    'id': 'H038',
    'activo': 'ETHUSD',
    'compara_con': 'H037',
    'cambio': 'N en 200, 210, 230, 240 y 260 niveles con factor_B de 0,3, A de 12 USD y corte de 55 USD de la ganadora de H037 (K de 3, '
              'plazo de 12 horas), cada una con 20 arranques distintos (la política parte 0, 1, 2, ... 19 días después de la '
              'primera hora) (5 combinaciones por 20 arranques, 100 corridas). Lo demás igual a H037: niveles en la mitad de abajo '
              'del rango visto, hasta 3 OA en las primeras 12 horas de exposición y regeneración cada hora. Con N de 220 es '
              'H037.',
    'mecanismo': 'En H037 el promedio por semilla fue de 0,464 con N de 100, 0,520 con 140, 1,454 con 180, 1,639 con 220 y 0,495 con '
                 '300. Una curva así no es suave: sube 1,0 entre 140 y 180 y baja 1,1 entre 220 y 300. Hay dos lecturas. Una es '
                 'que la zona buena de N es angosta (entre 180 y 260, por ejemplo) y 220 es lo mejor de lo que se miró. La otra '
                 'es que 220 es una suerte de la grilla: con 220 niveles en un rango de unos 1.500 USD, el nivel cae cada 7 USD de '
                 'precio, y si ese paso hace que dos niveles queden a una distancia que se parece a A (120 USD de precio), las OA '
                 'se agrupan de una forma que no se repite con 210 o 230. Con 200, 210, 230, 240 y 260 se ve cuál de las dos es. '
                 'Si 210 y 230 quedan cerca de 220, es una zona y se puede confiar; si caen cerca de 0,5, es un solo número con '
                 'suerte y se descarta. No se sabe cuál de las dos es.',
    'comprobacion': 'El control es H037: con N de 220 las mismas 20 semillas dieron 8.766 USD, caída de 17,4 %, 802 compras y 1,639 por '
                    'semilla; aquí no hay opción de 220, así que se mira la continuidad: los resultados de 210 y de 230 tienen que '
                    'quedar cerca de esos números si 220 es una zona. Mirar para cada N el máximo de OA a la vez, las compras, '
                    'la peor caída máxima, el resultado de 2022 y de 2026 y el promedio por semilla con su desvío. Cuenta como '
                    'mejora una combinación que suba el puntaje con el error estándar contra 1,511 (H037). Si la ganadora cae en '
                    'N de 200 o de 260, bordes, sigue otra hipótesis.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'N de 200, 210, 230, 240 o 260 niveles', 'inicial': 200, 'rango': (200, 260),
              'opciones': [200, 210, 230, 240, 260]},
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
