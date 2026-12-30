# K de 9 desde 4.800 USD (la ganadora de H046) con el desorden de los niveles de 5 a 40 % del paso de la grilla (j) y N de 220 a 250, reloj cada 6 horas.
FIJOS = []
DINAMICOS = [f'j{j}k3a9u4800' for j in (5, 10, 15, 20, 30, 40)]

HIPOTESIS = {
    'id': 'H049',
    'activo': 'ETHUSD',
    'compara_con': 'H048',
    'cambio': 'El desorden con el que cada nivel libre se mueve al azar (un sorteo fijo por semilla), que en H048 era de hasta 5 % del paso de la grilla, pasa a 5, 10, 15, 20, 30 o 40 %, cruzado con N de 220, 230, 240, 244, 247 y 250 niveles libres. Ejemplo: con N de 244 el paso de la grilla entre el mínimo visto y la mitad del rango visto es (mitad − mínimo) / 244; con un mínimo de 880 USD y una mitad de 2.900 USD son 8,3 USD, y con desorden de 10 % cada nivel se mueve hasta 0,83 USD arriba o abajo de su lugar en la grilla. Son 36 combinaciones con 34 arranques (de 0 a 33 días de desfase), 1.224 corridas. Lo demás es H048: K de 9 desde 4.800 USD de cuenta (3 mientras esté bajo), reloj cada 6 horas, niveles en la mitad de abajo del rango visto, A de 12 USD, factor_B de 0,3, cupo de 3 OA en las primeras 12 horas con exposición y después el corte de 55 USD, y nivel de riesgo 0.',
    'mecanismo': 'En ETHUSD con el reloj cada 6 horas los picos de N de H047 se convierten en una meseta: en H048 N de 237 a 250 dan de 2,75 a 2,95 de promedio por semilla igual que 220 a 236 (2,75 a 2,91), y bajo 200 el promedio es de 1,56 a 2,17 (200 da 2,48), así que N ya no es una palanca fina. Lo que sí cambia el resultado y está fijo desde H043 es el desorden de los niveles. Antes de formular se midió con N de 220, 230, 244 y 250 y 4 arranques (4, 12, 20 y 28 días; 16 corridas por celda, valor final promedio en USD, peor caída promedio, mínimo entre corridas): desorden de 5, 10, 15, 20, 30, 40, 50, 75 y 100 %: 10.971, 11.536, 11.380, 11.330, 11.253, 10.827, 10.960, 8.697 y 8.426 USD; 24,3, 22,4, 22,6, 22,7, 22,6, 22,7, 22,5, 29,5 y 30,0 % de caída; mínimo de 3.349, 11.145, 10.036, 10.036, 10.317, 8.991, 9.173, 2.030 y 2.502 USD (con 75 y 100 % se hunde una corrida de 16). O sea que con 10 a 30 % el promedio sube 3 a 5 % sobre 5 %, la caída baja 2 puntos y el peor caso sube de 3.349 a más de 10.000 USD; la de 5 % tiene una corrida mala que arrastra el promedio. Sin desorden (0 %) da 8.136 USD y 29,9 % con N de 244 y 250, y con 2 % 10.496 y 26,3 %, o sea que el desorden hace falta y la meseta está entre 10 y 50 %. La fracción del rango donde van los niveles (hoy la mitad de abajo) es un máximo con precipicio a los dos lados: con 40, 45, 55, 60 y 70 % da 2.266, 3.327, 9.710, 4.227 y 2.795 USD (contra 10.519 con 50 %), así que queda en 50 %. Son 8 a 16 corridas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es el desorden de 5 % (la ganadora de H048, N de 244, 2,682 con 36 semillas), con los mismos datos y el reloj de 6 horas. Cuenta como mejora una combinación con puntaje sobre 2,682 y 12 compras al año o más; como el puntaje promedio de las N de 220 a 250 en H048 ya es de 2,75 a 2,95 y el desvío entre semillas pesa en el criterio, la mejora esperada viene de que el desorden de 10 a 30 % baje ese desvío y suba el peor caso. Mirar el promedio por desorden (5 a 40 %) y por N, el desvío entre semillas, el valor final, la peor caída, el mínimo entre arranques y las cuentas hundidas contra el control. Si la ganadora está en desorden de 40 % o en N de 220, la siguiente pasa ese borde; si queda en 10 a 30 % con N entre 237 y 250, la forma del reparto ya no es palanca en ETHUSD. Con 34 arranques por combinación, una diferencia de menos de 0,1 de puntaje entre combinaciones vecinas es de ruido.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'N de 220, 230, 240, 244, 247 o 250 niveles libres', 'inicial': 230, 'rango': (220, 250), 'opciones': [220, 230, 240, 244, 247, 250]},
        'a': {'regla': 'Siempre 12 USD', 'inicial': 12.0, 'rango': (12.0, 12.0)},
        'factor_b': {'regla': 'Siempre 0,3', 'inicial': 0.3, 'rango': (0.3, 0.3)},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 3 OA (450 USD); después, el '
                                 'corte de 55 USD',
                        'inicial': 1000.0, 'rango': (55.0, 1000.0)},
        'delta_h': {'regla': 'Cada 6 horas, para poder cambiar de estado', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'd': {'regla': 'Desorden de los niveles y K (el número después de j es el desorden en % del paso: "j10k3a9u4800" es 10 %): "j5k3" mueve cada nivel libre hasta 5 % del paso de la grilla, hacia arriba o abajo, con un sorteo fijo por semilla, y manda los niveles al tope del rango cuando hay 3 OA o más (K fijo); "j5k3a8u6000" es lo mismo con K de 3 mientras la cuenta esté bajo 6.000 USD y de 8 desde ahí. Con menos de K OA, niveles en la mitad de abajo del rango visto',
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
