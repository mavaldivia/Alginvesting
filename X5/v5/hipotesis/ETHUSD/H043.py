HIPOTESIS = {
    'id': 'H043',
    'activo': 'ETHUSD',
    'compara_con': 'H042',
    'cambio': 'N pasa por 205, 210, 215, 220, 225, 230, 235 y 240 niveles con la grilla de H042 movida al azar hasta 5 o 10 % del paso entre niveles (sorteo fijo por semilla). Son 16 combinaciones con 32 semillas (512 corridas). Lo demás es lo de H042: mitad de abajo del rango visto, A de 12 USD, factor_B de 0,3, cupo de 3 OA en las primeras 12 horas con exposición y después el corte de 55 USD, niveles al tope del rango con 3 OA, regeneración cada hora y nivel de riesgo 0.',
    'mecanismo': 'En H042 con desorden de 5 % N de 220 quedó arriba (valor final sobre 6.000 USD) en las 32 corridas y con 15 y 30 % en 88 y 78 %; N de 180 en 56, 50 y 50 %, N de 200 en 0, 0 y 16 % y N de 250 en 0, 9 y 12 %. Promedio por N con desorden de 5, 15 y 30 %: 180 niveles 1,26, 1,14 y 1,11; 200 niveles 0,52, 0,41 y 0,62; 220 niveles 1,79, 1,64 y 1,52; 250 niveles 0,19, 0,36 y 0,47. En H038 con la grilla regular N de 200, 210, 230, 240 y 260 dieron 0,63, 0,51, 1,17, 0,56 y 0,67 y la de 220 dio 1,64, o sea que el grupo de arriba en la grilla regular no es una zona sino puntos aislados (180, 220 y 230). Con desorden el resultado de 220 niveles sigue arriba y el de 180 pasa a medias. Lo que no se sabe es cuántos N a cada lado de 220 quedan arriba con el desorden: si los N de 215 y 225 también quedan arriba, el grupo de arriba es una zona alrededor de 220 que el desorden deja entera; si caen, 220 es un punto y la grilla regular lo hace parecer más ancho. No se miró OA por OA qué decide el grupo. Los números de H042 son de 32 arranques (1 día cada uno) sobre el mismo camino de precios.',
    'comprobacion': 'El control es H042 (1,527 con N de 220 y desorden de 5 %; 1,792 de promedio por semilla) y la mejor anterior, H035 (1,509). Cuenta como mejora una combinación con puntaje sobre 1,527 y 12 compras al año o más. Mirar el promedio por semilla y el desvío por N y por desorden, la parte de las corridas que quedan arriba (valor final sobre 6.000 USD y caída bajo 30 %), el valor final y la caída. Si N de 215 y 225 con 5 % dan un promedio cerca de 1,8 y quedan arriba en más de 90 % de las corridas, el grupo de arriba es una zona de 215 a 225 niveles; si dan 0,5 a 0,9, 220 es un punto. Si la ganadora queda en un borde (N de 205 o 240, desorden de 5 o 10 %), la siguiente lo pasa.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'N de 205, 210, 215, 220, 225, 230, 235 o 240 niveles', 'inicial': 220, 'rango': (205, 240), 'opciones': [205, 210, 215, 220, 225, 230, 235, 240]},
        'a': {'regla': 'Siempre 12 USD', 'inicial': 12.0, 'rango': (12.0, 12.0)},
        'factor_b': {'regla': 'Siempre 0,3', 'inicial': 0.3, 'rango': (0.3, 0.3)},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 3 OA (450 USD); después, el '
                                 'corte de 55 USD',
                        'inicial': 1000.0, 'rango': (55.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Desorden de los niveles: "j10" mueve cada nivel libre hasta 10 % del paso de la grilla, hacia arriba o abajo, con un sorteo fijo por semilla (el mismo para cada nivel mientras dura la corrida); Con menos de 3 OA, niveles en la mitad de abajo del rango visto; con 3 OA, al tope del rango. La semilla de cada corrida (0 a 31) fija además cuándo parte la política (1 día por semilla)',
              'azar': True, 'semilla': 0, 'semillas': 32, 'opciones': ['j5', 'j10']},
    },
}

import numpy as np
import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

K = 3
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
    j = int(p.d[1:]) / 100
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
