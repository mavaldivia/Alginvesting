HIPOTESIS = {
    'id': 'H026',
    'activo': 'ETHUSD',
    'compara_con': 'H025',
    'cambio': 'N en 10, 20, 40, 80 y 180 niveles con las dos políticas de H025 que mejor aguantaron los arranques (K de 3 con corte '
              'de 45 USD y K de 4 con 15 USD), cada una con 10 arranques distintos (la política parte 0, 3, 6, ... 27 días '
              'después de la primera hora) (10 combinaciones por 10 arranques, 100 corridas). Lo demás igual a H025: hasta K OA '
              'en las primeras 12 horas de exposición y, pasado ese plazo, la pérdida máxima baja al corte; los niveles en la '
              'mitad de abajo del rango visto, A en 6 USD, factor_B en 0,2 y regeneración cada hora. Con N de 180 es H025 otra '
              'vez.',
    'mecanismo': 'En H024 y H025 el máximo de OA a la vez llegó a 30 o 50 aunque K era 3 o 4: la política solo cambia los niveles '
                 'cada hora, y si el precio cae en esa hora, cada nivel que cruza compra una OA (28 compras en una hora el '
                 '2022-02-27). Con la pérdida máxima en 15 o 45 USD el cupo de la cuenta es de 100 o 33 OA y no frena nada. Como '
                 'las OA cuentan dentro de N (X5V5_niveles.generar), N es el tope real de OA más OE: con N de 20 no puede haber '
                 'más de 20 OA a la vez. Es la forma de acotar la exposición sin tocar el corte. El costo es que con pocos '
                 'niveles la grilla es más gruesa (con N de 20 y, digamos, un rango visto de 3.000 USD, un nivel cada 75 USD en la '
                 'mitad de abajo), así que hay menos compras en cada caída. En H013 N no movía nada con 1 OA; aquí sí tiene que '
                 'moverlo, porque ahora hay muchas OA a la vez. Lo esperado: el valor final baja con N y la peor caída también; '
                 'no se sabe si el puntaje sube. Se miden 10 arranques por combinación porque H025 mostró que con una sola '
                 'corrida el resultado no dice nada (K de 3 con 45 USD da 1,047 con el arranque 0 y 0,55 con el 19).',
    'comprobacion': 'Con N de 180 y semillas 0 a 9 tiene que dar lo mismo que las semillas 0 a 9 de H025: K de 3 con 45 USD 6.753 USD '
                    'con la semilla 0 y 1.617 compras; K de 4 con 15 USD 5.093 USD con la semilla 0 y 2.651 compras; si no calza, la '
                    'política está mal. Mirar el máximo de OA a la vez de cada N (no puede pasar de N), las compras, el promedio '
                    'de puntaje por semilla, su desvío y la peor caída. Cuenta como mejora una combinación que suba el puntaje '
                    'contra 1,047, y para pasar a la mejor robusta de ahora (0,640 de H023, con 20 arranques) hace falta que el '
                    'puntaje con el error estándar la supere. Si la ganadora cae en N de 10 o de 180, bordes, sigue otra '
                    'hipótesis.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'N de 10, 20, 40, 80 o 180 niveles', 'inicial': 180, 'rango': (10, 180),
              'opciones': [10, 20, 40, 80, 180]},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 3 o 4 OA (450 o 350 USD); '
                                 'después, el corte de 15 o 45 USD',
                        'inicial': 1000.0, 'rango': (15.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Con menos de K OA, niveles en la mitad de abajo del rango visto; con K OA, al tope del rango. No hay '
                       'azar en los niveles: la semilla de cada corrida (0 a 9) solo fija cuándo parte la política (3 días '
                       'por semilla)',
              'azar': True, 'semilla': 0, 'semillas': 10,
              'opciones': ['k3_c45', 'k4_c15']},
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
