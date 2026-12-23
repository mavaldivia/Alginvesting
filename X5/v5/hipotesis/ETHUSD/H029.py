HIPOTESIS = {
    'id': 'H029',
    'activo': 'ETHUSD',
    'compara_con': 'H026',
    'cambio': 'A en 4, 6, 8, 10 y 14 USD con la ganadora de H026 (K de 3, corte de 45 USD, 180 niveles), cada una con 10 arranques '
              'distintos (la política parte 0, 3, 6, ... 27 días después de la primera hora) (5 combinaciones por 10 arranques, '
              '50 corridas). Lo demás igual a H026: 180 niveles en la mitad de abajo del rango visto, hasta 3 OA en las primeras '
              '12 horas de exposición y, pasado ese plazo, la pérdida máxima baja a 45 USD, factor_B en 0,2 y regeneración cada '
              'hora. Con A de 6 es H026 otra vez.',
    'mecanismo': 'En H024 la cuenta ganó +9.401 USD con 1.491 trailing stops de unos +6,3 USD (A) y perdió -5.557 con 121 cortes de '
                 '-46 USD: el 92 % de las OA cerró en ganancia y con 6 USD de ganancia contra 46 de pérdida basta un 88 % para empatar. '
                 'A es entonces la palanca directa de lo que se gana por compra: con A de 10 cada cierre vale +10 y el empate '
                 'baja a un 82 % de aciertos; con A de 14, a 77 %. El costo es que la OA tiene que subir más antes de que '
                 'parta el trailing stop (con 0,1 ETH, A de 10 USD son 100 USD de precio, un 3 % con ETH en 3.000) y menos '
                 'rebotes llegan: la tasa de aciertos baja y las compras también. Con A de 4 pasa lo contrario: más '
                 'aciertos (el empate sube a 92 %) y menos ganancia por cierre. En H022, con 1 OA a la vez y corte por '
                 'tiempo, A no tuvo un orden claro, pero ahí la cuenta se movía por la suerte de la grilla; con 10 arranques '
                 'por combinación el ruido es menor (desvío de 0,03 en el puntaje por semilla). No se sabe de qué lado pesa '
                 'más. B queda en 0,2 de A (0,8 USD con A de 4, 2,8 con A de 14), sobre el piso de 0,25 USD.',
    'comprobacion': 'Con A de 6 y semillas 0 a 9 tiene que dar lo mismo que H026 con N de 180 y K de 3 con 45 USD: 6.753 USD con la '
                    'semilla 0, 1.617 compras y promedio de 1,042 por semilla; si no calza, la política está mal. Mirar para cada A '
                    'la tasa de aciertos (cierres por trailing stop sobre el total), las compras, la peor caída, el valor final '
                    'y el promedio de puntaje por semilla con su desvío. Cuenta como mejora una opción que suba el puntaje contra '
                    '1,047 y, entre las medidas con arranques, contra 0,862 (H026 con 10 semillas). Si la ganadora cae en A de 4 o '
                    'de 14, bordes, sigue otra hipótesis.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'A de 4, 6, 8, 10 o 14 USD', 'inicial': 6.0, 'rango': (4.0, 14.0),
              'opciones': [4.0, 6.0, 8.0, 10.0, 14.0]},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 3 OA (450 USD); después, el '
                                 'corte de 45 USD',
                        'inicial': 1000.0, 'rango': (45.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Con menos de 3 OA, niveles en la mitad de abajo del rango visto; con 3 OA, al tope del rango. No hay '
                       'azar en los niveles: la semilla de cada corrida (0 a 9) solo fija cuándo parte la política (3 días '
                       'por semilla)',
              'azar': True, 'semilla': 0, 'semillas': 10},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

K = 3
CORTE = 45.0
PM_CUPO = 450.0
PLAZO = pd.Timedelta(hours=12)
DESFASE = pd.Timedelta(days=3)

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
