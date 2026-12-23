HIPOTESIS = {
    'id': 'H034',
    'activo': 'BTCUSD',
    'compara_con': 'H033',
    'cambio': 'Además de regenerar antes si el precio subió 1,5 %, regenerar antes si el precio bajó 4, 8 o 15 % desde la '
              'última regeneración. Lo demás igual a la ganadora de H033 (sube 1,5 %, 35 niveles, 95 % entre la mitad '
              'del precio y el precio con peso t + 0,1 y el resto pareja, A 3, factor_B 0,15, pérdida máxima 350, nivel '
              'de riesgo 10, regeneración programada cada 5 días con los mismos 30 desfases de la primera).',
    'mecanismo': 'La regla de subida de H032 y H033 bajó la dispersión entre semillas de 0,115 a 0,034 y subió el valor '
                 'final de 8.011 a 10.226 USD con 1,5 %. Solo se regenera antes cuando el precio sube; si baja, los '
                 'niveles esperan hasta 5 días. Digamos que se regeneró con el precio en 60.000 y cae a 55.000 '
                 '(-8 %): el tramo de ese momento va de 30.000 a 60.000 y sus niveles de más arriba (entre 55.000 y '
                 '60.000) quedan sobre el precio, sin hacer nada; los de abajo siguen ahí. Regenerar entonces reparte '
                 'los niveles de nuevo bajo 55.000, más cerca del precio, y se compra más en la caída. En H030 regenerar '
                 'cada 24 a 48 horas sin mirar la dirección fue peor, pero eso mezclaba subidas y bajadas pequeñas; aquí '
                 'solo cuentan las bajadas grandes (4, 8 y 15 %). No se sabe si comprar más en la caída ayuda, porque el '
                 'cupo de OA ya está lleno en las caídas largas (2022) y la peor caída sale de ahí.',
    'comprobacion': 'Misma semilla, diferencia pareada de cada umbral de bajada contra la ganadora de H033 (sube 1,5 % sin '
                    'regla de bajada: 1,197 de puntaje por semilla, desvío 0,034, 3.305 compras, 16,0 OA a la vez, '
                    '67,9 % de peor caída, 10.226 USD): mejora si pasa de 2 errores estándar. Además, cuántas '
                    'regeneraciones por año, compras, OA a la vez, peor caída promedio y 2022 (-1.930 sin regla). 3 '
                    'opciones por 30 semillas, 90 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 35 niveles', 'inicial': 35, 'rango': (35, 35)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,15', 'inicial': 0.15, 'rango': (0.15, 0.15)},
        'perdida_max': {'regla': 'Siempre 350 USD', 'inicial': 350.0, 'rango': (350.0, 350.0)},
        'delta_h': {'regla': 'Cada 5 días (o antes si el precio subió 1,5 % o bajó); la primera vez se espera entre 1 hora y 5 días '
                             'según el desfase. Con la regla de subida se revisa cada hora', 'inicial': 120.0,
                    'rango': (1.0, 120.0)},
        'd': {'regla': '95 % de los niveles entre la mitad del precio y el precio, con más peso cerca del precio '
                       '(t + 0,1); el resto pareja entre el mínimo y el máximo vistos. La opción es cuánto tiene que '
                       'subir 1,5 % el precio desde la última regeneración para regenerar antes de los 5 días, y la opción '
                       'es cuánto tiene que bajar (4, 8 o 15 %) para hacer lo mismo. No hay azar en los niveles: la semilla de cada corrida (0 a 29) solo fija el desfase de la '
                       'primera regeneración',
              'azar': True, 'semilla': 0, 'semillas': 30,
              'opciones': ['baja4', 'baja8', 'baja15']},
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


SUBIDA = 0.015
BAJADAS = {'baja4': 0.04, 'baja8': 0.08, 'baja15': 0.15}
ESPERA = 120.0   # horas entre regeneraciones programadas (el Δ de 5 días)


class _Visto:
    """Cuándo y con qué precio se regeneró por última vez. El motor llama a la política una vez por hora; se borra cuando
    `e.ts` no avanza porque el mismo módulo corre otra combinación o semilla y no debe arrastrar lo de la anterior."""

    def __init__(self):
        self.ts = None
        self.ultima = None
        self.precio = None
        self.espera = ESPERA

    def ver(self, e):
        if self.ts is not None and e.ts <= self.ts:
            self.ultima = self.precio = None
            self.espera = ESPERA
        self.ts = e.ts


_VISTO = _Visto()


def _niveles(e, p):
    forma = niv.mezcla((PARTE, _tramo(e.precio)), (1.0 - PARTE, niv.uniforme))
    return niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles


def politica(e, p):
    bajada = BAJADAS[p.d]
    # El reloj toca cada hora y la política decide si regenera: a la hora programada (la primera
    # a `fase` horas de la primera regeneración, las siguientes cada 5 días) o si el precio subió `SUBIDA` o bajó `bajada` desde la última.
    _VISTO.ver(e)
    if not e.actualiza or e.minimo is None:
        return None
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        _VISTO.ultima, _VISTO.precio = e.ts, e.precio
        _VISTO.espera = fase if fase >= 1 else ESPERA
        return Ajuste(niveles=_niveles(e, p), delta_h=1.0)
    horas = (e.ts - _VISTO.ultima) / pd.Timedelta(hours=1)
    if (horas >= _VISTO.espera or e.precio >= _VISTO.precio * (1.0 + SUBIDA)
            or e.precio <= _VISTO.precio * (1.0 - bajada)):
        _VISTO.ultima, _VISTO.precio = e.ts, e.precio
        _VISTO.espera = ESPERA
        return Ajuste(niveles=_niveles(e, p), delta_h=1.0)
    return None
