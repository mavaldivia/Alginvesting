HIPOTESIS = {
    'id': 'H025',
    'activo': 'ETHUSD',
    'compara_con': 'H024',
    'cambio': 'Medir cuánta suerte hay en el 1,047 de H024: las políticas de K de 3 con corte de 45 y de 30 USD, K de 2 con 45 USD y '
              'K de 4 con 15 USD, cada una con 20 arranques distintos (la política parte 0, 3, 6, ... 57 días después de la '
              'primera hora) (4 opciones por 20 arranques, 80 corridas). La política es la de H024: hasta K OA a la vez en las '
              'primeras 12 horas de exposición y, pasado ese plazo, la pérdida máxima baja al corte; 180 niveles en la mitad '
              'de abajo del rango visto, A en 6 USD, factor_B en 0,2 y regeneración cada hora.',
    'mecanismo': 'En H024 cada combinación fue una sola corrida y el resultado salta mucho entre vecinas: K de 3 con 45 USD da '
                 '1,047 y con 30 USD 0,626; K de 4 con 15 USD da 0,751 y con 30 USD -1,057 (caída de 80 %). El máximo de OA a la '
                 'vez llegó a 34 y hubo compras de 28 niveles en una sola hora (2022-02-27), así que lo que decide es en qué hora '
                 'cae cada racha y qué hace el precio después, y con una sola historia de ETH no se sabe cuánto es suerte. En H023 '
                 'correr la política con 20 arranques desfasados de a 3 días (el primer nivel se entrega recién al día 0, 3, 6, '
                 '... 57) midió el promedio y la dispersión del corte de 1 OA: 0,672 y desvío de 0,007. Aquí se espera mucho más '
                 'desvío, porque con tantas OA abiertas una caída de unos días las corta varias a la vez (121 cortes de -46 USD '
                 'en H024, 59 en 2022). Si el 1,047 es suerte, el promedio de la política con los 20 arranques baja cerca de los '
                 '0,6 de sus vecinas y el desvío resta puntaje (el error estándar F3 pesa 20 veces). Si es de verdad, el promedio '
                 'queda sobre 0,67 y la caída promedio cerca de 28 %. La semilla 0 no desfasa nada y tiene que dar lo de H024.',
    'comprobacion': 'La semilla 0 de cada opción tiene que dar lo mismo que H024: K de 3 con 45 USD 6.753 USD, 1.617 compras; K de '
                    '3 con 30 USD 5.928 USD, 1.847 compras; K de 2 con 45 USD 4.453 USD, 875 compras; K de 4 con 15 USD 5.144 USD, '
                    '2.695 compras; si no calza, la política está mal. Mirar para cada opción el promedio de puntaje por semilla, su '
                    'desvío, la peor caída máxima entre semillas y cuántas semillas quedan bajo 3.000 USD o con caída de más de 50 '
                    '%. Cuenta como mejora una opción cuyo puntaje con las 20 semillas suba contra 1,047; esperado: no lo hace. '
                    'Contra H023 (1 OA, 0,672 por semilla, 3.381 USD), diferencia pareada por semilla en valor final y en peor '
                    'caída.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 2, 3 o 4 OA (650, 450 o 350 USD); '
                                 'después, el corte de 15, 30 o 45 USD',
                        'inicial': 1000.0, 'rango': (15.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Con menos de K OA, niveles en la mitad de abajo del rango visto; con K OA, al tope del rango. No hay '
                       'azar en los niveles: la semilla de cada corrida (0 a 19) solo fija cuándo parte la política (3 días '
                       'por semilla)',
              'azar': True, 'semilla': 0, 'semillas': 20,
              'opciones': ['k3_c45', 'k3_c30', 'k2_c45', 'k4_c15']},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

PLAZO = pd.Timedelta(hours=12)
DESFASE = pd.Timedelta(days=3)
# Pérdida máxima que deja el cupo de K OA con fracción 0,5 y 3.000 USD de cuenta (piso de 0,5 x cuenta / pérdida máxima).
PM_CUPO = {1: 1000.0, 2: 650.0, 3: 450.0, 4: 350.0, 6: 230.0}

# Lo último que vio la política. Se vacía cuando `e.ts` no avanza: el mismo módulo corre varias combinaciones seguidas
# y sin eso la segunda partiría con el estado de la primera.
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
    k, c = p.d.split('_')
    k, corte = int(k[1:]), float(c[1:])
    if e.n_oa < k:
        niveles = _tramo_normal(e, p)
    else:
        # Con K OA los niveles van al tope del rango (360 ticks bajo el máximo): ahí casi nunca llega el precio.
        desde = max(e.minimo, e.maximo - 2 * p.n * niv.TICK)
        niveles = niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(desde, e.maximo), oa=e.niveles_oa).niveles
    viejo = _visto['expuesta_desde'] is not None and e.ts - _visto['expuesta_desde'] >= PLAZO
    return Ajuste(niveles=niveles, perdida_max=corte if viejo else PM_CUPO[k])
