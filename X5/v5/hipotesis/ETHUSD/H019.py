HIPOTESIS = {
    'id': 'H019',
    'activo': 'ETHUSD',
    'compara_con': 'H015',
    'cambio': 'Un corte por tiempo: cuando la OA lleva abierta 7, 14, 30, 60, 120 o 240 días, la pérdida máxima baja de 1.000 a '
              '10 o a 60 USD y cierra la OA si va perdiendo más que eso (12 corridas, más una sin corte por tiempo como '
              'control). Lo demás igual a H015: 1 OA a la vez, 180 niveles en la mitad de abajo del rango visto, A en 6 USD, '
              'factor_B en 0,2 y regeneración cada hora. Sin OA abierta la pérdida máxima es 1.000 USD y con una abierta los '
              'niveles van al tope del rango.',
    'mecanismo': 'Lo que más pesa en ETHUSD son las OA colgadas, no dónde se compra (L016, L018, L019): la de enero de 2022 queda '
                 'abierta 790 días y se lleva unos -236 USD, y la de enero de 2026 pasa algo parecido. En H015 el corte de 150 USD '
                 'bajó 2022 a -147, pero corta también OA que se habrían recuperado y en 2024 la ganancia cae de +232 a +105. Un '
                 'corte por pérdida no distingue una OA que cayó rápido y rebota de una que lleva meses colgada. Aquí el corte '
                 'mira el tiempo: una OA que a los 30 días sigue bajo el precio de compra casi siempre es parte de una caída '
                 'larga, y soltarla con -10 a -60 USD (unos 100 a 600 USD de precio con 0,1 ETH) deja el cupo libre para comprar '
                 'más abajo, en el tramo de abajo del rango. Si en ese momento la OA va ganando, no se corta y sigue el trailing '
                 'stop normal. El riesgo es el de H016: tras cada corte se vuelve a comprar y la caída puede seguir; y con un '
                 'plazo corto (7 días) se cortan OA de 2024 que se recuperaban. No se sabe qué plazo calza con las caídas de ETH, '
                 'por eso hay seis.',
    'comprobacion': 'La combinación sin corte por tiempo tiene que dar lo mismo que la pérdida máxima de 1.000 USD de H015 (con '
                    'corte propio de 1.000, que daba entre 0,557 y 0,559); si no calza, la política está mal. Mirar cuántas OA se cierran '
                    'por pérdida máxima con cada plazo, y que el máximo de OA a la vez siga en 1. Cuenta como mejora una '
                    'combinación que suba el puntaje contra 0,588 (H015) y, para superar la mejor de H006 (0,650, que no opera), '
                    'la cuenta tiene que ganar plata con menos caída. Si la ganadora cae en 7 o 240 días, bordes, sigue otra '
                    'hipótesis. No hay azar: cada combinación es una corrida.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': '1.000 USD, salvo con una OA abierta hace más de 7 a 240 días: 10 o 60 USD',
                        'inicial': 1000.0, 'rango': (10.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Con OA abierta los niveles van al tope del rango; pasado el plazo, la pérdida máxima baja al corte; '
                       'sin OA, la mitad de abajo del rango visto',
              'azar': False, 'semilla': None,
              'opciones': ['sin', 'd7_c10', 'd7_c60', 'd14_c10', 'd14_c60', 'd30_c10', 'd30_c60', 'd60_c10', 'd60_c60',
                           'd120_c10', 'd120_c60', 'd240_c10', 'd240_c60']},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

DIAS = {'d7': 7, 'd14': 14, 'd30': 30, 'd60': 60, 'd120': 120, 'd240': 240}
CORTE = {'c10': 10.0, 'c60': 60.0}

# Lo último que vio la política. Se vacía cuando `e.ts` no avanza: el mismo módulo corre varias combinaciones seguidas
# y sin eso la segunda partiría con el estado de la primera.
_visto = {'ts': None, 'n_oa': 0, 'abierta_desde': None}


def _ver(e):
    v = _visto
    if v['ts'] is not None and e.ts <= v['ts']:
        v.update(n_oa=0, abierta_desde=None)
    v['ts'] = e.ts
    if e.n_oa == 0:
        v['abierta_desde'] = None
    elif v['abierta_desde'] is None:
        v['abierta_desde'] = e.ts
    v['n_oa'] = e.n_oa


def _tramo_normal(e, p):
    hasta = e.minimo + 0.5 * (e.maximo - e.minimo)
    return niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(e.minimo, hasta), oa=e.niveles_oa).niveles


def politica(e, p):
    _ver(e)
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    if e.n_oa == 0:
        return Ajuste(niveles=_tramo_normal(e, p), perdida_max=1000.0)
    # Con una OA abierta los niveles van al tope del rango (360 ticks bajo el máximo): ahí casi nunca llega el precio.
    desde = max(e.minimo, e.maximo - 2 * p.n * niv.TICK)
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(desde, e.maximo), oa=e.niveles_oa).niveles
    corte = 1000.0
    if p.d != 'sin':
        plazo, valor = p.d.split('_')
        if e.ts - _visto['abierta_desde'] >= pd.Timedelta(days=DIAS[plazo]):
            corte = CORTE[valor]
    return Ajuste(niveles=niveles, perdida_max=corte)
