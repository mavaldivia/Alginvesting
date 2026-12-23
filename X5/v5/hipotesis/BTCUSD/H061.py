HIPOTESIS = {'id': 'H061',
 'activo': 'BTCUSD',
 'compara_con': 'H058',
 'cambio': 'Reducir los niveles de 70 a 15 mientras la cuenta esté 30, 50 o 65 % o más bajo su máximo (la caída '
           'desde el máximo de la cuenta se llama drawdown), con nivel de riesgo 14 y la subida sorteada entre 1,25 '
           'y 2 %. Los 70 niveles vuelven cuando la cuenta sube sobre ese umbral y se regenera. No se ha probado '
           'nada con el drawdown de la cuenta; en H029 un filtro de tendencia del precio (menos niveles bajo su '
           'media) empeoró mucho. Lo demás igual a H058 (factor_B 0,09, pérdida máxima 350, A 3, Δ de 5 días, bajada '
           'permitida de 10 %), con los mismos 30 desfases y sorteos.',
 'mecanismo': 'La peor caída de 80 % sale en buena parte de 2022: la cuenta pierde unos 2.280 de sus 3.000 USD ese '
              'año y las posiciones compradas en la bajada siguen abiertas mientras el cupo se llena. Digamos cuenta '
              'que pasó de 3.000 a 1.500 USD (drawdown de 50 %) con el precio en 60.000 y cayendo: con 70 niveles '
              'cae uno cada 270 USD de precio, con 15 cada 1.200 USD, así que en el siguiente tramo de caída se '
              'abren menos posiciones nuevas y la pérdida crece menos. El costo es que al rebotar hay menos niveles '
              'y se compra menos mientras la cuenta no se recupere. En H029 menos niveles bajo la tendencia '
              'perdieron mucho; aquí el filtro es la cuenta y no el precio, y no se sabe si importa.',
 'comprobacion': 'Misma semilla (mismos desfases y sorteos), diferencia pareada contra H058 con 70 niveles (2,339 de '
                 'puntaje por semilla, desvío 0,459, 16.308 USD, peor caída 79,7 %, 2022 en -2.278, 2026 en -3.008). '
                 'Mejora si pasa de 2 errores estándar. Además peor caída, 2022, 2026, OA a la vez y compras. 3 '
                 'opciones por 30 semillas, 90 corridas.',
 'nivel_riesgo': 14,
 'reglas': {'n': {'regla': 'Siempre 70; 15 mientras la cuenta esté bajo su máximo por el umbral de la opción', 'inicial': 70, 'rango': (15, 70)},
            'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
            'factor_b': {'regla': 'Siempre 0,09', 'inicial': 0.09, 'rango': (0.09, 0.09)},
            'perdida_max': {'regla': 'Siempre 350 USD', 'inicial': 350.0, 'rango': (350.0, 350.0)},
            'delta_h': {'regla': 'Cada 5 días si el precio no bajó más de lo permitido (o antes si subió); la '
                                 'primera vez se espera entre 1 hora y 5 días según el desfase. Se revisa cada hora',
                        'inicial': 120.0,
                        'rango': (1.0, 120.0)},
            'd': {'regla': '95 % de los niveles en un tramo que empieza en el 70 % del precio y llega al precio, con '
                           'más peso cerca del precio (t + 0,1); el resto pareja entre el mínimo y el máximo vistos. '
                           'Cuando la cuenta está bajo su máximo en 30, 50 o 65 % o más (según la opción), cada '
                           'regeneración reparte solo 15 niveles en lugar de 70; si no, 70. Se regenera antes de los '
                           '5 días si el precio subió entre 1,25 y 2 % desde la última regeneración (la subida se '
                           'sortea de nuevo en cada regeneración), y por tiempo (cada 5 días) solo si no bajó más de '
                           '10 %. La semilla de cada corrida (0 a 29) fija el desfase de la primera regeneración y '
                           'el sorteo de la subida.',
                  'azar': True,
                  'semilla': 0,
                  'semillas': 30,
                  'opciones': ['dd30', 'dd50', 'dd65']}}}

import numpy as np
import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']

# Qué hace cada opción de `d`: los umbrales de regeneración (clave de UMBRALES), la parte de los niveles que va en el tramo,
# desde qué fracción del precio empieza el tramo, el peso mínimo en su extremo lejano y el exponente del peso (t ** exp).
OPCIONES = {
    'dd30': dict(u='sbaja100', parte=0.95, piso=0.7, base=0.1, exp=1.0, dd=0.3, n_dd=15),
    'dd50': dict(u='sbaja100', parte=0.95, piso=0.7, base=0.1, exp=1.0, dd=0.5, n_dd=15),
    'dd65': dict(u='sbaja100', parte=0.95, piso=0.7, base=0.1, exp=1.0, dd=0.65, n_dd=15),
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
            'sbaja100': ((0.0125, 0.0200), (0.10, 0.10)),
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
    n = p.n if e.drawdown < o['dd'] else o['n_dd']
    return niv.generar(n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles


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
