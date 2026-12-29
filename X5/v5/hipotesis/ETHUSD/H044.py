HIPOTESIS = {
    'id': 'H044',
    'activo': 'ETHUSD',
    'compara_con': 'H043',
    'cambio': 'K, la cantidad de OA con la que los niveles pasan al tope del rango visto (en H043 es 3), pasa por 2, 3, 4 y 5, con N de 220 o 230 niveles y la grilla de H043 movida al azar hasta 5 o 10 % del paso entre niveles (sorteo fijo por semilla). Son 16 combinaciones con 32 semillas (512 corridas). Lo demás es lo de H043: mitad de abajo del rango visto, A de 12 USD, factor_B de 0,3, cupo de 3 OA en las primeras 12 horas con exposición y después el corte de 55 USD, regeneración cada hora y nivel de riesgo 0.',
    'mecanismo': 'K es un número que quedó fijo en 3 desde H024 y no se volvió a mover con la política de hoy (A de 12 USD, factor_B de 0,3, corte de 55 USD). Antes de formular esta hipótesis se miró OA por OA una corrida de H043 (N de 230, desorden de 5 %, semilla 0): en 2026 hay 278 cierres, 60 por pérdida máxima (-3.402 USD, promedio de -56,7) y 218 por trailing stop (+2.660 USD, promedio de +12,2), o sea 2026 neto de -742 USD; 34 de esos 60 cortes (-1.928 USD) son de noviembre (6) y diciembre (28), cuando el precio de cierre del mes baja de 2.252 en octubre a 1.663 y a 1.472 y las OA abiertas son 21,5 y 13,2 en promedio. En 2022 hubo 28 cortes (-1.553 USD) y en 2025 14 (-781 USD); 2023 y 2024 ninguno. Con K de 3 el máximo de OA abiertas a la vez de H043 es 46. Antes de formular esta hipótesis se corrió también una comprobación de dos arranques (semilla 0 y 16, N de 230, desorden de 5 %; valor final en USD y peor caída). Con K de 3: 7.861 y 25 % (7.824 y 25 %). Con K de 2: 5.790 y 29 % (7.441 y 24 %). Con K de 4: 874 y 71 % (7.461 y 55 %) y con K de 5: 874 y 71 % (7.731 y 55 %). Con dos arranques cada número es un indicio y no una medida. Lo que se ve es que K de 3 queda en el máximo de la comprobación y que con 4 o más un arranque se hunde y el otro baja a la mitad en caída; no se sabe por qué cae ahí. Una lectura posible, no medida, es que con K de 4 o más los niveles de abajo siguen puestos con más OA abiertas y una caída larga llena el cupo antes de que el corte las saque. Todo sobre el mismo camino de precios.',
    'comprobacion': 'El control es H043 (1,552 con N de 230, desorden de 5 % y K de 3; 1,790 de promedio por semilla con desvío de 0,044) y H042 (1,527). Cuenta como mejora una combinación con puntaje sobre 1,552 y 12 compras al año o más. Mirar el promedio por semilla y el desvío por K (2, 3, 4 y 5), por N (220 y 230) y por desorden (5 y 10 %), la parte de las corridas que quedan arriba (valor final sobre 6.000 USD y caída bajo 30 %), las cuentas hundidas (valor final bajo 3.000 USD), el valor final, la peor caída y lo que pierde 2026. Si con K de 4 y 5 se hunden o suben la caída en la mayoría de los 32 arranques, K de 3 es un borde con precipicio hacia arriba, como A de 12 USD en H031; si K de 2 baja el promedio, 3 es el máximo. Si la ganadora queda en un borde (K de 2 o 5, N de 220 o 230 con desorden de 10 %), la siguiente lo pasa.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'N de 220 o 230 niveles', 'inicial': 220, 'rango': (220, 230), 'opciones': [220, 230]},
        'a': {'regla': 'Siempre 12 USD', 'inicial': 12.0, 'rango': (12.0, 12.0)},
        'factor_b': {'regla': 'Siempre 0,3', 'inicial': 0.3, 'rango': (0.3, 0.3)},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 3 OA (450 USD); después, el '
                                 'corte de 55 USD',
                        'inicial': 1000.0, 'rango': (55.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Desorden de los niveles y K: "j10k4" mueve cada nivel libre hasta 10 % del paso de la grilla, hacia arriba o abajo, con un sorteo fijo por semilla (el mismo para cada nivel mientras dura la corrida), y manda los niveles al tope del rango cuando hay 4 OA o más. Con menos de K OA, niveles en la mitad de abajo del rango visto',
              'azar': True, 'semilla': 0, 'semillas': 32, 'opciones': ['j5k2', 'j5k3', 'j5k4', 'j5k5', 'j10k2', 'j10k3', 'j10k4', 'j10k5']},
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


def politica(e, p):
    _ver(e)
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente. Hasta el arranque de la
    # semilla tampoco se entregan niveles, así que no hay compras.
    if not e.actualiza or e.minimo is None or e.ts < _visto['inicio'] + p.semilla * DESFASE:
        return None
    if e.n_oa < int(p.d.split('k')[1]):
        niveles = _tramo_normal(e, p)
    else:
        # Con K OA los niveles van al tope del rango (360 ticks bajo el máximo): ahí casi nunca llega el precio.
        desde = max(e.minimo, e.maximo - 2 * p.n * niv.TICK)
        niveles = niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(desde, e.maximo), oa=e.niveles_oa).niveles
    viejo = _visto['expuesta_desde'] is not None and e.ts - _visto['expuesta_desde'] >= PLAZO
    return Ajuste(niveles=niveles, perdida_max=CORTE if viejo else PM_CUPO)
