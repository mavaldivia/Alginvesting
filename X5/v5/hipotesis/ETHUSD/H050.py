# La política de H048 (K de 9 desde 4.800 USD, 3 mientras la cuenta esté bajo eso, desorden de 5 %) con el reloj cada 6, 8 o 9 horas y N de 240 a 250.
FIJOS = []
DINAMICOS = ['j5k3a9u4800']

HIPOTESIS = {
    'id': 'H050',
    'activo': 'ETHUSD',
    'compara_con': 'H048',
    'cambio': 'El reloj, que regenera los niveles cada 6 horas desde H046 (en H047 era cada hora), pasa a 6, 8 o 9 horas, cruzado con N de 240, 242, 244, 246, 248 y 250 niveles libres (la ganadora de H048 es N de 244 con 6 horas). Ejemplo: con el reloj cada 8 horas y 244 niveles libres, los niveles se regeneran a las 00:00, 08:00 y 16:00 en vez de cada seis horas, así que un nivel que el precio toca a las 03:00 espera hasta las 08:00 para reponerse en vez de las 06:00. Son 18 combinaciones con 68 semillas, 1.224 corridas. Lo demás es H048: K de 9 desde 4.800 USD de cuenta y de 3 bajo eso, niveles de la mitad de abajo del rango visto movidos al azar hasta 5 % del paso, A de 12 USD, factor_B de 0,3, corte de 55 USD pasadas 12 horas con exposición y nivel de riesgo 0.',
    'mecanismo': 'En ETHUSD H048 (2,682; 11.466 USD, caída de 21,2 %) quedó en un pico de N con el reloj en 6 horas, y H049 (desorden de 5 a 40 % con N de 220 a 250) no lo pasó (2,666). Antes de formular se midió con 6 arranques (semillas 0 a 5) la ganadora de H048 cambiando una palanca por vez (puntaje de la ficha: 0,89 por valor final sobre 3.000 USD menos 2,17 por la peor caída): con N de 244 y reloj de 6 horas 2,98 (11.598 USD y 21,4 %); el nivel de riesgo de 3, 7, 14 y 30 da 2,67, 2,72, 0,92 y 0,73 (más OA a la vez empeora, así que se queda en 0); la parte del rango donde van los niveles de 20, 30, 40, 45, 55 y 60 % en vez de 50 % da 1,03, -0,05, -0,93, -0,17, 2,00 y -0,50 (50 % es un pico); un tercer escalón de K (de 5 a 30 OA desde 6.000 a 10.000 USD de cuenta) da de 2,43 a 2,93, no supera el 2,98; A y corte según la posición del precio dan de 2,96 a 2,97, lo mismo que el control. Lo único que se movió fue el reloj: con 8 horas y N de 242, 244, 246, 248 y 250 da 2,95, 3,07, 3,10, 3,07 y 3,07 (de 11.529 a 11.951 USD, caída de 21 a 22 %), o sea una meseta de cinco valores seguidos, contra 2,84, 2,98, 2,84, 2,56 y 2,45 con 6 horas (picos); con 7, 9, 10 y 11 horas da de 1,41 a 3,04 con picos aislados (7 horas: 2,05, 3,04, 2,03, 2,53, 2,00 y 1,91 de N 238 a 250), y de 2 a 5 horas y de 12 a 24 horas da de 0,35 a 2,87 con N de 230 y 244. Son 6 arranques por celda y un solo camino de cinco años: sirve para elegir qué cruzar, no para medir.',
    'comprobacion': 'El control es la ganadora de H048 (N de 244, reloj de 6 horas, promedio por semilla 2,946 y puntaje 2,682, con las mismas 68 semillas que dan el error entre arranques). Cuenta como mejora una combinación con puntaje sobre 2,682 y 12 compras al año o más; la medida previa da 3,07 a 3,10 de promedio por arranque con 8 horas, o sea un salto esperado de 0,1 a 0,15 en el promedio. Con 68 arranques una diferencia de menos de 0,08 no se toma como real. Mirar el puntaje por reloj (6, 8 y 9 horas) y por N, el valor final, la peor caída, el error entre arranques y cuántos N seguidos del reloj de 8 horas quedan sobre el control. Si la ganadora queda con 8 horas y el puntaje de los N vecinos es parecido (meseta, como en la medida previa), el reloj de 8 horas es la forma de dejar de depender de un N de pico y la hipótesis siguiente puede abrir otro eje; si queda con 6 o 9 horas en un N solo, es otro pico de la grilla y ETHUSD sigue sin una palanca estable.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'N de 240, 242, 244, 246, 248 o 250 niveles libres', 'inicial': 244, 'rango': (240, 250), 'opciones': [240, 242, 244, 246, 248, 250]},
        'a': {'regla': 'Siempre 12 USD', 'inicial': 12.0, 'rango': (12.0, 12.0)},
        'factor_b': {'regla': 'Siempre 0,3', 'inicial': 0.3, 'rango': (0.3, 0.3)},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 3 OA (450 USD); después, el '
                                 'corte de 55 USD',
                        'inicial': 1000.0, 'rango': (55.0, 1000.0)},
        'delta_h': {'regla': 'Cada 6, 8 o 9 horas, para poder cambiar de estado', 'inicial': 6.0, 'rango': (6.0, 9.0), 'opciones': [6.0, 8.0, 9.0]},
        'd': {'regla': 'Desorden de los niveles y K: "j5k3" mueve cada nivel libre hasta 5 % del paso de la grilla, hacia arriba o abajo, con un sorteo fijo por semilla, y manda los niveles al tope del rango cuando hay 3 OA o más (K fijo); "j5k3a8u6000" es lo mismo con K de 3 mientras la cuenta esté bajo 6.000 USD y de 8 desde ahí. Con menos de K OA, niveles en la mitad de abajo del rango visto',
              'azar': True, 'semilla': 0, 'semillas': 68, 'opciones': FIJOS + DINAMICOS},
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
