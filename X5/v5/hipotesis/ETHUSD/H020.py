HIPOTESIS = {
    'id': 'H020',
    'activo': 'ETHUSD',
    'compara_con': 'H019',
    'cambio': 'El corte por tiempo de H019 en sus bordes: la OA se corta si lleva abierta 1, 2, 3, 5 o 7 días y va perdiendo más de '
              '30, 60, 100, 150 o 250 USD (25 corridas). Lo demás igual a H019: 1 OA a la vez, 180 niveles en la mitad de abajo '
              'del rango visto, A en 6 USD, factor_B en 0,2 y regeneración cada hora; sin OA abierta la pérdida máxima es '
              '1.000 USD y con una abierta los niveles van al tope del rango. Con 7 días y 60 USD es la ganadora de H019 otra '
              'vez.',
    'mecanismo': 'En H019 la ganadora fue la de 7 días y 60 USD, el plazo más corto y el corte más alto de lo que se probó, y los '
                 'plazos de 14 a 240 días quedaron casi igual a no cortar. Con 7 días el corte pasó de -230 a -84 USD en 2022 '
                 'pero 2024 bajó de +239 a +105: se cortan OA que se habrían recuperado en meses. Cada corte de 60 USD cuesta '
                 'unos -64 USD y cada cierre por trailing stop gana unos +6, así que un corte se paga con 10 cierres. Si el '
                 'plazo se acorta a 1 a 3 días se corta más rápido lo que cae justo después de comprar (no se sabe si una caída larga como '
                 'la de 2022 se nota en los primeros días), pero también se corta más seguido lo que habría rebotado. Si '
                 'el corte sube a 100 a 250 USD se corta menos y cada corte pesa más. Entre 10 y 60 USD el corte más alto fue '
                 'mejor (0,592 contra 0,609), así que no se sabe si es una tendencia o suerte de la grilla; por eso hay una '
                 'grilla de plazo por corte y no una sola familia. Es una hipótesis con dos familias a la vez (plazo y corte) '
                 'porque ambos ganadores quedaron en un borde.',
    'comprobacion': 'Con 7 días y 60 USD tiene que dar lo mismo que la ganadora de H019 (3.275 USD, caída de 6,7 %, 176 compras, '
                    'puntaje 0,609); si no calza, la política está mal. Mirar cuántos cortes hay con cada plazo y que el máximo de '
                    'OA a la vez siga en 1. Cuenta como mejora una combinación que suba el puntaje contra 0,609 y, para superar '
                    'la mejor de H006 (0,650, que no opera), la cuenta tiene que ganar plata con menos caída. Si la ganadora '
                    'cae en 1 día, 250 USD o 7 días con 30 USD, bordes, sigue otra hipótesis. No hay azar: cada combinación es '
                    'una corrida.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': '1.000 USD, salvo con una OA abierta hace más de 1 a 7 días: 30 a 250 USD',
                        'inicial': 1000.0, 'rango': (30.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Con OA abierta los niveles van al tope del rango; pasado el plazo, la pérdida máxima baja al corte; '
                       'sin OA, la mitad de abajo del rango visto',
              'azar': False, 'semilla': None,
              'opciones': ['d1_c30', 'd1_c60', 'd1_c100', 'd1_c150', 'd1_c250',
                           'd2_c30', 'd2_c60', 'd2_c100', 'd2_c150', 'd2_c250',
                           'd3_c30', 'd3_c60', 'd3_c100', 'd3_c150', 'd3_c250',
                           'd5_c30', 'd5_c60', 'd5_c100', 'd5_c150', 'd5_c250',
                           'd7_c30', 'd7_c60', 'd7_c100', 'd7_c150', 'd7_c250']},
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
    if e.ts - _visto['abierta_desde'] >= pd.Timedelta(days=int(plazo[1:])):
        corte = float(valor[1:])
    return Ajuste(niveles=niveles, perdida_max=corte)
