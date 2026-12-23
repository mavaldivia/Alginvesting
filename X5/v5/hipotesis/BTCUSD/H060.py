HIPOTESIS = {'id': 'H060',
 'activo': 'BTCUSD',
 'compara_con': 'H058',
 'cambio': 'A de 3, 4 y 6 USD, con factor_B 0,09 (B queda en 0,27, 0,36 y 0,54 USD), 70 niveles, nivel de riesgo 14 '
           'y la subida sorteada entre 1,25 y 2 %. A se usa dos veces: es la distancia mínima bajo el precio a la '
           'que se deja una OE y es la ganancia que activa el trailing stop. En H013 (40 niveles, sin regla de '
           'subida) A más bajo era mejor y 3 era el borde permitido; con la regla de subida y 70 niveles no se ha '
           'vuelto a medir. Lo demás igual a H058 (pérdida máxima 350, Δ de 5 días, bajada permitida de 10 %), con '
           'los mismos 30 desfases y sorteos.',
 'mecanismo': 'Con 0,01 BTC por posición, 3 USD de A son 300 USD de precio. Digamos precio 60.000: con A de 3 USD un '
              'nivel a menos de 300 USD bajo el precio no se deja como OE, y una OA activa su trailing cuando gana '
              '300 USD de precio y cierra si retrocede 27 (B de 0,27). Con A de 6 USD el primer nivel con OE queda '
              '600 USD bajo el precio, el trailing se activa a los 600 y cierra 54 abajo. A más alto compra más '
              'lejos del precio y deja correr más cada ganancia, pero con 70 niveles hay menos compras por vaivén y '
              'las OA quedan abiertas más tiempo con el cupo ocupado. No se sabe cuál pesa más.',
 'comprobacion': 'Misma semilla (mismos desfases y sorteos), diferencia pareada contra A 3 de H058 con 70 niveles '
                 '(2,339 de puntaje por semilla, desvío 0,459, 16.308 USD, 7.946 compras, 46 OA a la vez, peor caída '
                 '79,7 %). Mejora si pasa de 2 errores estándar y la peor caída no pasa de 85 %. Además compras y OA '
                 'a la vez. 3 opciones por 30 semillas, 90 corridas.',
 'nivel_riesgo': 14,
 'reglas': {'n': {'regla': 'Siempre 70', 'inicial': 70, 'rango': (70, 70)},
            'a': {'regla': 'A de 3, 4 o 6 USD', 'inicial': 4.0, 'rango': (3.0, 6.0), 'opciones': [3.0, 4.0, 6.0]},
            'factor_b': {'regla': 'Siempre 0,09', 'inicial': 0.09, 'rango': (0.09, 0.09)},
            'perdida_max': {'regla': 'Siempre 350 USD', 'inicial': 350.0, 'rango': (350.0, 350.0)},
            'delta_h': {'regla': 'Cada 5 días si el precio no bajó más de lo permitido (o antes si subió); la '
                                 'primera vez se espera entre 1 hora y 5 días según el desfase. Se revisa cada hora',
                        'inicial': 120.0,
                        'rango': (1.0, 120.0)},
            'd': {'regla': '95 % de los niveles en un tramo que empieza en el 70 % del precio y llega al precio, con '
                           'más peso cerca del precio (t + 0,1); el resto pareja entre el mínimo y el máximo vistos. '
                           'Se regenera antes de los 5 días si el precio subió entre 1,25 y 2 % desde la última '
                           'regeneración (la subida se sortea de nuevo en cada regeneración), y por tiempo (cada 5 '
                           'días) solo si no bajó más de 10 %. La semilla de cada corrida (0 a 29) fija el desfase '
                           'de la primera regeneración y el sorteo de la subida.',
                  'azar': True,
                  'semilla': 0,
                  'semillas': 30,
                  'opciones': ['meseta']}}}

import numpy as np
import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']

# Qué hace cada opción de `d`: los umbrales de regeneración (clave de UMBRALES), la parte de los niveles que va en el tramo,
# desde qué fracción del precio empieza el tramo, el peso mínimo en su extremo lejano y el exponente del peso (t ** exp).
OPCIONES = {
    'meseta': dict(u='sbaja100', parte=0.95, piso=0.7, base=0.1, exp=1.0),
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
