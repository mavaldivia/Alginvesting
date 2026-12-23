HIPOTESIS = {
    'id': 'H022',
    'activo': 'ETHUSD',
    'compara_con': 'H021',
    'cambio': 'A en 3, 6, 9, 12, 18 y 24 USD con el corte por tiempo de H021 (a las 12 horas de abierta la OA, la pérdida máxima baja '
              'a 15, 30, 45 o 60 USD) (24 corridas). Lo demás igual a H021: 1 OA a la vez, 180 niveles en la mitad de abajo del '
              'rango visto, factor_B en 0,2 y regeneración cada hora; sin OA abierta la pérdida máxima es 1.000 USD y con una '
              'abierta los niveles van al tope del rango. Con A de 6 y corte de 30 USD es la ganadora de H021 otra vez.',
    'mecanismo': 'En H021 cada cierre por trailing stop gana unos +6 USD (A) y cada corte pierde unos -31 USD, así que la cuenta sale '
                 'positiva solo porque el 87 % de las OA cierran en ganancia. Antes, sin cortes (H010 y H017), A casi no movía el '
                 'puntaje porque con 1 OA colgada meses la ganancia de cada cierre no era lo que decidía. Ahora hay 36 cortes en '
                 '4,5 años y esa cuenta cambia: con A de 12 cada cierre ganado vale el doble y bastaría un 72 % de aciertos para '
                 'empatar con un corte de 30, pero la OA tiene que subir 120 USD de precio antes de que parta el trailing stop, y '
                 'más OA van a terminar cortadas. Con A de 3 el acierto necesario sube a 91 %. No se sabe hacia dónde se mueve la '
                 'tasa de acierto; por eso se prueba con el corte al lado (el corte que calza con un A grande puede ser más '
                 'alto, por eso 45 y 60). Tres decisiones juntas (A, corte y plazo fijo en 12 horas) porque la ganancia y la '
                 'pérdida de cada operación son lo que fija la cuenta. B queda en 0,2 de A (1,2 USD con A de 6; 0,6 con A de 3, '
                 'sobre el piso de 0,25 USD).',
    'comprobacion': 'Con A de 6 y corte de 30 USD tiene que dar lo mismo que la ganadora de H021 (3.372 USD, caída de 4,1 %, 283 '
                    'compras, puntaje 0,670); si no calza, la política está mal. Mirar la tasa de aciertos (cierres por trailing '
                    'stop sobre el total de cierres) con cada A, y que el máximo de OA a la vez siga en 1. Cuenta como mejora '
                    'una combinación que suba el puntaje contra 0,670. Si la ganadora cae en A de 3 o de 24, o en corte de 15 o '
                    'de 60 USD, bordes, sigue otra hipótesis. No hay azar: cada combinación es una corrida.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'A de 3, 6, 9, 12, 18 o 24 USD', 'inicial': 6.0, 'rango': (3.0, 24.0),
              'opciones': [3.0, 6.0, 9.0, 12.0, 18.0, 24.0]},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': '1.000 USD, salvo con una OA abierta hace más de 12 horas: 15, 30, 45 o 60 USD',
                        'inicial': 1000.0, 'rango': (15.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Con OA abierta los niveles van al tope del rango; pasadas 12 horas, la pérdida máxima baja al corte; '
                       'sin OA, la mitad de abajo del rango visto',
              'azar': False, 'semilla': None,
              'opciones': ['c15', 'c30', 'c45', 'c60']},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

PLAZO = pd.Timedelta(hours=12)

# Lo último que vio la política. Se vacía cuando `e.ts` no avanza: el mismo módulo corre varias combinaciones seguidas
# y sin eso la segunda partiría con el estado de la primera.
_visto = {'ts': None, 'abierta_desde': None}


def _ver(e):
    v = _visto
    if v['ts'] is not None and e.ts <= v['ts']:
        v.update(abierta_desde=None)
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
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    if e.n_oa == 0:
        return Ajuste(niveles=_tramo_normal(e, p), perdida_max=1000.0)
    # Con una OA abierta los niveles van al tope del rango (360 ticks bajo el máximo): ahí casi nunca llega el precio.
    desde = max(e.minimo, e.maximo - 2 * p.n * niv.TICK)
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(desde, e.maximo), oa=e.niveles_oa).niveles
    corte = 1000.0
    if e.ts - _visto['abierta_desde'] >= PLAZO:
        corte = float(p.d[1:])
    return Ajuste(niveles=niveles, perdida_max=corte)
