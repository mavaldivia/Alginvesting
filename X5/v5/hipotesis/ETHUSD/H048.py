# K de 9 desde 4.800 USD (la ganadora de H046) con N de 185 a 200 y de 237 a 250, uno por uno, más 220 y 230 de control, con el reloj cada 6 horas.
FIJOS = []
DINAMICOS = ['j5k3a9u4800']

HIPOTESIS = {
    'id': 'H048',
    'activo': 'ETHUSD',
    'compara_con': 'H047',
    'cambio': 'N, la cantidad de niveles libres, sale del rango que cubrió H047 (de 201 a 236): se prueba cada valor entero de 185 a 200 y de 237 a 250 (30 valores), más 220, 227, 230 y 236 de control, que dieron picos en H047 (34 en total), con la regla de K de H047 (K de 9 desde 4.800 USD de cuenta, 3 mientras la cuenta esté bajo eso) y el resto igual. Además los niveles se regeneran cada 6 horas en vez de cada 1 hora: la corrida sale de 3 a 5 veces más rápida y, en lo medido abajo, da lo mismo. Ejemplo: con N de 244 hay 244 niveles libres entre el mínimo visto y la mitad del rango visto, regenerados cada 6 horas. Son 34 combinaciones con 36 arranques (de 0 a 35 días de desfase), 1.224 corridas. Lo demás es H047: la grilla movida al azar hasta 5 % del paso entre niveles, mitad de abajo del rango visto, A de 12 USD, factor_B de 0,3, cupo de 3 OA en las primeras 12 horas con exposición y después el corte de 55 USD, y nivel de riesgo 0.',
    'mecanismo': 'En ETHUSD el puntaje de N no sigue una línea sino picos aislados: en H047 (23 de 36 valores terminaron) N de 204, 211, 214, 217, 220, 227, 230 y 236 dan de 2,16 a 2,92 de promedio por semilla y los demás N entre 0,08 y 1,74, con la ganadora (N de 230, 2,629) en un pico. Falta lo de afuera del rango: de 185 a 200 y de 237 a 250 solo se midió N de 200, 240 y 250 (3.721, 4.289 y 6.541 USD con 6 arranques, antes de H047). Antes de formular se midió con N de 230 y 220 y 4 arranques (4, 12, 20 y 28 días; valor final promedio en USD y peor caída): con el reloj cada 1, 2, 3, 6, 12 y 24 horas, 11.500 y 11.337, 11.398 y 11.525, 11.023 y 11.230, 11.389 y 11.457, 10.484 y 9.936, y 10.370 y 10.074 USD (N de 230 y de 220), con caída de 19 a 26 % en todos; ocho corridas en paralelo tardan 62 segundos con 1 hora y 19 con 6 (carga de datos incluida), así que 6 horas queda como el reloj más lento que no cambia el resultado. Otras palancas de la ganadora son puntas: la pérdida máxima del cupo de 300, 375, 450, 600 y 750 USD da 8.051, 10.803, 11.500, 4.355 y 3.845 USD con N de 230; A de 11,5, 12, 12,25, 12,5 y 12,75 USD da 2.908, 11.389, 2.997, 2.259 y 2.147 USD (con N de 220, 3.414, 11.457, 5.730, 4.809 y 2.283); el nivel de riesgo de 14, 40 y 100 en vez de 0 da 6.865, 8.424 y 6.791 USD con caída de 48 a 93 %; y una grilla anclada en múltiplos de un paso fijo (de 8 a 20 USD) en vez de repartir N niveles da de 2.800 a 5.500 USD. O sea que 12 USD de A, 450 USD de pérdida máxima y los niveles que se mueven con el rango son un conjunto que funciona junto, y N es el único eje con picos que se pueden recorrer sin romperlo. Son 4 arranques por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control son N de 220, 227, 230 y 236 con el reloj cada 6 horas, que se comparan con los de H047 con 1 hora (2,90, 2,92, 2,89 y 2,92 de promedio por semilla; la ganadora de H047 es 2,629): si el promedio de las cuatro baja de 2,6, el reloj de 6 horas sí cambia algo y lo medido de N de 185 a 200 y de 237 a 250 no se compara directo con H047. Cuenta como mejora una combinación con puntaje sobre 2,629 y 12 compras al año o más. Mirar el promedio por semilla por N, qué N quedan en pico (valor final sobre 8.000 USD) y cuáles en el bajo, el ancho de cada pico (uno o dos valores) y si se repite en los 36 arranques, la peor caída y las cuentas hundidas. Si la ganadora queda en 185 o en 250, la siguiente pasa ese borde; si los picos nuevos rinden como los de H047 (de 2,2 a 2,9), el puntaje de la familia es un techo de 2,9 y se pasa a otra palanca. La ejecución se corta a las 2 horas y lo que falte queda en pendientes.json.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'N de 185 a 200 y de 237 a 250 niveles, uno por uno, más 220, 227, 230 y 236 de control', 'inicial': 230, 'rango': (185, 250), 'opciones': list(range(185, 201)) + [220, 227, 230, 236] + list(range(237, 251))},
        'a': {'regla': 'Siempre 12 USD', 'inicial': 12.0, 'rango': (12.0, 12.0)},
        'factor_b': {'regla': 'Siempre 0,3', 'inicial': 0.3, 'rango': (0.3, 0.3)},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 3 OA (450 USD); después, el '
                                 'corte de 55 USD',
                        'inicial': 1000.0, 'rango': (55.0, 1000.0)},
        'delta_h': {'regla': 'Cada 6 horas, para poder cambiar de estado', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'd': {'regla': 'Desorden de los niveles y K: "j5k3" mueve cada nivel libre hasta 5 % del paso de la grilla, hacia arriba o abajo, con un sorteo fijo por semilla, y manda los niveles al tope del rango cuando hay 3 OA o más (K fijo); "j5k3a8u6000" es lo mismo con K de 3 mientras la cuenta esté bajo 6.000 USD y de 8 desde ahí. Con menos de K OA, niveles en la mitad de abajo del rango visto',
              'azar': True, 'semilla': 0, 'semillas': 36, 'opciones': FIJOS + DINAMICOS},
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
