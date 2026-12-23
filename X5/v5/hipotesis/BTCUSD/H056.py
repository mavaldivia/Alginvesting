HIPOTESIS = {'id': 'H056',
 'activo': 'BTCUSD',
 'compara_con': 'H055',
 'cambio': 'Con nivel de riesgo 14 y subida fija de 1,6 y 1,75 %, muchos más niveles: 90, 120 y 160, con 10 semillas '
           'por combinación en lugar de 30 (con subida fija el desvío entre semillas es de 0,01 a 0,10, así que 10 '
           'alcanzan para ver la diferencia entre opciones y la corrida es tres veces más corta). En H055 subir de '
           '50 a 70 niveles siguió dando más (2,411 a 3,114 con 1,75 %) y 70 era el borde de lo probado. Lo demás '
           'igual a H055 (tramo que parte en el 70 % del precio, factor_B 0,09, pérdida máxima 350, A 3, Δ de 5 '
           'días, bajada permitida de 10 %).',
 'mecanismo': 'Digamos 60.000 USD de precio y el tramo de 42.000 a 60.000: con 70 niveles cae uno cada 257 USD, con '
              '120 cada 150 y con 160 cada 112. Más niveles compran más veces en cada vaivén, hasta que el cupo de '
              'OA (33 OA con 12.000 USD de cuenta y nivel 14, y más cuando la cuenta crece) se llena y los niveles '
              'de más no se usan, o hasta que el costo de spread de tantas compras se come lo ganado; en H046 con '
              'nivel 10, 70 niveles ya cayeron bajo 50. No se sabe si el máximo está pasado 70 o si el cupo ya lo '
              'frena.',
 'comprobacion': 'Puntaje por semilla, desvío y puntaje v3 de cada combinación, contra la de 70 niveles de H055 (1,6 '
                 '%: 2,764; 1,75 %: 3,114; v3 2,493 y 3,016; 19.850 USD; peor caída 79,2 %; 51 OA a la vez). Como '
                 'las semillas son 10 y no 30, los desfases no coinciden con los de H055 y no hay diferencia '
                 'pareada; se compara el promedio, que con desvío de 0,03 tiene error estándar de 0,01. Además '
                 'compras, OA a la vez, spread estimado y 2026. 6 combinaciones por 10 semillas, 60 corridas.',
 'nivel_riesgo': 14,
 'reglas': {'n': {'regla': 'N de 90, 120 o 160', 'inicial': 120, 'rango': (90, 160), 'opciones': [90, 120, 160]},
            'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
            'factor_b': {'regla': 'Siempre 0,09', 'inicial': 0.09, 'rango': (0.09, 0.09)},
            'perdida_max': {'regla': 'Siempre 350 USD', 'inicial': 350.0, 'rango': (350.0, 350.0)},
            'delta_h': {'regla': 'Cada 5 días si el precio no bajó más de lo permitido (o antes si subió); la '
                                 'primera vez se espera entre 1 hora y 5 días según el desfase. Se revisa cada hora',
                        'inicial': 120.0,
                        'rango': (1.0, 120.0)},
            'd': {'regla': '95 % de los niveles en un tramo que empieza en el 70 % del precio y llega al precio, con '
                           'más peso cerca del precio (t + 0,1); el resto pareja entre el mínimo y el máximo vistos. '
                           'Se regenera antes de los 5 días si el precio subió 1,6 o 1,75 % desde la última '
                           'regeneración, y por tiempo (cada 5 días) solo si no bajó más de 10 %. La semilla de cada '
                           'corrida (0 a 9) fija solo el desfase de la primera regeneración.',
                  'azar': True,
                  'semilla': 0,
                  'semillas': 10,
                  'opciones': ['sube160', 'sube175']}}}

import numpy as np
import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']

# Qué hace cada opción de `d`: los umbrales de regeneración (clave de UMBRALES), la parte de los niveles que va en el tramo,
# desde qué fracción del precio empieza el tramo, el peso mínimo en su extremo lejano y el exponente del peso (t ** exp).
OPCIONES = {
    'sube160': dict(u='fsube160', parte=0.95, piso=0.7, base=0.1, exp=1.0),
    'sube175': dict(u='fsube175', parte=0.95, piso=0.7, base=0.1, exp=1.0),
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
            'fsube160': ((0.0160, 0.0160), (0.10, 0.10)),
            'fsube175': ((0.0175, 0.0175), (0.10, 0.10)),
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
