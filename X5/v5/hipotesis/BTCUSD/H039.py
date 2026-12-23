HIPOTESIS = {
    'id': 'H039',
    'activo': 'BTCUSD',
    'compara_con': 'H038',
    'cambio': 'Sortear los dos umbrales de regeneración en cada regeneración, en vez de fijarlos: cuánto tiene que subir el '
              'precio para regenerar antes (parejo entre 1 y 2 %, o entre 1 y 3 %) y cuánto puede haber bajado para que '
              'la regeneración por tiempo se haga (parejo entre 7,5 y 12,5 %, o entre 5 y 15 %). El sorteo sale de la '
              'semilla de cada corrida. Lo demás igual a la ganadora de H038 (umbrales fijos en 1,5 % y 10 %, 35 niveles, '
              '95 % entre la mitad del precio y el precio con peso t + 0,1 y el resto pareja, A 3, factor_B 0,15, pérdida '
              'máxima 350, nivel de riesgo 10), con los mismos 30 desfases.',
    'mecanismo': 'Entre H033 y H038 los dos umbrales dieron una curva con dientes y no una pendiente: con el umbral de '
                 'bajada en 2,5, 5, 7,5, 10 y 15 % el puntaje por semilla fue 0,582, 1,296, 0,744, 1,390 y 1,202, y con '
                 'el de subida en 1, 1,5, 2 y 3 % fue 0,972, 1,197, 0,892 y 0,943. Lo que cambia entre dientes es 2025 y '
                 '2026: qué movimientos del precio cruzan justo ese porcentaje. Digamos que el precio rebota 4,9 % '
                 'justo bajo un umbral de 5 % y no se regenera; con 5,1 % sí, y el año termina distinto. Con el umbral '
                 'fijo, la mejor opción de seis dientes es en parte suerte. Sorteando cada vez entre dos extremos, una '
                 'corrida promedia muchos umbrales y la semilla cambia el sorteo: el promedio de las semillas es lo que '
                 'se espera de la regla sin elegir un diente, y la dispersión entre semillas (que el criterio descuenta) '
                 'mide cuánto depende de la suerte del umbral. Si el promedio queda cerca de 1,2 y no de 1,39, el 1,39 '
                 'de H038 era en buena parte un diente; si queda cerca de 1,39, la regla aguanta cualquier valor en '
                 'ese tramo.',
    'comprobacion': 'Misma semilla de desfase que H038, pero el sorteo de umbrales cambia de una semilla a otra, así que '
                    'no hay una corrida exacta contra la que repetir. Se compara el promedio de 30 semillas de cada '
                    'ancho contra la de umbrales fijos de H038 (1,390 de puntaje por semilla, desvío 0,034, 3.569 compras, '
                    '19,0 OA a la vez, 11.115 USD): la diferencia es el costo (o no) de no elegir diente. Se miran '
                    'además el desvío entre semillas, el 2026 y las compras. 2 opciones por 30 semillas, 60 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 35 niveles', 'inicial': 35, 'rango': (35, 35)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,15', 'inicial': 0.15, 'rango': (0.15, 0.15)},
        'perdida_max': {'regla': 'Siempre 350 USD', 'inicial': 350.0, 'rango': (350.0, 350.0)},
        'delta_h': {'regla': 'Cada 5 días si el precio no bajó más de lo sorteado (o antes si subió lo sorteado); la '
                             'primera vez se espera entre 1 hora y 5 días según el desfase. Se revisa cada hora',
                    'inicial': 120.0, 'rango': (1.0, 120.0)},
        'd': {'regla': '95 % de los niveles entre la mitad del precio y el precio, con más peso cerca del precio '
                       '(t + 0,1); el resto pareja entre el mínimo y el máximo vistos. En cada regeneración se sortean '
                       'cuánto tiene que subir el precio para regenerar antes (1 a 2 % o 1 a 3 %) y cuánto puede haber '
                       'bajado para que la regeneración por tiempo se haga (7,5 a 12,5 % o 5 a 15 %). La semilla de cada '
                       'corrida (0 a 29) fija el desfase de la primera regeneración y el sorteo de los umbrales',
              'azar': True, 'semilla': 0, 'semillas': 30,
              'opciones': ['sorteo_medio', 'sorteo_ancho']},
    },
}

import numpy as np
import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']

PARTE = 0.95   # parte de los niveles que va en el tramo
PISO = 0.5     # el tramo empieza en la mitad del precio


def _tramo(precio):
    # t va de 0 (la mitad del precio) a 1 (el precio); el 0,1 deja algo de peso en el extremo menos denso.
    desde = PISO * precio

    def forma(p):
        t = np.clip((p - desde) / (precio - desde), 0.0, 1.0)
        return np.where((p >= desde) & (p <= precio), t + 0.1, 0.0)
    return forma


# (mínimo y máximo de la subida que regenera antes, mínimo y máximo de la bajada con la que aún se regenera por tiempo)
UMBRALES = {'sorteo_medio': ((0.01, 0.02), (0.075, 0.125)), 'sorteo_ancho': ((0.01, 0.03), (0.05, 0.15))}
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
    forma = niv.mezcla((PARTE, _tramo(e.precio)), (1.0 - PARTE, niv.uniforme))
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
        _VISTO.sortear(p.d, p.semilla)
        return Ajuste(niveles=_niveles(e, p), delta_h=1.0)
    horas = (e.ts - _VISTO.ultima) / pd.Timedelta(hours=1)
    por_tiempo = horas >= _VISTO.espera and (_VISTO.n == 1 or e.precio > _VISTO.precio * (1.0 - _VISTO.baja))
    if por_tiempo or e.precio >= _VISTO.precio * (1.0 + _VISTO.subida):
        _VISTO.ultima, _VISTO.precio = e.ts, e.precio
        _VISTO.espera = ESPERA
        _VISTO.n += 1
        _VISTO.sortear(p.d, p.semilla)
        return Ajuste(niveles=_niveles(e, p), delta_h=1.0)
    return None
