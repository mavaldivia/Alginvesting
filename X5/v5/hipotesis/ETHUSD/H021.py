HIPOTESIS = {
    'id': 'H021',
    'activo': 'ETHUSD',
    'compara_con': 'H020',
    'cambio': 'El corte por tiempo de H020 más corto aún: la OA se corta si lleva abierta 0, 3, 6, 12 o 24 horas y va perdiendo más '
              'de 10, 15, 20, 30 o 45 USD (25 corridas). Lo demás igual a H020: 1 OA a la vez, 180 niveles en la mitad de abajo '
              'del rango visto, A en 6 USD, factor_B en 0,2 y regeneración cada hora; sin OA abierta la pérdida máxima es '
              '1.000 USD y con una abierta los niveles van al tope del rango. Con 24 horas y 30 USD es la ganadora de H020 otra '
              'vez.',
    'mecanismo': 'En H020 ganó 1 día y 30 USD (0,646, a 0,004 de no operar), y los dos valores eran el borde de lo probado: con 30 '
                 'USD el puntaje iba de 0,646 (1 día) a 0,621, 0,609, 0,605 y 0,619 (2, 3, 5 y 7 días), sin una curva limpia, y con '
                 '100 USD o más el plazo no importaba, porque una caída de 100 USD (unos 1.000 USD de precio con 0,1 ETH) tarda más '
                 'de 7 días. Sus 35 cortes costaron unos -31,5 USD cada uno y los 237 trailing stops ganaron unos +6, así que un '
                 'corte se paga con 5 cierres. Cortar más pegado baja el costo de cada corte (con 10 USD cuesta casi un tercio) '
                 'pero se corta más seguido lo que habría rebotado; en H019 con 7 días, 10 USD dio 0,592 y 30 USD 0,619, así que '
                 'más chico no es siempre mejor. El plazo en horas mira qué pasa justo después de comprar: con 0 horas el corte '
                 'rige desde que la OA abre, con una pérdida máxima de 30 USD ya es un stop loss normal. No se sabe si el '
                 'plazo de 1 día importa o si lo que ayuda es solo el corte chico; por eso se prueba hasta 0 horas. Es una '
                 'grilla de plazo por corte porque los dos ganadores quedaron en el borde.',
    'comprobacion': 'Con 24 horas y 30 USD tiene que dar lo mismo que la ganadora de H020 (3.333 USD, caída de 5,1 %, 273 compras, '
                    'puntaje 0,646); si no calza, la política está mal. Mirar cuántos cortes hay con cada plazo y que el máximo '
                    'de OA a la vez siga en 1. Cuenta como mejora una combinación que suba el puntaje contra 0,646 y, para superar '
                    'la mejor de H006 (0,650, que no opera), la cuenta tiene que ganar plata con menos caída. Si la ganadora cae '
                    'en 0 horas o 10 USD, bordes, sigue otra hipótesis. No hay azar: cada combinación es una corrida.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': '1.000 USD, salvo con una OA abierta hace más de 0 a 24 horas: 10 a 45 USD',
                        'inicial': 1000.0, 'rango': (10.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Con OA abierta los niveles van al tope del rango; pasado el plazo, la pérdida máxima baja al corte; '
                       'sin OA, la mitad de abajo del rango visto',
              'azar': False, 'semilla': None,
              'opciones': ['h0_c10', 'h0_c15', 'h0_c20', 'h0_c30', 'h0_c45',
                           'h3_c10', 'h3_c15', 'h3_c20', 'h3_c30', 'h3_c45',
                           'h6_c10', 'h6_c15', 'h6_c20', 'h6_c30', 'h6_c45',
                           'h12_c10', 'h12_c15', 'h12_c20', 'h12_c30', 'h12_c45',
                           'h24_c10', 'h24_c15', 'h24_c20', 'h24_c30', 'h24_c45']},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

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
    plazo, valor = p.d.split('_')
    corte = 1000.0
    if e.ts - _visto['abierta_desde'] >= pd.Timedelta(hours=int(plazo[1:])):
        corte = float(valor[1:])
    return Ajuste(niveles=niveles, perdida_max=corte)
