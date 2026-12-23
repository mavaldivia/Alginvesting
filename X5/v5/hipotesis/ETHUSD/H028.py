HIPOTESIS = {
    'id': 'H028',
    'activo': 'ETHUSD',
    'compara_con': 'H026',
    'cambio': 'Un freno por caída de la cuenta: si la cuenta está más de 8, 12, 16, 20 o 25 % bajo su máximo, la política deja de '
              'comprar (los niveles van al tope del rango) hasta que la caída baje de ese umbral; la opción sin freno es H026 '
              '(6 opciones por 10 arranques, 60 corridas). Cada una con 10 arranques distintos (la política parte 0, 3, 6, ... 27 '
              'días después de la primera hora). Lo demás igual a la ganadora de H026: 180 niveles en la mitad de abajo del '
              'rango visto, hasta 3 OA en las primeras 12 horas de exposición y, pasado ese plazo, la pérdida máxima baja a 45 '
              'USD, A en 6 USD, factor_B en 0,2 y regeneración cada hora.',
    'mecanismo': 'En H026 y H027 la política que mejor aguantó los arranques (K de 3, 45 USD, 180 niveles) promedió 1,042 con una '
                 'peor caída de 28 %, y lo que la afecta son las caídas largas: en 2022 hubo 59 cortes de -46 USD y en 2025 32. '
                 'Cuando el precio baja y la cuenta ya viene cayendo, la grilla sigue comprando más abajo: en una hora entran decenas '
                 'de niveles y un día después se cortan juntas. El freno mira la cuenta y no el mercado (en H011 y H012 el estado '
                 'del mercado no ayudó): con la cuenta 16 % bajo su máximo, digamos 480 USD sobre 3.000, se dejan de abrir OA '
                 'nuevas y las abiertas siguen con su trailing stop y su corte. Si cae solo el 8 %, el freno corta compras '
                 'buenas que habrían pagado la pérdida; en 2022 y 2025 las ganancias de +6 USD vienen justo de comprar la '
                 'caída y vender el rebote. Es el mismo problema de H016 (la pausa tras un corte no ayudó) pero medido en la '
                 'cuenta, y de la prueba de BTCUSD (X5V4-Q3, L002): bajar el tope cuando la cuenta cae protege pero cuesta '
                 'ganancia. Aquí el puntaje cobra la caída con peso de 1,5 y el valor final con 0,65: bajar la caída de 28 a '
                 '18 % suma 0,15; para compensarlo, el valor final tendría que perder menos de unos 700 USD. No se sabe si '
                 'el freno ahorra más de eso.',
    'comprobacion': 'La opción sin freno con las semillas 0 a 9 tiene que dar lo mismo que H026 con N de 180 y K de 3 con 45 USD: '
                    '6.753 USD con la semilla 0, 1.617 compras y promedio de 1,042 por semilla; si no calza, la política está '
                    'mal. Mirar para cada freno las compras, la peor caída (tiene que bajar con el umbral, aunque no hasta el '
                    'umbral porque las OA ya abiertas se cortan), el valor final, el promedio de puntaje por semilla y su desvío. '
                    'Cuenta como mejora una opción que suba el puntaje contra 1,047 y, entre las medidas con arranques, contra '
                    '0,862 (H026 con 10 semillas). Si la ganadora cae en el freno de 8 % o de 25 %, bordes, sigue otra hipótesis.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 3 OA (450 USD); después, el '
                                 'corte de 45 USD',
                        'inicial': 1000.0, 'rango': (45.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Con menos de 3 OA y la cuenta bajo el umbral de caída, niveles en la mitad de abajo del rango visto; '
                       'con 3 OA o con la caída sobre el umbral, al tope del rango. No hay azar en los niveles: la semilla '
                       'de cada corrida (0 a 9) solo fija cuándo parte la política (3 días por semilla)',
              'azar': True, 'semilla': 0, 'semillas': 10,
              'opciones': ['f0', 'f8', 'f12', 'f16', 'f20', 'f25']},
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
    freno = float(p.d[1:]) / 100.0
    frenada = freno > 0 and e.drawdown >= freno
    if e.n_oa < K and not frenada:
        niveles = _tramo_normal(e, p)
    else:
        # Con K OA o con el freno puesto los niveles van al tope del rango (360 ticks bajo el máximo): ahí casi nunca llega
        # el precio.
        desde = max(e.minimo, e.maximo - 2 * p.n * niv.TICK)
        niveles = niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(desde, e.maximo), oa=e.niveles_oa).niveles
    viejo = _visto['expuesta_desde'] is not None and e.ts - _visto['expuesta_desde'] >= PLAZO
    return Ajuste(niveles=niveles, perdida_max=CORTE if viejo else PM_CUPO)
