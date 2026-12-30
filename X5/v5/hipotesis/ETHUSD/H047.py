# K de 9 desde 4.800 USD (la ganadora de H046) con N de 201 a 236, uno por uno.
FIJOS = []
DINAMICOS = ['j5k3a9u4800']

HIPOTESIS = {
    'id': 'H047',
    'activo': 'ETHUSD',
    'compara_con': 'H046',
    'cambio': 'N, la cantidad de niveles libres, pasa de 220 o 230 (H046) a cada valor entero entre 201 y 236 (36 valores), con la regla de K ganadora de H046 fija: K de 9 desde 4.800 USD de cuenta (3 mientras la cuenta esté bajo 4.800 USD). Ejemplo: con N de 224 hay 224 niveles libres entre el mínimo visto y la mitad del rango visto, y con 9 OA abiertas o más se ponen en el tope del rango. Son 36 combinaciones con 34 arranques (de 0 a 33 días de desfase), 1.224 corridas. Lo demás es H046: la grilla movida al azar hasta 5 % del paso entre niveles, mitad de abajo del rango visto, A de 12 USD, factor_B de 0,3, cupo de 3 OA en las primeras 12 horas con exposición y después el corte de 55 USD, regeneración cada hora y nivel de riesgo 0.',
    'mecanismo': 'En ETHUSD el puntaje de N no sigue una línea sino picos aislados. En H046 N de 220 y 230 dio 1,697 y 2,116 de promedio, y la ganadora (K de 9 desde 4.800 USD, N de 230, 2,629; 11.500 USD, caída de 24,2 %) está en un pico. Antes de formular se midió con K de 9 desde 4.800 USD y 6 arranques (4, 8, 12, 16, 20 y 24 días de desfase; valor final promedio en USD y peor caída promedio): N de 200: 3.721 y 42 %; 205: 8.776 y 24 %; 210: 4.296 y 46 %; 215: 4.479 y 46 %; 218: 4.140 y 47 %; 219: 4.284 y 46 %; 220: 11.651 y 21 %; 221: 5.691 y 41 % (una cuenta bajo 3.000 USD de 6); 222: 4.719 y 46 %; 224: 10.140 y 30 % (de 7.131 a 11.776); 225: 4.161 y 48 %; 228: 4.363 y 48 %; 230: 11.408 y 24 %; 232: 4.577 y 48 %; 235: 4.861 y 48 %; 240: 4.289 y 48 %; 250: 6.541 y 48 %. Con K de 9 desde 4.600 y 5.000 USD también: N de 230 da 11.388 y 11.340 USD, de 240 3.952 y 4.730 y de 250 6.937 y 6.235. O sea que N de 205, 220, 224 y 230 rinden entre 8.800 y 11.700 USD con caída de 21 a 30 % y todo lo demás entre 3.700 y 6.900 USD con caída de 41 a 48 %; el valor de cada pico es parecido entre arranques (de 11.215 a 11.514 USD con N de 230). No se sabe por qué: una lectura posible, no medida, es que el reparto de N niveles en la mitad de abajo del rango con el corte de 55 USD y A de 12 USD cae en fase con los precios de ETHUSD solo para algunos N. Lo que sí se ve es que N de 220 le gana a N de 230 con la misma regla de K, y en H046 esa combinación quedó a medias por el tope de tiempo. Son 6 arranques por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es N de 230 con K de 9 desde 4.800 USD, la ganadora de H046 (2,629), con los mismos datos y las mismas semillas del resto. Cuenta como mejora una combinación con puntaje sobre 2,629 y 12 compras al año o más. Mirar el promedio por semilla por N, qué N quedan en pico (valor final sobre 8.000 USD) y cuáles en el bajo (sobre 3.000 y 7.000 USD), la peor caída y las cuentas hundidas, y si los picos se repiten entre arranques de 0 a 33 días. Si N de 220 queda sobre N de 230, la ganadora pasa a 220; si aparece un pico en un N no visto (de 206 a 219 o de 225 a 236), se mira su ancho (uno o dos valores) y si se repite en los 34 arranques, porque un pico de un solo N es más una coincidencia con este camino de precios que una regla. La ejecución se corta a las 2 horas como en H045 y H046: el análisis usa las combinaciones que terminaron y lo que falte queda en pendientes.json.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'N de 201 a 236 niveles, uno por uno', 'inicial': 230, 'rango': (201, 236), 'opciones': list(range(201, 237))},
        'a': {'regla': 'Siempre 12 USD', 'inicial': 12.0, 'rango': (12.0, 12.0)},
        'factor_b': {'regla': 'Siempre 0,3', 'inicial': 0.3, 'rango': (0.3, 0.3)},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 3 OA (450 USD); después, el '
                                 'corte de 55 USD',
                        'inicial': 1000.0, 'rango': (55.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Desorden de los niveles y K: "j5k3" mueve cada nivel libre hasta 5 % del paso de la grilla, hacia arriba o abajo, con un sorteo fijo por semilla, y manda los niveles al tope del rango cuando hay 3 OA o más (K fijo); "j5k3a8u6000" es lo mismo con K de 3 mientras la cuenta esté bajo 6.000 USD y de 8 desde ahí. Con menos de K OA, niveles en la mitad de abajo del rango visto',
              'azar': True, 'semilla': 0, 'semillas': 34, 'opciones': FIJOS + DINAMICOS},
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
