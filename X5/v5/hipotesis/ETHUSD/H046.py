# 'j5k3' (K fijo) y 'j5k3a5u6000' (la ganadora de H045) son los controles; el resto es K de 8, 9 o 10 desde 4.200 a 5.000 USD y
# K de 9 desde 5.500.
FIJOS = ['j5k3', 'j5k3a5u6000']
DINAMICOS = ['j5k3a%d' % k + 'u%d' % u for k in (8, 9, 10) for u in (4200, 4400, 4600, 4800, 5000)] + ['j5k3a9u5500']

HIPOTESIS = {
    'id': 'H046',
    'activo': 'ETHUSD',
    'compara_con': 'H045',
    'cambio': 'K, la cantidad de OA con la que los niveles pasan al tope del rango visto, sigue dependiendo de la cuenta como en H045 (3 mientras la cuenta esté bajo un umbral), pero el K de arriba pasa de 4 o 5 a 8, 9 o 10, con el umbral cada 200 USD entre 4.200 y 5.000 USD (más K de 9 desde 5.500 USD). Ejemplo: con K de 9 desde 4.600 USD, con la cuenta en 4.300 los niveles pasan al tope al tener 3 OA y con la cuenta en 4.700, al tener 9. Dos controles: K fijo de 3 y la ganadora de H045 (K de 5 desde 6.000 USD). N de 220 o 230 niveles, la grilla movida al azar hasta 5 % del paso entre niveles y 34 arranques (de 0 a 33 días de desfase): 18 reglas de K por 2 de N, 36 combinaciones y 1.224 corridas. Lo demás es H045: mitad de abajo del rango visto, A de 12 USD, factor_B de 0,3, cupo de 3 OA en las primeras 12 horas con exposición y después el corte de 55 USD, regeneración cada hora y nivel de riesgo 0. Los datos llegan al 2026-12-29, igual que en H045.',
    'mecanismo': 'En H045 K de 4 y de 5 desde un umbral de 5.000 a 7.000 USD empataron (2,0 a 2,1 de promedio contra 1,81 de K fijo de 3) y el K más alto probado quedó en el borde. Antes de formular se midió con 4 arranques (4, 8, 12 y 16 días de desfase, N de 230; valor final en USD y peor caída): K fijo de 3 da 7.649 a 7.952 USD con caída de 24 a 25 %; K de 5 desde 6.000 USD 8.444 a 9.058 (23 a 25 %); K de 6 desde 6.000 8.789 a 9.361; K de 7 desde 4.500, 5.000 y 5.500 USD 9.926 a 10.192, 9.809 a 9.983 y 9.617 a 9.853; K de 8 desde 4.500 y 5.000 USD 10.547 a 10.775 y 10.169 a 10.967 (24 a 25 %), pero desde 5.500, 6.000 y 7.000 USD hay arranques que caen a 8.205 (32 %), 5.271 (35 %) y 5.875 (36 %); K de 9 desde 4.500 y 5.000 USD 11.215 a 11.430 y 10.927 a 11.514 (24 a 25 %), el mejor, y desde 5.500 USD 8.846 y 8.866 (31 %) en dos de cuatro; K de 10 y de 12 desde 4.500 y 5.000 USD bajan a 8.241 a 9.061 (26 a 30 %), y desde 6.000 USD K de 10 llega a 3.707 (50 %). Con umbral de 4.000 USD K de 9, 10 y 12 se hunden en tres de los cuatro arranques (3.006 a 3.376 USD, caída de 47 a 48 %), el mismo precipicio que K de 5 tuvo en H045 (1,163). O sea que sube el valor final cerca de 45 % sobre K de 3 con K de 8 o 9 y umbral de 4.500 a 5.000 USD, con K de 10 o más ya baja, y bajo 4.500 USD hay un precipicio; falta ver dónde está entre 4.000 y 4.500 USD. Una lectura posible, no medida, es que con la cuenta bajo unos 4.500 USD más de 8 OA abiertas llenan el cupo antes de que el corte las saque. Son 4 arranques por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'Los controles son K fijo de 3 (1,814 en H045) y K de 5 desde 6.000 USD (2,083 en H045, 2,099 con 5.000 USD), con los mismos datos y las mismas semillas. Cuenta como mejora una combinación con puntaje sobre 1,767 (H045) y 12 compras al año o más. Mirar el promedio por semilla por K (8, 9 y 10) y por umbral (4.200, 4.400, 4.600, 4.800, 5.000 y 5.500 USD), las cuentas hundidas (valor final bajo 3.000 USD) y la peor caída por celda, y dónde está el precipicio entre 4.000 y 4.500 USD: si K de 9 se hunde en 4.200 o 4.400 USD y no en 4.600 o más, el borde queda a menos de 400 USD de la ganadora y la regla es frágil; si no se hunde, el siguiente paso baja el umbral. Si la ganadora queda en un borde de K (8 o 10) la siguiente lo pasa. La ejecución se corta a las 2 horas como en H045 (se hicieron 926 de 1.224 corridas): el análisis usa las combinaciones que terminaron, y lo que falte queda en pendientes.json. Un solo camino de precios y arranques pegados (1 día entre cada uno).',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'N de 220 o 230 niveles', 'inicial': 220, 'rango': (220, 230), 'opciones': [220, 230]},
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
