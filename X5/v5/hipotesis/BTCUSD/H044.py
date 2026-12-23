HIPOTESIS = {'id': 'H044',
 'activo': 'BTCUSD',
 'compara_con': 'H043',
 'cambio': 'Dónde empieza el tramo donde van el 95 % de los niveles: en el 80, 90 o 95 % del precio. En H043 el '
           'tramo que parte en 60 y en 70 % le ganó al de 50 % (1,360 y 1,368 contra 1,148 de puntaje por semilla) y '
           '70 % era el borde de lo probado. Lo demás igual a H043 (factor_B 0,09, 35 niveles, pérdida máxima 350, A '
           '3, nivel de riesgo 10, Δ de 5 días, umbrales sorteados), con los mismos 30 desfases y sorteos.',
 'mecanismo': 'Con piso más alto los niveles quedan más juntos cerca del precio y se compra más veces en cada vaivén '
              'chico. Digamos precio 60.000 y 35 niveles: con piso 70 % el tramo va de 42.000 a 60.000 y cae un '
              'nivel cada 540 USD más o menos; con piso 90 % va de 54.000 a 60.000 y cae uno cada 180; con piso 95 % '
              'va de 57.000 a 60.000 y cae uno cada 90, casi tocándose entre sí. En H043 pasar de 50 a 70 % subió '
              'las compras de 3.400 a 4.500 y sumó en 2024 y 2025, pero 2026 bajó de -824 a -1.843. Lo que no se '
              'sabe es si más arriba de 70 % lo que se gana en alzas se pierde en caídas, o si el cupo de OA se '
              'llena y corta la ganancia antes. En una caída profunda estas opciones quedan sin niveles bajo el 80 % '
              'del precio, solo con el 5 % pareja.',
 'comprobacion': 'Misma semilla (mismos desfases y sorteos), diferencia pareada contra 70 % de H043 (1,368 de '
                 'puntaje por semilla, desvío 0,353, 4.521 compras, 25,2 OA a la vez, 67,2 % de peor caída, 10.958 '
                 'USD) y contra 60 % (1,360). Si ninguna pasa de 2 errores estándar sobre 70 %, el tope está en 70 % '
                 'o antes; si alguna pasa, el borde está más arriba. Además compras, OA a la vez y el 2026. 3 '
                 'opciones por 30 semillas, 90 corridas.',
 'nivel_riesgo': 10,
 'reglas': {'n': {'regla': 'Siempre 35', 'inicial': 35, 'rango': (35, 35)},
            'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
            'factor_b': {'regla': 'Siempre 0,09', 'inicial': 0.09, 'rango': (0.09, 0.09)},
            'perdida_max': {'regla': 'Siempre 350 USD', 'inicial': 350.0, 'rango': (350.0, 350.0)},
            'delta_h': {'regla': 'Cada 5 días si el precio no bajó más de lo permitido (o antes si subió); la '
                                 'primera vez se espera entre 1 hora y 5 días según el desfase. Se revisa cada hora',
                        'inicial': 120.0,
                        'rango': (1.0, 120.0)},
            'd': {'regla': '95 % de los niveles en un tramo que empieza en el 80, 90 o 95 % del precio y llega al '
                           'precio, con más peso cerca del precio (t + 0,1); el resto pareja entre el mínimo y el '
                           'máximo vistos. En cada regeneración se sortean cuánto tiene que subir el precio para '
                           'regenerar antes (1 a 2 %) y cuánto puede haber bajado para que la regeneración por '
                           'tiempo se haga (7,5 a 12,5 %). La semilla de cada corrida (0 a 29) fija el desfase de la '
                           'primera regeneración y el sorteo.',
                  'azar': True,
                  'semilla': 0,
                  'semillas': 30,
                  'opciones': ['piso80', 'piso90', 'piso95']}}}

import numpy as np
import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']

# Qué hace cada opción de `d`: los umbrales de regeneración (clave de UMBRALES), la parte de los niveles que va en el tramo,
# desde qué fracción del precio empieza el tramo, el peso mínimo en su extremo lejano y el exponente del peso (t ** exp).
OPCIONES = {
    'piso80': dict(u='sorteo_medio', parte=0.95, piso=0.8, base=0.1, exp=1.0),
    'piso90': dict(u='sorteo_medio', parte=0.95, piso=0.9, base=0.1, exp=1.0),
    'piso95': dict(u='sorteo_medio', parte=0.95, piso=0.95, base=0.1, exp=1.0),
}


def _tramo(precio, piso, base, exp):
    # t va de 0 (donde empieza el tramo) a 1 (el precio); `base` deja algo de peso en el extremo menos denso.
    desde = piso * precio

    def forma(p):
        t = np.clip((p - desde) / (precio - desde), 0.0, 1.0)
        return np.where((p >= desde) & (p <= precio), t ** exp + base, 0.0)
    return forma


# (mínimo y máximo de la subida que regenera antes, mínimo y máximo de la bajada con la que aún se regenera por tiempo)
UMBRALES = {'fijo': ((0.015, 0.015), (0.10, 0.10)), 'sorteo_medio': ((0.01, 0.02), (0.075, 0.125)),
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
