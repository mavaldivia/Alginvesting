HIPOTESIS = {
    'id': 'H016',
    'activo': 'ETHUSD',
    'compara_con': 'H015',
    'cambio': 'Con 1 OA a la vez y corte propio de 100, 150 o 250 USD, y tras un corte no se compra por 0, 14 o 60 días (9 '
              'corridas). Lo demás igual a H015: sin OA abierta la pérdida máxima es 1.000 USD (cupo de 1 OA), con una '
              'abierta baja al corte y los niveles pasan al tope del rango, 180 niveles en la mitad de abajo del rango '
              'visto, A en 6 USD, factor_B en 0,2 y regeneración cada hora. Con 0 días y corte de 150 es la ganadora de '
              'H015 otra vez.',
    'mecanismo': 'En H015 el corte propio de 150 USD bajó la pérdida de 2022 de -236 a -147 USD, pero tras cada corte la política '
                 'vuelve a comprar más abajo, en una caída que sigue, y pierde otra vez; con 100 USD hay 121 compras y es '
                 'peor que con 150 (0,555 contra 0,588). Se parece a lo que pasó en H000, donde 19 cortes de 200 USD sumaron '
                 '-3.815 USD. Una pausa tras el corte deja pasar la parte de la caída que sigue antes de volver a entrar. '
                 'Con 14 días se salta un rebote chico y con 60 días casi toda una caída como la de 2022 (de noviembre a '
                 'junio de 2022 el precio bajó de 4.800 a 900 USD). El costo es que durante la pausa se pierden las compras '
                 'buenas: en 2024 y 2025 las ganancias vienen de muchos cierres de 5 a 9 USD, y 60 días sin comprar pueden '
                 'ser +100 USD menos. No se sabe si la pausa sale mejor o peor que no tenerla; el corte de 150 USD '
                 'de H015 pudo ganar por suerte de en qué hora cayó cada corte.',
    'comprobacion': 'Con 0 días de pausa y corte de 150 USD tiene que dar lo mismo que la ganadora de H015 (3.198 USD, caída de 7,0 '
                    '%, 107 compras); si no calza, la política está mal. Mirar cuántos cortes hay con cada pausa y que el '
                    'máximo de OA a la vez siga en 1. Cuenta como mejora una combinación que suba el puntaje contra 0,588 '
                    'y, para superar la mejor de H006 (0,650, que no opera), la cuenta tiene que ganar plata con menos '
                    'caída. Si la ganadora cae en 60 días o corte de 100, bordes, sigue otra hipótesis. No hay azar: cada '
                    'combinación es una corrida.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': '1.000 USD sin OA abierta; con una abierta, el corte de 100, 150 o 250 USD',
                        'inicial': 1000.0, 'rango': (100.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Con OA abierta, corte propio y niveles al tope del rango; tras un corte, pausa sin comprar; sin '
                       'OA ni pausa, la mitad de abajo del rango visto',
              'azar': False, 'semilla': None,
              'opciones': ['c100_p0', 'c100_p14', 'c100_p60', 'c150_p0', 'c150_p14', 'c150_p60', 'c250_p0', 'c250_p14',
                           'c250_p60']},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

CORTE = {'c100': 100.0, 'c150': 150.0, 'c250': 250.0}
PAUSA_DIAS = {'p0': 0, 'p14': 14, 'p60': 60}

# Lo último que vio la política. Se vacía cuando `e.ts` no avanza: el mismo módulo corre varias combinaciones seguidas
# y sin eso la segunda partiría con el estado de la primera.
_visto = {'ts': None, 'n_oa': 0, 'balance': None, 'pausa_hasta': None}


def _ver(e, dias_pausa):
    v = _visto
    if v['ts'] is not None and e.ts <= v['ts']:
        v.update(n_oa=0, balance=None, pausa_hasta=None)
    v['ts'] = e.ts
    # Una OA que se cerró con la cuenta más abajo que antes es un corte por pérdida máxima.
    if v['n_oa'] >= 1 and e.n_oa == 0 and v['balance'] is not None and e.balance < v['balance'] - 1e-9:
        v['pausa_hasta'] = e.ts + pd.Timedelta(days=dias_pausa)
    v['n_oa'] = e.n_oa
    v['balance'] = e.balance


def _tramo_normal(e, p):
    hasta = e.minimo + 0.5 * (e.maximo - e.minimo)
    return niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(e.minimo, hasta), oa=e.niveles_oa).niveles


def politica(e, p):
    corte, pausa = p.d.split('_')
    _ver(e, PAUSA_DIAS[pausa])
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    en_pausa = _visto['pausa_hasta'] is not None and e.ts < _visto['pausa_hasta']
    if e.n_oa == 0 and not en_pausa:
        return Ajuste(niveles=_tramo_normal(e, p), perdida_max=1000.0)
    # Con una OA abierta o en pausa, los niveles van al tope del rango (360 ticks bajo el máximo): ahí casi nunca llega
    # el precio.
    desde = max(e.minimo, e.maximo - 2 * p.n * niv.TICK)
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(desde, e.maximo), oa=e.niveles_oa).niveles
    return Ajuste(niveles=niveles, perdida_max=CORTE[corte] if e.n_oa >= 1 else 1000.0)
