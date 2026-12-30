# La política de H050 (K de 9 desde 4.800 USD, 3 mientras la cuenta esté bajo eso, desorden de 5 %, N de 248, reloj de 8 horas) con A y factor_B afinados alrededor del pico de A de 12 USD y factor_B de 0,3.
FIJOS = []
DINAMICOS = ['j5k3a9u4800']

REPARTO = ('248 niveles libres, más las OA abiertas, en grilla regular en la mitad de abajo del rango visto (entre el mínimo y el mínimo más el 50 % del rango), cada nivel movido al azar hasta 5 % del paso de la grilla (sorteo fijo por semilla). '
           'Se rehace cada 8 horas. Mientras haya menos de 3 OA (9 desde 4.800 USD de cuenta) los niveles quedan en esa mitad de abajo; con 3 OA o más van al tope del rango (unos 500 ticks bajo el máximo), donde el precio casi nunca llega. '
           'Ejemplo: con el mínimo visto en 50 USD y el máximo en 150 USD, los 248 niveles quedan entre 50 y 100 USD, uno cada 0,20 USD, y ninguno entre 100 y 150 USD.')

HIPOTESIS = {
    'id': 'H051',
    'activo': 'ETHUSD',
    'compara_con': 'H050',
    'cambio': 'A y factor_B, fijos en 12 USD y 0,3 desde H035, pasan a afinarse alrededor de ese pico con el reloj de 8 horas y N de 248 de H050: A de 11,65, 11,68, 11,70, 11,72, 11,75 o 12,00 USD cruzado con factor_B de 0,30, 0,31 o 0,32 (18 combinaciones con 68 semillas, 1.224 corridas; A de 12 con 0,30 es el control). Ejemplo: con el precio en 3.000 USD, A de 11,70 USD pone la primera OE 11,70 USD bajo el precio (0,39 %) en vez de 12 USD (0,40 %), y con factor_B de 0,31 el trailing stop de una OA sube en pasos de 3,63 USD (0,31 × 11,70 USD) en vez de 3,60 USD (0,30 × 12 USD). Lo demás es la ganadora de H050: N de 248, reloj de 8 horas, K de 3 (9 desde 4.800 USD de cuenta), desorden de 5 % del paso de la grilla, corte de 55 USD, plazo de 12 horas y nivel de riesgo 0.',
    'mecanismo': 'En ETHUSD H050 (2,749; 11.809 USD, caída de 21,7 %) dejó una meseta de N de 244 a 250 con el reloj de 8 horas (de 3,01 a 3,05 de puntaje promedio por semilla), pero A y factor_B no se movían desde H035 (12 USD y 0,3) y con el reloj nuevo no se habían vuelto a medir. Antes de formular se midió con 10 semillas la ganadora de H050 (N de 248, reloj de 8 horas; puntaje de la ficha: 0,89 por valor final sobre 3.000 USD menos 2,17 por la peor caída): el control de A de 12 USD y factor_B de 0,3 da 3,055 (11.850 USD y 21,4 % de caída) y el paisaje es de picos aislados: A de 11 USD da 0,11, A de 13 USD da menos de 0,05 y A de 14 USD da 0,2 con factor_B de 0,20 o 0,25; factor_B de 0,25 o 0,35 con A de 12 USD da 2,22 y 2,37, y el corte de 35 o 45 USD da 1,48 y 0,84 (el de 55 USD con plazo de 24 horas da 2,89). Más fino, A de 11,7 USD da 3,25 con factor_B de 0,30, 3,35 con 0,31 y 3,31 con 0,32 (12.443 a 12.779 USD y 20,8 a 21,0 % de caída), A de 11,8 USD da 3,13, A de 11,9 USD da 2,73 a 2,80, A de 12,1 USD da 2,87 a 2,91 y A de 11,6 USD se cae a 0,32 (49,7 % de caída). O sea que la mejora está justo antes de un precipicio (11,7 sube 0,2 a 0,3 sobre el control y 11,6 baja a 0,3), y como son 10 semillas por celda parte de la mejora puede ser ruido; esta hipótesis mide con 68 semillas dónde queda el borde y cuánto vale el punto más cercano.',
    'comprobacion': 'El control es A de 12 USD con factor_B de 0,30, la ganadora de H050 (2,749; promedio por semilla de 3,04, 68 semillas), dentro de la grilla. Cuenta como mejora una combinación con puntaje sobre 2,749 y 12 compras al año o más; la medida previa da de 3,25 a 3,35 contra 3,06 del control (+0,2 a +0,3) y con 10 semillas el error del promedio es de unos 0,15. Con 68 semillas el error del promedio por combinación es de unos 0,06, así que una diferencia de menos de 0,12 sobre el control se toma como ruido. Mirar el promedio por A (11,65, 11,68, 11,70, 11,72, 11,75 y 12,00 USD) y por factor_B (0,30, 0,31 y 0,32): si el mejor A es de 11,70 o 11,72 y A de 11,65 se cae, el borde del precipicio está entre 11,65 y 11,70 y la ganadora queda a menos de 0,05 USD de un precipicio de 50 % de caída, un riesgo que se anota en la ficha del activo; si 11,65 también sube, el pico es más ancho y la hipótesis siguiente prueba 11,50 y 11,60 USD. Si ninguna combinación pasa 0,12 sobre el control, A y factor_B se dan por afinados en ETHUSD.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 248 niveles libres', 'inicial': 248, 'rango': (248, 248)},
        'a': {'regla': 'A de 11,65, 11,68, 11,70, 11,72, 11,75 o 12,00 USD', 'inicial': 12.0, 'rango': (11.65, 12.0), 'opciones': [11.65, 11.68, 11.70, 11.72, 11.75, 12.0]},
        'factor_b': {'regla': 'factor_B de 0,30, 0,31 o 0,32', 'inicial': 0.3, 'rango': (0.3, 0.32), 'opciones': [0.30, 0.31, 0.32]},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 3 OA (450 USD); después, el '
                                 'corte de 55 USD',
                        'inicial': 1000.0, 'rango': (55.0, 1000.0)},
        'delta_h': {'regla': 'Cada 8 horas', 'inicial': 8.0, 'rango': (8.0, 8.0)},
        'd': {'regla': 'Desorden de los niveles y K: "j5k3" mueve cada nivel libre hasta 5 % del paso de la grilla, hacia arriba o abajo, con un sorteo fijo por semilla, y manda los niveles al tope del rango cuando hay 3 OA o más (K fijo); "j5k3a8u6000" es lo mismo con K de 3 mientras la cuenta esté bajo 6.000 USD y de 8 desde ahí. Con menos de K OA, niveles en la mitad de abajo del rango visto',
              'azar': True, 'semilla': 0, 'semillas': 68, 'reparto': REPARTO, 'opciones': FIJOS + DINAMICOS},
    },
}

import numpy as np
import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

CORTE = 55.0
PM_CUPO = 450.0
PLAZO = pd.Timedelta(hours=12)
DESFASE = pd.Timedelta(days=1)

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


_sorteos = {}


def _desorden(semilla):
    # Un sorteo fijo por semilla: el nivel i se mueve siempre la misma fracción mientras dura la corrida.
    if semilla not in _sorteos:
        _sorteos[semilla] = np.random.default_rng(1000 + int(semilla)).uniform(-1.0, 1.0, 400)
    return _sorteos[semilla]


def _tramo_normal(e, p):
    hasta = e.minimo + 0.5 * (e.maximo - e.minimo)
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(e.minimo, hasta), oa=e.niveles_oa).niveles
    j = int(p.d[1:].split('k')[0]) / 100
    if j == 0:
        return niveles
    paso = (hasta - e.minimo) / p.n
    oa = {round(float(x), 2) for x in e.niveles_oa}
    u = _desorden(p.semilla)
    movidos, k = set(), 0
    for x in niveles:
        if round(float(x), 2) in oa:
            movidos.add(x)
            continue
        movidos.add(round(min(max(x + j * paso * u[k], e.minimo), hasta), 2))
        k += 1
    return tuple(sorted(movidos))


def _k(e, p):
    # d = 'j5k3' (K fijo) o 'j5k3a5u4000' (K de 3 mientras la cuenta esté bajo 4.000 USD y de 5 desde ahí).
    resto = p.d.split('k')[1]
    if 'a' not in resto:
        return int(resto)
    bajo, alto = resto.split('a')
    k_alto, umbral = alto.split('u')
    return int(k_alto) if e.valor >= float(umbral) else int(bajo)


def politica(e, p):
    _ver(e)
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente. Hasta el arranque de la
    # semilla tampoco se entregan niveles, así que no hay compras.
    if not e.actualiza or e.minimo is None or e.ts < _visto['inicio'] + p.semilla * DESFASE:
        return None
    if e.n_oa < _k(e, p):
        niveles = _tramo_normal(e, p)
    else:
        # Con K OA los niveles van al tope del rango (360 ticks bajo el máximo): ahí casi nunca llega el precio.
        desde = max(e.minimo, e.maximo - 2 * p.n * niv.TICK)
        niveles = niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(desde, e.maximo), oa=e.niveles_oa).niveles
    viejo = _visto['expuesta_desde'] is not None and e.ts - _visto['expuesta_desde'] >= PLAZO
    return Ajuste(niveles=niveles, perdida_max=CORTE if viejo else PM_CUPO)
