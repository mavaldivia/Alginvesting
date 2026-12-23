HIPOTESIS = {'id': 'H048',
 'activo': 'BTCUSD',
 'compara_con': 'H038',
 'cambio': 'Vuelven los umbrales fijos de H038 (subida de 1,5 % y bajada permitida de 10 %) pero con lo aprendido '
           'desde entonces: tramo que parte en el 70 % del precio y 50 niveles, y con factor_B 0,09. Se prueba la '
           'subida de 1,25, 1,5 y 1,75 % para ver cuánto cambia el resultado al mover el umbral un poco. Lo demás '
           'igual a H046 (pérdida máxima 350, A 3, nivel de riesgo 10, Δ de 5 días), con los mismos 30 desfases.',
 'mecanismo': 'Con umbrales fijos la única diferencia entre semillas es el desfase de la primera regeneración, así '
              'que el resultado queda casi igual entre semillas y el puntaje v3, que castiga el desvío entre '
              'semillas, sube aunque el promedio no suba. En H039 sortear los umbrales bajó el promedio de 1,390 de '
              'H038 a 1,088 por semilla y subió el desvío de 0,03 a 0,26. Digamos que la subida de 1,5 % cae justo '
              'en un diente: el precio cruza 61.500 desde 60.600 y la regeneración ocurre una hora antes o después '
              'que con 1,75 %, y todos los niveles siguientes se corren con ella. Si los tres umbrales dan '
              'resultados parecidos, el resultado es robusto; si dan muy distinto, el de 1,5 % es en parte suerte, '
              'como en H033 (1, 1,5 y 2 % dieron 0,97, 1,20 y 0,89).',
 'comprobacion': 'Promedio por semilla, desvío entre semillas y puntaje v3 de cada subida, contra el mejor vigente '
                 'H038 (1,266 de puntaje, 11.093 USD, peor caída 68,2 %) y contra la versión con umbrales sorteados '
                 'de H046 (1,523 de puntaje por semilla, desvío 0,439, puntaje v3 -0,098). Si las tres subidas dan '
                 'un puntaje por semilla parecido (diferencia menor que 0,15), el umbral fijo de 1,5 % no es suerte '
                 'de la grilla. 3 opciones por 30 semillas, 90 corridas.',
 'nivel_riesgo': 10,
 'reglas': {'n': {'regla': 'Siempre 50', 'inicial': 50, 'rango': (50, 50)},
            'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
            'factor_b': {'regla': 'Siempre 0,09', 'inicial': 0.09, 'rango': (0.09, 0.09)},
            'perdida_max': {'regla': 'Siempre 350 USD', 'inicial': 350.0, 'rango': (350.0, 350.0)},
            'delta_h': {'regla': 'Cada 5 días si el precio no bajó más de lo permitido (o antes si subió); la '
                                 'primera vez se espera entre 1 hora y 5 días según el desfase. Se revisa cada hora',
                        'inicial': 120.0,
                        'rango': (1.0, 120.0)},
            'd': {'regla': '95 % de los niveles en un tramo que empieza en el 70 % del precio y llega al precio, con '
                           'más peso cerca del precio (t + 0,1); el resto pareja entre el mínimo y el máximo vistos. '
                           'Los umbrales no se sortean: se regenera antes de los 5 días si el precio subió 1,25, 1,5 '
                           'o 1,75 % desde la última regeneración, y por tiempo (cada 5 días) solo si no bajó más de '
                           '10 %. La semilla de cada corrida (0 a 29) fija solo el desfase de la primera '
                           'regeneración.',
                  'azar': True,
                  'semilla': 0,
                  'semillas': 30,
                  'opciones': ['sube125', 'sube150', 'sube175']}}}

import numpy as np
import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']

# Qué hace cada opción de `d`: los umbrales de regeneración (clave de UMBRALES), la parte de los niveles que va en el tramo,
# desde qué fracción del precio empieza el tramo, el peso mínimo en su extremo lejano y el exponente del peso (t ** exp).
OPCIONES = {
    'sube125': dict(u='fijo125', parte=0.95, piso=0.7, base=0.1, exp=1.0),
    'sube150': dict(u='fijo', parte=0.95, piso=0.7, base=0.1, exp=1.0),
    'sube175': dict(u='fijo175', parte=0.95, piso=0.7, base=0.1, exp=1.0),
}


def _tramo(precio, piso, base, exp):
    # t va de 0 (donde empieza el tramo) a 1 (el precio); `base` deja algo de peso en el extremo menos denso.
    desde = piso * precio

    def forma(p):
        t = np.clip((p - desde) / (precio - desde), 0.0, 1.0)
        return np.where((p >= desde) & (p <= precio), t ** exp + base, 0.0)
    return forma


# (mínimo y máximo de la subida que regenera antes, mínimo y máximo de la bajada con la que aún se regenera por tiempo)
UMBRALES = {'fijo': ((0.015, 0.015), (0.10, 0.10)), 'fijo125': ((0.0125, 0.0125), (0.10, 0.10)),
            'fijo175': ((0.0175, 0.0175), (0.10, 0.10)), 'sorteo_medio': ((0.01, 0.02), (0.075, 0.125)),
            'sorteo_ancho': ((0.01, 0.03), (0.05, 0.15))}
ESPERA = 120.0   # horas entre regeneraciones programadas (el Δ de 5 días)


class _Visto:
    """Cuándo y con qué precio se regeneró por última vez, y los umbrales sorteados para la próxima. El motor llama a la
    política una vez por hora; se borra cuando `e.ts` no avanza porque el mismo módulo corre otra combinación o semilla y
    no debe arrastrar lo de la anterior."""

    def __init__(self):
        self.reiniciar()

    def reiniciar(self):
        self.ts = None
        self.ultima = None
        self.precio = None
        self.espera = ESPERA
        self.n = 0          # regeneraciones hechas en esta corrida
        self.rng = None
        self.subida = None  # cuánto tiene que subir el precio para regenerar antes
        self.baja = None    # cuánto puede haber bajado para que la regeneración por tiempo se haga

    def ver(self, e):
        if self.ts is not None and e.ts <= self.ts:
            self.reiniciar()
        self.ts = e.ts

    def sortear(self, opcion, semilla):
        if self.rng is None:
            self.rng = np.random.default_rng(1000 + semilla)
        (s0, s1), (b0, b1) = UMBRALES[opcion]
        self.subida = float(self.rng.uniform(s0, s1))
        self.baja = float(self.rng.uniform(b0, b1))


_VISTO = _Visto()


def _niveles(e, p):
    o = OPCIONES[p.d]
    forma = niv.mezcla((o['parte'], _tramo(e.precio, o['piso'], o['base'], o['exp'])), (1.0 - o['parte'], niv.uniforme))
    return niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles


def politica(e, p):
    # El reloj toca cada hora y la política decide si regenera. La segunda regeneración es siempre a `fase` horas de la
    # primera (da el desfase de cada semilla); las siguientes, por tiempo (cada 5 días) solo si el precio no bajó más de
    # `baja` desde la última regeneración, o antes si subió `subida`. Los dos umbrales se sortean de nuevo en cada una.
    _VISTO.ver(e)
    if not e.actualiza or e.minimo is None:
        return None
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        _VISTO.ultima, _VISTO.precio = e.ts, e.precio
        _VISTO.espera = fase if fase >= 1 else ESPERA
        _VISTO.n = 1
        _VISTO.sortear(OPCIONES[p.d]['u'], p.semilla)
        return Ajuste(niveles=_niveles(e, p), delta_h=1.0)
    horas = (e.ts - _VISTO.ultima) / pd.Timedelta(hours=1)
    por_tiempo = horas >= _VISTO.espera and (_VISTO.n == 1 or e.precio > _VISTO.precio * (1.0 - _VISTO.baja))
    if por_tiempo or e.precio >= _VISTO.precio * (1.0 + _VISTO.subida):
        _VISTO.ultima, _VISTO.precio = e.ts, e.precio
        _VISTO.espera = ESPERA
        _VISTO.n += 1
        _VISTO.sortear(OPCIONES[p.d]['u'], p.semilla)
        return Ajuste(niveles=_niveles(e, p), delta_h=1.0)
    return None
