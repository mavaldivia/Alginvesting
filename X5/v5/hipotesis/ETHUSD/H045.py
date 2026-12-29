FIJOS = ['j5k3', 'j5k4', 'j5k5', 'j5k6']
DINAMICOS = ['j5k3a%d' % k + 'u%d' % u for k in (4, 5) for u in (3500, 4000, 5000, 6000, 7000, 8000, 10000)]

HIPOTESIS = {
    'id': 'H045',
    'activo': 'ETHUSD',
    'compara_con': 'H044',
    'cambio': 'K, la cantidad de OA con la que los niveles pasan al tope del rango visto, deja de ser fijo y depende de la cuenta: vale 3 mientras la cuenta (el valor del cierre anterior) esté bajo un umbral y 4 o 5 desde ahí, con umbral de 3.500, 4.000, 5.000, 6.000, 7.000, 8.000 o 10.000 USD. Ejemplo: con K de 5 desde 5.000 USD, con la cuenta en 4.200 los niveles pasan al tope al tener 3 OA y con la cuenta en 5.300, al tener 5. Cuatro controles de K fijo (3, 4, 5 y 6; el 6 pasa el borde de H044). N de 220 o 230 niveles, la grilla movida al azar hasta 5 % del paso entre niveles y 34 arranques (de 0 a 33 días de desfase): 36 combinaciones, 1.224 corridas. Los datos llegan ahora al 2026-12-29 (H044 corrió hasta el 12-22). Lo demás es H044: mitad de abajo del rango visto, A de 12 USD, factor_B de 0,3, cupo de 3 OA en las primeras 12 horas con exposición y después el corte de 55 USD, regeneración cada hora y nivel de riesgo 0.',
    'mecanismo': 'H044 mostró que K de 4 y 5 le gana a K de 3 en 2026 (el año pierde -840 USD con 3, -304 con 4 y -126 con 5, promedio por corrida) pero hunde los arranques de 0 a 3 días de 2022: con K de 4 esos cuatro arranques dan 1.259 USD y caída de 74 %, contra 7.851 USD y 24 % con K de 3 (2022 en -2.211 contra +1.228 USD). Con los otros 28 arranques K de 4 y 5 da más caída (41 y 45 % contra 24 %) y el valor final sube solo con K de 5 (8.306 contra 7.752 USD). La hipótesis es que en 2022 la cuenta era de 3.000 USD y cada OA pesaba más sobre ella: con 4 o 5 OA abiertas en la caída larga el corte de 55 USD se come una parte grande de la cuenta, mientras que en 2026 la cuenta ya es de unos 7.000 USD y las mismas OA pesan la mitad. Por eso K se ata a la cuenta, no al precio ni a las OA: es la variable que distingue 2022 de 2026 y que el motor ya trae (`valor`, del cierre anterior). Con K de 3 mientras la cuenta esté chica queda el comportamiento seguro de 2022, y con K de 4 o 5 desde un umbral queda la ganancia de 2026. Cuenta además como protección: si la cuenta cae bajo el umbral, K vuelve a 3. No se sabe dónde está el umbral: la cuenta con K de 3 termina en unos 7.800 USD, así que 8.000 y 10.000 USD casi nunca se activan (se dejan de control del extremo); de 3.500 a 6.000 USD cae en el rango del camino. El K de 6 fijo es el borde de H044 (K de 5 era el borde de arriba). Comprobación antes de correr, con los datos nuevos (N de 230, arranques de 0 a 3 días; valor final en USD y peor caída): K de 3 fijo da de 7.895 a 7.937 USD y 24 a 25 %; K de 5 fijo da 874, 863, 715 y 5.151 USD y 71 a 82 %; K de 5 desde 4.000 USD da 1.484, 1.499, 3.961 y 3.977 USD y 43 a 70 %; desde 5.000 USD da de 8.995 a 9.088 USD y 24 a 25 %; desde 6.000 USD da de 8.860 a 9.133 USD y 24 a 25 %. O sea que con 5.000 y 6.000 USD no se hunde ninguno de los cuatro arranques y el valor final sube cerca de 14 % contra K de 3 con la misma caída, y con 4.000 USD sí se hunden: la cuenta tiene que ser de bastante más que los 3.000 iniciales para que las OA de más no la quemen. Son cuatro arranques por celda, un indicio y no una medida; no se sabe si el efecto es parejo con los otros 30 arranques. Un solo camino de precios y arranques pegados, un día entre cada uno.',
    'comprobacion': 'El control es H044 (1,552 con N de 230, desorden de 5 % y K de 3 fijo; 1,790 de promedio por semilla con desvío de 0,044) con los datos nuevos: K de 3 fijo está dentro de esta tanda con las dos N. Cuenta como mejora una combinación con puntaje sobre el de K de 3 fijo en esta misma tanda y 12 compras al año o más. Mirar por umbral (y K de 4 o de 5) el promedio por semilla, la parte de las corridas que quedan arriba (valor final sobre 6.000 USD y caída bajo 30 %), las cuentas hundidas, la peor caída y lo que pierde 2026. Si K de 5 desde 4.000 a 5.000 USD sube 2026 sin hundir los arranques de 0 a 3 días, la cuenta era la variable; si se hunden igual, el hundimiento no depende de la cuenta y la hipótesis cae. Si con K de 5 desde 5.000 y 6.000 USD sigue sin hundirse ningún arranque en los 34 y el valor final queda sobre el de K de 3, el umbral de 5.000 a 6.000 USD es una regla y no un punto; si la ganadora queda en el umbral de 3.500 o de 10.000 USD, es un borde y la siguiente lo pasa.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'N de 220 o 230 niveles', 'inicial': 220, 'rango': (220, 230), 'opciones': [220, 230]},
        'a': {'regla': 'Siempre 12 USD', 'inicial': 12.0, 'rango': (12.0, 12.0)},
        'factor_b': {'regla': 'Siempre 0,3', 'inicial': 0.3, 'rango': (0.3, 0.3)},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 3 OA (450 USD); después, el '
                                 'corte de 55 USD',
                        'inicial': 1000.0, 'rango': (55.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Desorden de los niveles y K: "j5k3" mueve cada nivel libre hasta 5 % del paso de la grilla, hacia arriba o abajo, con un sorteo fijo por semilla, y manda los niveles al tope del rango cuando hay 3 OA o más (K fijo); "j5k3a5u5000" es lo mismo con K de 3 mientras la cuenta esté bajo 5.000 USD y de 5 desde ahí. Con menos de K OA, niveles en la mitad de abajo del rango visto',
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
