HIPOTESIS = {
    'id': 'H038',
    'activo': 'BTCUSD',
    'compara_con': 'H035',
    'cambio': 'Cuánto puede haber bajado el precio desde la última regeneración para que la regeneración por tiempo (cada 5 '
              'días) se haga: 2,5, 7,5 o 10 %. En H035 fue 5 % la mejor entre nunca, 5 y 15 %. Lo demás igual a la '
              'ganadora de H035 (regenerar si el precio sube 1,5 %, 35 niveles, 95 % entre la mitad del precio y el '
              'precio con peso t + 0,1 y el resto pareja, A 3, factor_B 0,15, pérdida máxima 350, nivel de riesgo 10), '
              'con los mismos 30 desfases.',
    'mecanismo': 'En H035, con las regeneraciones por tiempo permitidas siempre, hasta 15 % de baja o hasta 5 % de baja, '
                 'el puntaje por semilla fue 1,197, 1,202 y 1,296, y nunca por tiempo dio 0,950. 5 % es lo único que se '
                 'vio entre 0 y 15 %, y el máximo puede estar en otro punto de ese tramo. Digamos que se regeneró con el '
                 'precio en 60.000: con 2,5 % el reloj de 5 días regenera solo si el precio sigue sobre 58.500, con '
                 '7,5 % si sigue sobre 55.500 y con 10 % si sigue sobre 54.000. Un umbral más chico deja los niveles '
                 'quietos en más bajadas (menos compras bajo un precio que cae a otro nivel); uno más grande los mueve '
                 'más seguido. La mejora de H035 vino sobre todo de 2025 (+6.186 contra +3.236) y 2026 empeoró; no se '
                 'sabe cuánto de eso es del umbral y cuánto de qué movimientos de precio cruzan justo ese 5 %.',
    'comprobacion': 'Misma semilla, diferencia pareada de cada umbral contra la ganadora de H035 (5 %: 1,296 de puntaje por '
                    'semilla, desvío 0,039, 4.354 compras, 23,0 OA a la vez, 67,9 % de peor caída, 10.680 USD): mejora '
                    'si pasa de 2 errores estándar. Si el puntaje sube y baja sin orden entre 2,5, 5, 7,5 y 10 %, es un '
                    'ruido de camino, como pasó con los umbrales de subida de H033. Además, compras, OA a la vez y '
                    'resultado por año. 3 opciones por 30 semillas, 90 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 35 niveles', 'inicial': 35, 'rango': (35, 35)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,15', 'inicial': 0.15, 'rango': (0.15, 0.15)},
        'perdida_max': {'regla': 'Siempre 350 USD', 'inicial': 350.0, 'rango': (350.0, 350.0)},
        'delta_h': {'regla': 'Cada 5 días si el precio no bajó (o antes si subió 1,5 %); la primera vez se espera entre 1 hora y 5 días '
                             'según el desfase. Con la regla de subida se revisa cada hora', 'inicial': 120.0,
                    'rango': (1.0, 120.0)},
        'd': {'regla': '95 % de los niveles entre la mitad del precio y el precio, con más peso cerca del precio '
                       '(t + 0,1); el resto pareja entre el mínimo y el máximo vistos. La opción es cuánto tiene que '
                       'subir 1,5 % el precio desde la última regeneración para regenerar antes de los 5 días, y la '
                       'opción dice cuánto puede haber bajado el precio desde la última regeneración (2,5, 7,5 o 10 %) '
                       'para que la regeneración por tiempo se haga. No hay azar en los niveles: la semilla de cada corrida (0 a 29) solo fija el desfase de la '
                       'primera regeneración',
              'azar': True, 'semilla': 0, 'semillas': 30,
              'opciones': ['tiempo_baja2_5', 'tiempo_baja7_5', 'tiempo_baja10']},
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
# Cuánto puede estar el precio bajo el de la última regeneración para que la regeneración por tiempo (a partir de la segunda)
# se haga; 0 = nunca.
BAJA_MAXIMA = {'tiempo_baja2_5': 0.025, 'tiempo_baja7_5': 0.075, 'tiempo_baja10': 0.10}
ESPERA = 120.0   # horas entre regeneraciones programadas (el Δ de 5 días)


class _Visto:
    """Cuándo y con qué precio se regeneró por última vez. El motor llama a la política una vez por hora; se borra cuando
    `e.ts` no avanza porque el mismo módulo corre otra combinación o semilla y no debe arrastrar lo de la anterior."""

    def __init__(self):
        self.ts = None
        self.ultima = None
        self.precio = None
        self.espera = ESPERA
        self.n = 0   # regeneraciones hechas en esta corrida

    def ver(self, e):
        if self.ts is not None and e.ts <= self.ts:
            self.ultima = self.precio = None
            self.espera = ESPERA
            self.n = 0
        self.ts = e.ts


_VISTO = _Visto()


def _niveles(e, p):
    forma = niv.mezcla((PARTE, _tramo(e.precio)), (1.0 - PARTE, niv.uniforme))
    return niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles


def politica(e, p):
    baja_maxima = BAJA_MAXIMA[p.d]
    # El reloj toca cada hora y la política decide si regenera: a la hora programada (la primera
    # a `fase` horas de la primera regeneración, las siguientes cada 5 días) o si el precio subió `SUBIDA` desde la última. La segunda regeneración es siempre a `fase`
    # horas (da el desfase de cada semilla); las siguientes por tiempo solo si el precio no bajó más de `baja_maxima`.
    _VISTO.ver(e)
    if not e.actualiza or e.minimo is None:
        return None
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        _VISTO.ultima, _VISTO.precio = e.ts, e.precio
        _VISTO.espera = fase if fase >= 1 else ESPERA
        _VISTO.n = 1
        return Ajuste(niveles=_niveles(e, p), delta_h=1.0)
    horas = (e.ts - _VISTO.ultima) / pd.Timedelta(hours=1)
    por_tiempo = horas >= _VISTO.espera and (_VISTO.n == 1 or e.precio > _VISTO.precio * (1.0 - baja_maxima))
    if por_tiempo or e.precio >= _VISTO.precio * (1.0 + SUBIDA):
        _VISTO.ultima, _VISTO.precio = e.ts, e.precio
        _VISTO.espera = ESPERA
        _VISTO.n += 1
        return Ajuste(niveles=_niveles(e, p), delta_h=1.0)
    return None
