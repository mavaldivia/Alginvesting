HIPOTESIS = {'id': 'H051',
 'activo': 'BTCUSD',
 'compara_con': 'H050',
 'cambio': 'El tiempo Δ entre regeneraciones programadas: 24 horas, 2, 3, 5, 10 y 20 días, con 50 niveles, tramo que '
           'parte en el 70 % del precio, factor_B 0,09, subida sorteada entre 1,25 y 2 % y bajada permitida de 10 %. '
           'Antes de la regeneración por subida, bajar Δ de 3 días a 24 horas empeoraba (H030), y entre 3 y 10 días '
           'no se distinguía (H028). Lo demás igual a H050 (pérdida máxima 350, A 3, nivel de riesgo 10), con los '
           'mismos 30 desfases (entre 0 y Δ).',
 'mecanismo': 'Ahora la regeneración por subida mueve los niveles en las alzas y el tiempo solo actúa cuando el '
              'precio está plano o baja poco. Digamos que el precio vuelve a lo mismo después de 4 días sin subir '
              '1,25 %: con Δ de 3 días se regenera una vez y con Δ de 5 días todavía no, y con Δ de 20 días recién a '
              'las tres semanas y media, con el precio ya muy lejos de los niveles. Un Δ corto acerca los niveles al '
              'precio y compra más, pero cada regeneración deja las OA sin sus niveles de apoyo, y en H030 24 horas '
              'perdía 0,11 por semilla; un Δ largo deja de regenerar en los tiempos planos. No se sabe si ahora que '
              'existe la regla de subida el tiempo importa más o menos.',
 'comprobacion': 'Misma semilla (los desfases se escalan con Δ: la semilla k parte a k·Δ/30 horas, así que las '
                 'semillas no quedan alineadas en el tiempo entre opciones; solo se compara el promedio por semilla '
                 'y el desvío, no la diferencia pareada). Referencia: 5 días de H050 (1,677 de puntaje por semilla, '
                 'desvío 0,328, 12.567 USD, v3 0,467). Se considera mejora si pasa de 2 errores estándar del '
                 'promedio de las 30 semillas (cerca de 0,12). Además compras, 2022 y 2026. 6 opciones por 30 '
                 'semillas, 180 corridas.',
 'nivel_riesgo': 10,
 'reglas': {'n': {'regla': 'Siempre 50', 'inicial': 50, 'rango': (50, 50)},
            'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
            'factor_b': {'regla': 'Siempre 0,09', 'inicial': 0.09, 'rango': (0.09, 0.09)},
            'perdida_max': {'regla': 'Siempre 350 USD', 'inicial': 350.0, 'rango': (350.0, 350.0)},
            'delta_h': {'regla': 'Cada Δ de 24 horas, 2, 3, 5, 10 o 20 días si el precio no bajó más de 10 % (o '
                                 'antes si subió); la primera vez se espera entre 1 hora y Δ según el desfase. Se '
                                 'revisa cada hora',
                        'inicial': 120.0,
                        'rango': (1.0, 480.0),
                        'opciones': [24.0, 48.0, 72.0, 120.0, 240.0, 480.0]},
            'd': {'regla': '95 % de los niveles en un tramo que empieza en el 70 % del precio y llega al precio, con '
                           'más peso cerca del precio (t + 0,1); el resto pareja entre el mínimo y el máximo vistos. '
                           'Se regenera antes si el precio subió entre 1,25 y 2 % desde la última regeneración (la '
                           'subida se sortea de nuevo en cada regeneración), y por tiempo, cada Δ, solo si el precio '
                           'no bajó más de 10 %. La semilla de cada corrida (0 a 29) fija el desfase de la primera '
                           'regeneración (entre 0 y Δ) y el sorteo de la subida.',
                  'azar': True,
                  'semilla': 0,
                  'semillas': 30,
                  'opciones': ['baja100']}}}

import numpy as np
import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']

# Qué hace cada opción de `d`: los umbrales de regeneración (clave de UMBRALES), la parte de los niveles que va en el tramo,
# desde qué fracción del precio empieza el tramo, el peso mínimo en su extremo lejano y el exponente del peso (t ** exp).
OPCIONES = {
    'baja100': dict(u='sbaja100', parte=0.95, piso=0.7, base=0.1, exp=1.0),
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
        _VISTO.espera = fase if fase >= 1 else p.delta_h
        _VISTO.n = 1
        _VISTO.sortear(OPCIONES[p.d]['u'], p.semilla)
        return Ajuste(niveles=_niveles(e, p), delta_h=1.0)
    horas = (e.ts - _VISTO.ultima) / pd.Timedelta(hours=1)
    por_tiempo = horas >= _VISTO.espera and (_VISTO.n == 1 or e.precio > _VISTO.precio * (1.0 - _VISTO.baja))
    if por_tiempo or e.precio >= _VISTO.precio * (1.0 + _VISTO.subida):
        _VISTO.ultima, _VISTO.precio = e.ts, e.precio
        _VISTO.espera = p.delta_h
        _VISTO.n += 1
        _VISTO.sortear(OPCIONES[p.d]['u'], p.semilla)
        return Ajuste(niveles=_niveles(e, p), delta_h=1.0)
    return None
