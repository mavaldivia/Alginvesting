HIPOTESIS = {'id': 'H050',
 'activo': 'BTCUSD',
 'compara_con': 'H048',
 'cambio': 'Cuánto puede haber bajado el precio desde la última regeneración para que la regeneración por tiempo '
           '(cada 5 días) todavía se haga: 5, 7,5, 10, 12,5, 15 y 20 %, con 50 niveles, tramo que parte en el 70 % '
           'del precio, factor_B 0,09. Como en H049 se vio que la subida fija tiene dientes (1,75 % rinde 0,35 sobre '
           'sus vecinas), la subida se sortea entre 1,25 y 2 %, la meseta, en cada regeneración, así el resultado no '
           'depende de un solo umbral. Lo demás igual a H048 (pérdida máxima 350, A 3, nivel de riesgo 10, Δ de 5 '
           'días), con los mismos 30 desfases.',
 'mecanismo': 'La bajada permitida decide si, pasados 5 días desde la última regeneración, se vuelven a repartir los '
              'niveles. Digamos que se regeneró con el precio en 60.000: con 5 % solo se regenera por tiempo si el '
              'precio está sobre 57.000, con 10 % sobre 54.000 y con 20 % sobre 48.000; bajo ese precio se esperan '
              'los niveles anteriores, que quedaron arriba del precio, y no se compra hasta que el precio vuelva o '
              'suba. Con poca bajada se regenera menos en las caídas y más en las alzas. En H035 (35 niveles, tramo '
              'de 50 %) 5 % dio 1,296, 15 % 1,202 y nunca 0,950, y en H038 10 % dio 1,390 contra 0,744 de 7,5 % y '
              '0,582 de 2,5 %; esos resultados tenían dientes por el umbral fijo de subida. No se sabe si 10 % es un '
              'máximo o un diente.',
 'comprobacion': 'Puntaje por semilla de cada bajada y diferencia pareada (misma semilla, mismo sorteo de subida) '
                 'contra 10 %, la opción de H048, aquí con la subida sorteada. Mejora si pasa de 2 errores estándar. '
                 'Además compras, 2022, 2026 y peor caída. 6 opciones por 30 semillas, 180 corridas.',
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
                           'Se regenera antes de los 5 días si el precio subió entre 1,25 y 2 % desde la última '
                           'regeneración (la subida se sortea de nuevo en cada regeneración), y por tiempo (cada 5 '
                           'días) solo si no bajó más de 5, 7,5, 10, 12,5, 15 o 20 %. La semilla de cada corrida (0 '
                           'a 29) fija el desfase de la primera regeneración y el sorteo de la subida.',
                  'azar': True,
                  'semilla': 0,
                  'semillas': 30,
                  'opciones': ['baja50', 'baja75', 'baja100', 'baja125', 'baja150', 'baja200']}}}

import numpy as np
import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']

# Qué hace cada opción de `d`: los umbrales de regeneración (clave de UMBRALES), la parte de los niveles que va en el tramo,
# desde qué fracción del precio empieza el tramo, el peso mínimo en su extremo lejano y el exponente del peso (t ** exp).
OPCIONES = {
    'baja50': dict(u='sbaja50', parte=0.95, piso=0.7, base=0.1, exp=1.0),
    'baja75': dict(u='sbaja75', parte=0.95, piso=0.7, base=0.1, exp=1.0),
    'baja100': dict(u='sbaja100', parte=0.95, piso=0.7, base=0.1, exp=1.0),
    'baja125': dict(u='sbaja125', parte=0.95, piso=0.7, base=0.1, exp=1.0),
    'baja150': dict(u='sbaja150', parte=0.95, piso=0.7, base=0.1, exp=1.0),
    'baja200': dict(u='sbaja200', parte=0.95, piso=0.7, base=0.1, exp=1.0),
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
            'sbaja50': ((0.0125, 0.0200), (0.0500, 0.0500)),
            'sbaja75': ((0.0125, 0.0200), (0.0750, 0.0750)),
            'sbaja100': ((0.0125, 0.0200), (0.1000, 0.1000)),
            'sbaja125': ((0.0125, 0.0200), (0.1250, 0.1250)),
            'sbaja150': ((0.0125, 0.0200), (0.1500, 0.1500)),
            'sbaja200': ((0.0125, 0.0200), (0.2000, 0.2000)),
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
