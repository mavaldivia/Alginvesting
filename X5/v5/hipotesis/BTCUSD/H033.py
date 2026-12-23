HIPOTESIS = {
    'id': 'H033',
    'activo': 'BTCUSD',
    'compara_con': 'H032',
    'cambio': 'Regenerar antes de los 5 días si el precio subió 1, 1,5 o 2 % desde la última regeneración, bajando el umbral '
              'de 3 % que ganó en H032. Lo demás igual a la ganadora de H032 (35 niveles, 95 % entre la mitad del '
              'precio y el precio con peso t + 0,1 y el resto pareja, A 3, factor_B 0,15, pérdida máxima 350, nivel de '
              'riesgo 10, regeneración programada cada 5 días con los mismos 30 desfases de la primera).',
    'mecanismo': 'En H032 el umbral más bajo (3 %) fue el mejor: 0,943 de puntaje por semilla contra 0,898 con 10 % y '
                 '0,830 con 6 %, y 0,773 sin regla. Es el borde de lo probado, y la regla dice que se desafía. Digamos '
                 'precio en 60.000: con 3 % se regenera al llegar a 61.800, con 1 % a 60.600. Un umbral más chico '
                 'sigue más de cerca el precio en las subidas, así que los niveles quedan cerca de él y se compra más '
                 'en las subidas, pero se regenera muchas más veces y puede que se pierda lo que se ganaba con '
                 'niveles que esperaban quietos (H030 mostró que regenerar cada 24 a 48 horas sin mirar el precio '
                 'era peor que cada 5 días). La dispersión entre semillas bajó casi a cero con 3 % (desvío 0,020) '
                 'porque las regeneraciones dependen del precio y no del desfase; con un umbral más chico eso '
                 'debería seguir pasando. Lo que no se sabe es si el promedio sube o ya empieza a bajar.',
    'comprobacion': 'Misma semilla, diferencia pareada de cada umbral contra el 3 % de H032 (0,943 de puntaje por semilla, '
                    'desvío 0,020, 3.109 compras, 18,0 OA a la vez, 65,0 % de peor caída, 8.847 USD): mejora si pasa de 2 '
                    'errores estándar. Además, cuántas regeneraciones hubo por año, compras, OA a la vez y peor caída '
                    'promedio. 3 opciones por 30 semillas, 90 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 35 niveles', 'inicial': 35, 'rango': (35, 35)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,15', 'inicial': 0.15, 'rango': (0.15, 0.15)},
        'perdida_max': {'regla': 'Siempre 350 USD', 'inicial': 350.0, 'rango': (350.0, 350.0)},
        'delta_h': {'regla': 'Cada 5 días (o antes si el precio subió); la primera vez se espera entre 1 hora y 5 días '
                             'según el desfase. Con la regla de subida se revisa cada hora', 'inicial': 120.0,
                    'rango': (1.0, 120.0)},
        'd': {'regla': '95 % de los niveles entre la mitad del precio y el precio, con más peso cerca del precio '
                       '(t + 0,1); el resto pareja entre el mínimo y el máximo vistos. La opción es cuánto tiene que '
                       'subir el precio desde la última regeneración para regenerar antes de los 5 días (1, 1,5 o 2 %). '
                       'No hay azar en los niveles: la semilla de cada corrida (0 a 29) solo fija el desfase de la '
                       'primera regeneración',
              'azar': True, 'semilla': 0, 'semillas': 30,
              'opciones': ['sube1', 'sube1_5', 'sube2']},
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


SUBIDAS = {'sube1': 0.01, 'sube1_5': 0.015, 'sube2': 0.02}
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
    subida = SUBIDAS[p.d]
    # El reloj toca cada hora y la política decide si regenera: a la hora programada (la primera
    # a `fase` horas de la primera regeneración, las siguientes cada 5 días) o si el precio subió `subida` desde la última.
    _VISTO.ver(e)
    if not e.actualiza or e.minimo is None:
        return None
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        _VISTO.ultima, _VISTO.precio = e.ts, e.precio
        _VISTO.espera = fase if fase >= 1 else ESPERA
        return Ajuste(niveles=_niveles(e, p), delta_h=1.0)
    horas = (e.ts - _VISTO.ultima) / pd.Timedelta(hours=1)
    if horas >= _VISTO.espera or e.precio >= _VISTO.precio * (1.0 + subida):
        _VISTO.ultima, _VISTO.precio = e.ts, e.precio
        _VISTO.espera = ESPERA
        return Ajuste(niveles=_niveles(e, p), delta_h=1.0)
    return None
