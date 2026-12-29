HIPOTESIS = {
    'id': 'H042',
    'activo': 'ETHUSD',
    'compara_con': 'H041',
    'cambio': 'Los niveles de la grilla regular de H037 (mitad de abajo del rango visto) se mueven al azar hasta 0, 5, 15 o 30 % del paso entre niveles, con N de 180, 200, 220 y 250 y un sorteo fijo por semilla (el mismo para cada nivel mientras dura la corrida). Son 16 combinaciones con 32 semillas (512 corridas). Lo demás es lo de H038: A de 12 USD, factor_B de 0,3, cupo de 3 OA en las primeras 12 horas con exposición y después el corte de 55 USD, niveles al tope del rango con 3 OA, regeneración cada hora y nivel de riesgo 0. Con 0 % de desorden y N de 180 o 220 es H037.',
    'mecanismo': 'En H038 la grilla regular dio 0,631, 0,505, 1,170, 0,556 y 0,665 con N de 200, 210, 230, 240 y 260 contra 1,639 con 220, y en H040 con niveles al azar el puntaje fue de 0,446 a 0,823 y sube parejo con N. Una lectura posible, no medida, es que la grilla regular de 180 y 220 cae justo en los precios de ETH y que con otros N no. Si es así, moverla un poco debería bajar de golpe el puntaje de 180 y 220 hasta el de los otros N. Antes de formular esta hipótesis se miró con 4 arranques (0, 5, 10 y 15 días) el valor final en USD y la peor caída. Con N de 220 y la grilla regular: 7.427 y 24 %, 7.585 y 24 %, 7.584 y 24 % y 7.409 y 24 %; con 5 % de desorden de 7.516 a 7.885 USD y caída de 23 a 24 %; con 15 % de 7.461 a 8.148 USD y de 21 a 25 %; con 30 % de 7.384 a 8.458 USD y de 20 a 25 %. No baja. Con N de 200 y la grilla regular de 4.635 a 4.701 USD y caída de 41 %, y con 30 % de desorden 4.467, 4.486, 4.858 y 6.798 USD (esta última con caída de 23 %, como las de N de 220). Con N de 250 la grilla regular da de 3.695 a 3.968 USD y caída de 47 a 48 %, y con 30 % de 4.334 a 5.804 USD y 48 %. Con N de 180 la grilla regular da de 7.124 a 7.226 USD y caída de 20 %, y con 30 % 7.150, 5.216 (caída de 42 %), 6.655 y 7.278 USD. Con 4 arranques cada número es un indicio y no una medida. Lo que se ve es que el resultado de ETHUSD cae en dos grupos (unos 7.400 USD y 20 a 25 % de caída, o unos 4.600 USD y 41 a 48 %) y que el desorden a veces pasa una corrida de un grupo al otro (una de N de 200 sube al de arriba y una de 180 baja al de abajo). No se sabe qué decide el grupo. No se miró OA por OA.',
    'comprobacion': 'El control es H037 (grilla regular sin desorden: 1,454 con N de 180 y 1,639 con 220, con 20 arranques) y H038 (0,631 con N de 200 y 0,665 con 260); la mejor de ETHUSD es H035 con 1,509. Cuenta como mejora una combinación con puntaje sobre 1,509 y 12 compras al año o más. Mirar el promedio por semilla y el desvío por N y por desorden, la parte de las corridas que quedan en el grupo de arriba (valor final sobre 6.000 USD y caída bajo 30 %), el valor final y la caída. Si con 5 y 15 % de desorden las N de 180 y 220 siguen sobre 1,2 de promedio y las de 200 y 250 siguen bajo 0,8, lo que separa a las N no es dónde cae cada nivel sino otra cosa; si todas bajan a 0,5 o 0,9, era suerte de la grilla. Si la ganadora queda en un borde (N de 180 o 250, desorden de 0 o 30 %), la siguiente lo pasa.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'N de 180, 200, 220 o 250 niveles', 'inicial': 220, 'rango': (180, 250), 'opciones': [180, 200, 220, 250]},
        'a': {'regla': 'Siempre 12 USD', 'inicial': 12.0, 'rango': (12.0, 12.0)},
        'factor_b': {'regla': 'Siempre 0,3', 'inicial': 0.3, 'rango': (0.3, 0.3)},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 3 OA (450 USD); después, el '
                                 'corte de 55 USD',
                        'inicial': 1000.0, 'rango': (55.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Desorden de los niveles: "j15" mueve cada nivel libre hasta 15 % del paso de la grilla, hacia arriba o abajo, con un sorteo fijo por semilla (el mismo para cada nivel mientras dura la corrida); "j0" es la grilla regular de H037. Con menos de 3 OA, niveles en la mitad de abajo del rango visto; con 3 OA, al tope del rango. La semilla de cada corrida (0 a 31) fija además cuándo parte la política (1 día por semilla)',
              'azar': True, 'semilla': 0, 'semillas': 32, 'opciones': ['j0', 'j5', 'j15', 'j30']},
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
