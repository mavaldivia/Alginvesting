HIPOTESIS = {
    'id': 'H040',
    'activo': 'BTCUSD',
    'compara_con': 'H039',
    'cambio': 'Cantidad de niveles N de 30, 40 y 50, con los umbrales de regeneración sorteados en cada regeneración (la '
              'opción "sorteo medio" de H039: subida entre 1 y 2 %, bajada permitida entre 7,5 y 12,5 %). Lo demás igual '
              'a H039 (95 % entre la mitad del precio y el precio con peso t + 0,1 y el resto pareja, A 3, factor_B '
              '0,15, pérdida máxima 350, nivel de riesgo 10, Δ de 5 días), con los mismos 30 desfases y sorteos.',
    'mecanismo': 'Con regeneración por precio, N 35 es el valor que se heredó de H027, donde el puntaje por semilla subía '
                 'parejo de 20 a 40 niveles (0,490, 0,601, 0,691, 0,773 y 0,832) y 40 era el borde de arriba. La regla '
                 'nueva cambió cuántas compras hay y cuántas OA a la vez, y puede que la cantidad de niveles que mejor '
                 'resulta también. Digamos precio 60.000 y 95 % de los niveles entre 30.000 y 60.000: con 35 niveles '
                 'cae uno cada 900 USD más o menos, con 50 uno cada 600. Más niveles ponen más cerca unos de otros '
                 'cerca del precio y compran más a cada subida y bajada chica, a cambio de más OA a la vez. Se usa el '
                 'sorteo medio y no un umbral fijo para no medir el diente de un umbral: con el sorteo medio el '
                 'resultado promedia muchos umbrales (1,088 por semilla).',
    'comprobacion': 'Misma semilla (mismos desfases y mismos sorteos de umbral), diferencia pareada de cada N contra el 35 '
                    'del sorteo medio de H039 (1,088 de puntaje por semilla, desvío 0,262, 3.392 compras, 19,4 OA a la '
                    'vez, 67,3 % de peor caída, 9.670 USD): mejora si pasa de 2 errores estándar. Con la regeneración '
                    'cambiando el camino de cada N, el pareo por semilla no es exacto; se mira también si el orden de N '
                    'se parece al de H027. 3 opciones por 30 semillas, 90 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'N de 30, 40 o 50 niveles', 'inicial': 40, 'rango': (30, 50), 'opciones': [30, 40, 50]},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,15', 'inicial': 0.15, 'rango': (0.15, 0.15)},
        'perdida_max': {'regla': 'Siempre 350 USD', 'inicial': 350.0, 'rango': (350.0, 350.0)},
        'delta_h': {'regla': 'Cada 5 días si el precio no bajó más de lo sorteado (o antes si subió lo sorteado); la '
                             'primera vez se espera entre 1 hora y 5 días según el desfase. Se revisa cada hora',
                    'inicial': 120.0, 'rango': (1.0, 120.0)},
        'd': {'regla': '95 % de los niveles entre la mitad del precio y el precio, con más peso cerca del precio '
                       '(t + 0,1); el resto pareja entre el mínimo y el máximo vistos. En cada regeneración se sortean '
                       'cuánto tiene que subir el precio para regenerar antes (1 a 2 %) y cuánto puede haber '
                       'bajado para que la regeneración por tiempo se haga (7,5 a 12,5 %). La semilla de cada '
                       'corrida (0 a 29) fija el desfase de la primera regeneración y el sorteo de los umbrales',
              'azar': True, 'semilla': 0, 'semillas': 30,
              'opciones': ['sorteo_medio']},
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
