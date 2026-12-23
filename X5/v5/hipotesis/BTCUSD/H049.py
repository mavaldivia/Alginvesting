HIPOTESIS = {'id': 'H049',
 'activo': 'BTCUSD',
 'compara_con': 'H048',
 'cambio': 'La subida que dispara la regeneración anticipada: 1, 1,4, 1,6, 1,9, 2 y 2,5 %, con 50 niveles, tramo que '
           'parte en el 70 % del precio, factor_B 0,09 y bajada permitida de 10 %. H048 dio 1,937, 1,814 y 2,199 de '
           'puntaje por semilla con 1,25, 1,5 y 1,75 %; aquí se prueban los puntos que faltan alrededor y más allá. '
           'Lo demás igual a H048 (pérdida máxima 350, A 3, nivel de riesgo 10, Δ de 5 días), con los mismos 30 '
           'desfases.',
 'mecanismo': 'La subida decide cada cuánto se corren los niveles hacia arriba en una alza. Digamos precio 60.000: '
              'con 1 % se regenera al llegar a 60.600, con 2 % a 61.200 y con 2,5 % a 61.500; entre una regeneración '
              'y la siguiente los niveles de abajo se quedan donde estaban y las OA que ya compraron siguen con su '
              'trailing stop. Con 1,25 a 1,75 % el resultado cambió 0,39 por semilla, y con 1 y 2 % en H033 (35 '
              'niveles, tramo de 50 %) el resultado cayó. Lo que no se sabe es si el 1,75 % de H048 es un diente (el '
              'precio cruza el umbral justo cuando conviene) o si hay una meseta de 1,5 a 2 %.',
 'comprobacion': 'Puntaje por semilla de cada subida y diferencia pareada (misma semilla) contra 1,75 % de H048 '
                 '(2,199, desvío 0,024, 14.909 USD, 6.321 compras, 2026 en -1.745). Si 1,6, 1,9 y 2 % quedan a menos '
                 'de 0,2 de 1,75 % hay meseta; si caen más de 0,5 es un diente. Además puntaje v3, peor caída y '
                 '2026. 6 opciones por 30 semillas, 180 corridas.',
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
                           'Se regenera antes de los 5 días si el precio subió 1, 1,4, 1,6, 1,9, 2 o 2,5 % desde la '
                           'última regeneración, y por tiempo (cada 5 días) solo si no bajó más de 10 %. La semilla '
                           'de cada corrida (0 a 29) fija solo el desfase de la primera regeneración.',
                  'azar': True,
                  'semilla': 0,
                  'semillas': 30,
                  'opciones': ['sube100', 'sube140', 'sube160', 'sube190', 'sube200', 'sube250']}}}

import numpy as np
import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']

# Qué hace cada opción de `d`: los umbrales de regeneración (clave de UMBRALES), la parte de los niveles que va en el tramo,
# desde qué fracción del precio empieza el tramo, el peso mínimo en su extremo lejano y el exponente del peso (t ** exp).
OPCIONES = {
    'sube100': dict(u='fsube100', parte=0.95, piso=0.7, base=0.1, exp=1.0),
    'sube140': dict(u='fsube140', parte=0.95, piso=0.7, base=0.1, exp=1.0),
    'sube160': dict(u='fsube160', parte=0.95, piso=0.7, base=0.1, exp=1.0),
    'sube190': dict(u='fsube190', parte=0.95, piso=0.7, base=0.1, exp=1.0),
    'sube200': dict(u='fsube200', parte=0.95, piso=0.7, base=0.1, exp=1.0),
    'sube250': dict(u='fsube250', parte=0.95, piso=0.7, base=0.1, exp=1.0),
}


def _tramo(precio, piso, base, exp):
    # t va de 0 (donde empieza el tramo) a 1 (el precio); `base` deja algo de peso en el extremo menos denso.
    desde = piso * precio

    def forma(p):
        t = np.clip((p - desde) / (precio - desde), 0.0, 1.0)
        return np.where((p >= desde) & (p <= precio), t ** exp + base, 0.0)
    return forma


# (mínimo y máximo de la subida que regenera antes, mínimo y máximo de la bajada con la que aún se regenera por tiempo)
UMBRALES = {'fijo': ((0.015, 0.015), (0.10, 0.10)),
            'fsube100': ((0.0100, 0.0100), (0.10, 0.10)),
            'fsube140': ((0.0140, 0.0140), (0.10, 0.10)),
            'fsube160': ((0.0160, 0.0160), (0.10, 0.10)),
            'fsube190': ((0.0190, 0.0190), (0.10, 0.10)),
            'fsube200': ((0.0200, 0.0200), (0.10, 0.10)),
            'fsube250': ((0.0250, 0.0250), (0.10, 0.10)),
            'sorteo_medio': ((0.01, 0.02), (0.075, 0.125)),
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
