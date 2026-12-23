HIPOTESIS = {
    'id': 'H027',
    'activo': 'ETHUSD',
    'compara_con': 'H026',
    'cambio': 'N en 180, 360 y 720 niveles con K de 3 y corte de 45 o de 60 USD, cada una con 10 arranques distintos (la política '
              'parte 0, 3, 6, ... 27 días después de la primera hora) (6 combinaciones por 10 arranques, 60 corridas). Lo demás '
              'igual a H026: hasta 3 OA en las primeras 12 horas de exposición y, pasado ese plazo, la pérdida máxima baja al '
              'corte; los niveles en la mitad de abajo del rango visto, A en 6 USD, factor_B en 0,2 y regeneración cada hora. '
              'Con N de 180 y corte de 45 es H026 otra vez.',
    'mecanismo': 'En H026 el valor final subió con N casi sin pausa: de 3.045 USD con 10 niveles a 6.730 con 180 (K de 3 y corte de '
                 '45 USD), y 180 era el borde de lo probado. Cada compra gana unos +6 USD, y con más niveles el precio llega a '
                 'más de ellos en cada caída y rebote: con N de 180 hubo 1.559 compras en 4,5 años. Con N de 360 el espaciado '
                 'baja a la mitad, digamos de 8 a 4 USD en la mitad de abajo del rango, y con 720 a 2 USD; la grilla ya queda '
                 'más fina que A (6 USD), así que varios niveles caen dentro del mismo rebote de 60 USD de precio. Eso puede dar '
                 'más compras por rebote, o ninguna compra nueva si el cupo ya está lleno: con el corte de 45 USD el cupo es de 33 OA '
                 'y con 60 USD de 25, y ahí pasa a mandar el cupo y no N (con N de 180 el máximo fue de 34 OA, justo en el '
                 'cupo). Se prueban los dos cortes por eso: con 60 USD cada corte pierde más (unos -62 USD contra -46) pero '
                 'el cupo es menor. El riesgo es el de H025: más OA a la vez son más cortes juntos en una caída (121 cortes de '
                 '-46 USD en H024), y con una grilla fina esos cortes pueden ser decenas de OA en una hora. No se sabe si el '
                 'valor final sigue subiendo o se aplana. Se miden 10 arranques por combinación porque con una sola corrida el '
                 'resultado no dice nada.',
    'comprobacion': 'Con N de 180, corte de 45 USD y semillas 0 a 9 tiene que dar lo mismo que H026: 6.753 USD con la semilla 0, 1.617 '
                    'compras y promedio de 1,042 por semilla; si no calza, la política está mal. Mirar el máximo de OA a la vez de '
                    'cada N (tiene que quedar bajo el cupo de 33 y 25 OA, o muy cerca), las compras, el promedio de puntaje por '
                    'semilla, su desvío y la peor caída. Cuenta como mejora una combinación que suba el puntaje contra 1,047. Si '
                    'la ganadora cae en N de 720, borde, sigue otra hipótesis.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'N de 180, 360 o 720 niveles', 'inicial': 180, 'rango': (180, 720),
              'opciones': [180, 360, 720]},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 3 OA (450 USD); después, el corte '
                                 'de 45 o 60 USD',
                        'inicial': 1000.0, 'rango': (15.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Con menos de 3 OA, niveles en la mitad de abajo del rango visto; con 3 OA, al tope del rango. No hay '
                       'azar en los niveles: la semilla de cada corrida (0 a 9) solo fija cuándo parte la política (3 días '
                       'por semilla)',
              'azar': True, 'semilla': 0, 'semillas': 10,
              'opciones': ['k3_c45', 'k3_c60']},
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
