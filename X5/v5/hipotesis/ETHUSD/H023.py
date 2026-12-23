HIPOTESIS = {
    'id': 'H023',
    'activo': 'ETHUSD',
    'compara_con': 'H021',
    'cambio': 'Medir cuánta suerte hay en el 0,670 de H021: las mismas políticas de corte por tiempo, cada una con 20 arranques '
              'distintos (la política parte 0, 3, 6, ... 57 días después de la primera hora). Las opciones son la de H021 (a las '
              '12 horas de abierta la OA, la pérdida máxima baja a 30 USD), a las 24 horas con 30 USD, a las 12 horas con 15 USD, a '
              'las 24 horas con 10 USD, el corte propio de 150 USD desde que abre la OA (la ganadora de H015) y una sin corte por '
              'tiempo (6 opciones por 20 arranques, 120 corridas). Lo demás igual a H021: 1 OA a la vez, 180 niveles en la mitad '
              'de abajo del rango visto, A en 6 USD, factor_B en 0,2 y regeneración cada hora.',
    'mecanismo': 'En H019 a H022 cada combinación fue una sola corrida, así que no hay dispersión que medir (el error estándar F3 sale '
                 '0) y el puntaje de la mejor queda inflado. Se vio que es ruidoso: con 30 USD y 12 horas da 0,670, con 24 horas '
                 '0,646 y con 6 horas 0,645; con 20 USD en vez de 30 baja de 0,670 a 0,583; con A de 9 en vez de 6, 0,634 en vez '
                 'de 0,670. En 2022 hay una OA colgada que se lleva casi todo según cuándo se compre (en H020 con corte de 30 '
                 'USD, 2022 daba -16 USD y en H021 +29 con el mismo corte, solo moviendo el plazo de 24 a 12 horas), y esa '
                 'compra depende de la hora en que parta la política. Si el arranque se corre 3 días por semilla (0 a 57 días), '
                 'cada corrida compra en otras horas y cae en otras caídas, sin tocar el comportamiento de la política. Con 20 '
                 'arranques se mide el promedio, la dispersión y la diferencia pareada entre políticas. Lo esperado: el '
                 'promedio de la política de H021 queda bajo 0,670 (se eligió la mejor entre muchas) y el error estándar '
                 'resta puntaje. No se sabe si el corte por tiempo gana a no cortarlo; la comparación pareada con la opción sin '
                 'corte lo dice. La semilla 0 no desfasa nada y tiene que dar lo de H021.',
    'comprobacion': 'La semilla 0 con 12 horas y 30 USD tiene que dar lo mismo que H021 (3.372 USD, caída de 4,1 %, 283 compras); '
                    'con 24 horas y 30 USD lo de H020 (3.333 USD, 273 compras) y con corte propio de 150 USD desde que abre la OA lo de '
                    'H015 (3.198 USD, 107 compras); si no calza, la política está mal. Mirar para cada opción el promedio de '
                    'puntaje por semilla, su desvío y la confiabilidad del promedio, y la diferencia pareada por semilla contra '
                    'la opción sin corte: mejora si pasa de 2 errores estándar. Cuenta como mejora una opción cuyo puntaje con '
                    'las 20 semillas suba contra 0,670; esperado: no lo hace. Máximo de OA a la vez en 1.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': '1.000 USD, salvo con una OA abierta pasado el plazo de la opción: 10, 15, 30 o 150 USD',
                        'inicial': 1000.0, 'rango': (10.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Con OA abierta los niveles van al tope del rango; pasado el plazo de la opción, la pérdida máxima baja '
                       'al corte; sin OA, la mitad de abajo del rango visto. No hay azar en los niveles: la semilla de cada '
                       'corrida (0 a 19) solo fija cuándo parte la política (3 días por semilla)',
              'azar': True, 'semilla': 0, 'semillas': 20,
              'opciones': ['sin', 'h12_c30', 'h24_c30', 'h12_c15', 'h24_c10', 'h0_c150']},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

DESFASE = pd.Timedelta(days=3)

# Lo último que vio la política. Se vacía cuando `e.ts` no avanza: el mismo módulo corre varias combinaciones y semillas
# seguidas y sin eso la siguiente partiría con el estado de la anterior.
_visto = {'ts': None, 'inicio': None, 'abierta_desde': None}


def _ver(e):
    v = _visto
    if v['ts'] is None or e.ts <= v['ts']:
        v.update(inicio=e.ts, abierta_desde=None)
    v['ts'] = e.ts
    if e.n_oa == 0:
        v['abierta_desde'] = None
    elif v['abierta_desde'] is None:
        v['abierta_desde'] = e.ts


def _tramo_normal(e, p):
    hasta = e.minimo + 0.5 * (e.maximo - e.minimo)
    return niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(e.minimo, hasta), oa=e.niveles_oa).niveles


def politica(e, p):
    _ver(e)
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente. Hasta el arranque de la
    # semilla tampoco se entregan niveles, así que no hay compras.
    if not e.actualiza or e.minimo is None or e.ts < _visto['inicio'] + p.semilla * DESFASE:
        return None
    if e.n_oa == 0:
        return Ajuste(niveles=_tramo_normal(e, p), perdida_max=1000.0)
    # Con una OA abierta los niveles van al tope del rango (360 ticks bajo el máximo): ahí casi nunca llega el precio.
    desde = max(e.minimo, e.maximo - 2 * p.n * niv.TICK)
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(desde, e.maximo), oa=e.niveles_oa).niveles
    corte = 1000.0
    if p.d != 'sin':
        plazo, valor = p.d.split('_')
        if e.ts - _visto['abierta_desde'] >= pd.Timedelta(hours=int(plazo[1:])):
            corte = float(valor[1:])
    return Ajuste(niveles=niveles, perdida_max=corte)
