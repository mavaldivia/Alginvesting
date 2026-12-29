HIPOTESIS = {
    'id': 'H040',
    'activo': 'ETHUSD',
    'compara_con': 'H038',
    'cambio': 'Los niveles de abajo se reparten al azar entre el mínimo y la mitad del rango visto, en vez de en grilla regular, con N en 100, 140, 180, 220 y 250 niveles, factor_B de 0,3, A de 12 USD y corte de 55 USD de H037 (K de 3, plazo de 12 horas). Cada combinación corre 100 semillas (5 combinaciones, 500 corridas): la semilla fija el reparto al azar y su resto de dividir por 20 fija cuándo parte la política (de 0 a 19 días), como los 20 arranques de H037. Lo demás igual a H037: hasta 3 OA en las primeras 12 horas de exposición, regeneración cada hora y nivel de riesgo 0.',
    'mecanismo': 'En H037 y H038 el puntaje de N no fue una curva: 0,46 con 100, 0,52 con 140, 1,45 con 180, 0,63 con 200, 0,51 con 210, 1,64 con 220, 1,17 con 230, 0,56 con 240, 0,67 con 260 y 0,50 con 300. Los 20 arranques de esos tests solo cambian cuándo parte la política, no la grilla de niveles, y la grilla regular con N niveles es una sola por cada N: el desvío entre semillas era de 0,01 a 0,03 y el salto entre dos N vecinas de 1,1. Una hipótesis es que cada N cae bien o mal según cómo quedan los niveles frente a los precios de ETH (los máximos y mínimos de meses pasados), y que eso es suerte de la grilla. Si es así, con 100 repartos al azar por cada N el puntaje promedio debería quedar parejo entre N y bajo lo que dieron 180 y 220 con la grilla regular, y el desvío entre semillas sería grande. Si en cambio 220 sigue ganando con azar, N de 220 tiene algo real. No se sabe cuál de las dos es. Antes de formular esta hipótesis se miró en una semilla por celda (valor final y peor caída): N de 100 con la semilla 0 5.195 USD y 36,4 %; N de 140 con la 0 3.797 y 58,9 %; N de 180 con la 0 y la 1 5.147 y 34,6 %, y 5.863 y 30,7 %; N de 220 con la 0, la 1 y la 2 6.281 y 36,6 %, 3.409 y 47,3 %, y 4.865 y 37,5 %; N de 250 con la 3 6.571 y 64,8 %. Con la grilla regular N de 180 y 220 dieron 7.873 y 8.766 USD con caída de 17 % (promedio de 20 arranques). Con una semilla cada número es un indicio y no una medida: con azar el valor final queda bajo el de la grilla regular y la caída sube a 31 a 65 %, y entre dos semillas del mismo N el valor cambia hasta unos 2.900 USD (N de 220: de 3.409 a 6.281), sin que se sepa si por el reparto o por cuándo parte la política. Con el azar el error estándar mide la suerte de la grilla, así que el puntaje de esta hipótesis se parece más a lo que se puede esperar fuera de la muestra que el de H037.',
    'comprobacion': 'El control son H037 y H038 (grilla regular): 0,464, 0,520, 1,454 y 1,639 por semilla para N de 100, 140, 180 y 220, y 0,556 y 0,665 para N de 240 y 260; N de 250 no se probó con grilla regular. Cuenta como mejora una combinación con puntaje sobre 1,509 (H035, la mejor de ETHUSD) y 12 compras al año o más; se espera que ninguna lo haga. Mirar para cada N el promedio por semilla con su desvío y su error estándar, el mejor y el peor valor final, la peor caída y el resultado de 2022 y de 2026. Si el promedio por N queda parejo entre 100 y 250 y bajo 1,45, la grilla regular de 180 y 220 era suerte de la grilla y el puntaje de H035 sobreestima lo que se puede esperar; si 180 o 220 sigue sobre 1 con azar, tienen algo real. Si la ganadora cae en N de 100 o de 250, bordes, sigue otra hipótesis.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'N de 100, 140, 180, 220 o 250 niveles', 'inicial': 100, 'rango': (2, 250),
              'opciones': [100, 140, 180, 220, 250]},
        'a': {'regla': 'Siempre 12 USD', 'inicial': 12.0, 'rango': (12.0, 12.0)},
        'factor_b': {'regla': 'Siempre 0,3', 'inicial': 0.3, 'rango': (0.3, 0.3)},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 3 OA (450 USD); después, el '
                                 'corte de 55 USD',
                        'inicial': 1000.0, 'rango': (55.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Con menos de 3 OA, niveles al azar en la mitad de abajo del rango visto (la semilla fija el reparto); con '
                       '3 OA, al tope del rango. El resto de dividir la semilla de cada corrida (0 a 99) por 20 fija cuándo parte la '
                       'política (1 día por resto, de 0 a 19 días)',
              'azar': True, 'semilla': 0, 'semillas': 100},
    },
}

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


def _tramo_normal(e, p):
    hasta = e.minimo + 0.5 * (e.maximo - e.minimo)
    return niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(e.minimo, hasta), modo='azar', semilla=p.semilla,
                       oa=e.niveles_oa).niveles


def politica(e, p):
    _ver(e)
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente. Hasta el arranque de la
    # semilla tampoco se entregan niveles, así que no hay compras.
    if not e.actualiza or e.minimo is None or e.ts < _visto['inicio'] + (p.semilla % 20) * DESFASE:
        return None
    if e.n_oa < K:
        niveles = _tramo_normal(e, p)
    else:
        # Con K OA los niveles van al tope del rango (360 ticks bajo el máximo): ahí casi nunca llega el precio.
        desde = max(e.minimo, e.maximo - 2 * p.n * niv.TICK)
        niveles = niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(desde, e.maximo), oa=e.niveles_oa).niveles
    viejo = _visto['expuesta_desde'] is not None and e.ts - _visto['expuesta_desde'] >= PLAZO
    return Ajuste(niveles=niveles, perdida_max=CORTE if viejo else PM_CUPO)
