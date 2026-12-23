HIPOTESIS = {'id': 'H057',
 'activo': 'BTCUSD',
 'compara_con': 'H055',
 'cambio': 'Dónde empieza el tramo (60, 70 y 80 % del precio) con 70 niveles, nivel de riesgo 14 y subida fija de '
           '1,6 y 1,75 % (6 combinaciones, 10 semillas cada una). El 70 % de piso se eligió con 35 niveles y nivel '
           '10 (H043 y H044: 60, 70 y 80 % no se distinguían). Con 70 niveles y nivel 14 el tramo angosto reparte '
           'más niveles en menos precio. Lo demás igual a H055 (factor_B 0,09, pérdida máxima 350, A 3, Δ de 5 días, '
           'bajada permitida de 10 %).',
 'mecanismo': 'Digamos 60.000 USD de precio y 70 niveles, 66 en el tramo: con piso 60 % el tramo va de 36.000 a '
              '60.000 y cae un nivel cada 364 USD; con piso 70 % cada 273; con piso 80 % cada 182. Con piso alto los '
              'niveles se juntan arriba y compran más veces en cada vaivén, pero si el precio cae más de 20 % quedan '
              'sin niveles debajo. Con N 70 y nivel 14 las OA a la vez llegan a 51, y el 2026 es el año que más '
              'pierde con más niveles. No se sabe si un piso más bajo, que reparte los 70 niveles en un rango más '
              'ancho, baja el tamaño de la pérdida de 2026 sin gastar lo ganado en 2024 y 2025.',
 'comprobacion': 'Puntaje por semilla, desvío y puntaje v3 de cada combinación (10 semillas; la opción de piso 70 % '
                 'con 1,6 y 1,75 % repite H055 con otras semillas y sirve de referencia: 2,764 y 3,114). Mejora si '
                 'pasa de 0,2 sobre la de piso 70 % con la misma subida y la peor caída queda bajo 82 %. Además '
                 'compras, OA a la vez y 2026. 6 combinaciones por 10 semillas, 60 corridas.',
 'nivel_riesgo': 14,
 'reglas': {'n': {'regla': 'Siempre 70', 'inicial': 70, 'rango': (70, 70)},
            'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
            'factor_b': {'regla': 'Siempre 0,09', 'inicial': 0.09, 'rango': (0.09, 0.09)},
            'perdida_max': {'regla': 'Siempre 350 USD', 'inicial': 350.0, 'rango': (350.0, 350.0)},
            'delta_h': {'regla': 'Cada 5 días si el precio no bajó más de lo permitido (o antes si subió); la '
                                 'primera vez se espera entre 1 hora y 5 días según el desfase. Se revisa cada hora',
                        'inicial': 120.0,
                        'rango': (1.0, 120.0)},
            'd': {'regla': '95 % de los niveles en un tramo que empieza en el 60, 70 u 80 % del precio y llega al '
                           'precio, con más peso cerca del precio (t + 0,1); el resto pareja entre el mínimo y el '
                           'máximo vistos. Se regenera antes de los 5 días si el precio subió 1,6 o 1,75 % desde la '
                           'última regeneración, y por tiempo (cada 5 días) solo si no bajó más de 10 %. La semilla '
                           'de cada corrida (0 a 9) fija solo el desfase de la primera regeneración.',
                  'azar': True,
                  'semilla': 0,
                  'semillas': 10,
                  'opciones': ['p60s160', 'p60s175', 'p70s160', 'p70s175', 'p80s160', 'p80s175']}}}

import numpy as np
import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']

# Qué hace cada opción de `d`: los umbrales de regeneración (clave de UMBRALES), la parte de los niveles que va en el tramo,
# desde qué fracción del precio empieza el tramo, el peso mínimo en su extremo lejano y el exponente del peso (t ** exp).
OPCIONES = {
    'p60s160': dict(u='f160', parte=0.95, piso=0.6, base=0.1, exp=1.0),
    'p60s175': dict(u='f175', parte=0.95, piso=0.6, base=0.1, exp=1.0),
    'p70s160': dict(u='f160', parte=0.95, piso=0.7, base=0.1, exp=1.0),
    'p70s175': dict(u='f175', parte=0.95, piso=0.7, base=0.1, exp=1.0),
    'p80s160': dict(u='f160', parte=0.95, piso=0.8, base=0.1, exp=1.0),
    'p80s175': dict(u='f175', parte=0.95, piso=0.8, base=0.1, exp=1.0),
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
            'f160': ((0.0160, 0.0160), (0.10, 0.10)),
            'f175': ((0.0175, 0.0175), (0.10, 0.10)),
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
