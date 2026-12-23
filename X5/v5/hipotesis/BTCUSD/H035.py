HIPOTESIS = {
    'id': 'H035',
    'activo': 'BTCUSD',
    'compara_con': 'H033',
    'cambio': 'Dejar de regenerar a los 5 días cuando el precio está por debajo del de la última regeneración. Opciones: no '
              'regenerar nunca por tiempo después de la segunda regeneración (solo cuando el precio sube 1,5 %), o '
              'regenerar por tiempo solo si el precio no bajó más de 5 % o más de 15 % desde la última regeneración. Lo '
              'demás igual a la ganadora de H033 (sube 1,5 %, 35 niveles, 95 % entre la mitad del precio y el precio con '
              'peso t + 0,1 y el resto pareja, A 3, factor_B 0,15, pérdida máxima 350, nivel de riesgo 10, con los mismos '
              '30 desfases de la primera regeneración).',
    'mecanismo': 'En H034, regenerar cuando el precio baja empeoró el resultado, y mientras más chico el umbral de bajada, '
                 'peor (4 %: 0,679; 8 %: 0,784; 15 %: 1,154; sin regla: 1,197): correr los niveles hacia abajo con el '
                 'precio saca compras (2.362 con 4 %, 3.305 sin regla). Falta ver el otro lado: la regeneración de cada '
                 '5 días también corre los niveles hacia abajo cuando el precio ya bajó. Digamos que se regeneró con el '
                 'precio en 60.000 y a los 5 días está en 54.000: el reloj de 5 días pone todo el tramo de nuevo bajo '
                 '54.000. Si no se regenera, los niveles entre 30.000 y 54.000 siguen donde estaban y los de más '
                 'arriba esperan en O0. Así los niveles solo suben con el precio (subida) y nunca bajan. El riesgo es '
                 'que si el precio cae mucho, todos los niveles quedan sobre él y no hay dónde comprar hasta que '
                 'vuelva: en 2022 eso puede dejar meses sin actividad, que es lo que ya pasaba con las 7 OA llenas, y '
                 'en 2022 sería una ventaja si evita compras nuevas arriba. No se sabe cuánto pesa cada cosa.',
    'comprobacion': 'Misma semilla, diferencia pareada de cada opción contra la ganadora de H033 (1,197 de puntaje por '
                    'semilla, desvío 0,034, 3.305 compras, 16,0 OA a la vez, 67,9 % de peor caída, 10.226 USD): mejora '
                    'si pasa de 2 errores estándar. Además, cuántas regeneraciones hubo, compras, OA a la vez, peor '
                    'caída promedio y resultado por año. 3 opciones por 30 semillas, 90 corridas.',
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
                       'opción dice si la regeneración por tiempo se hace siempre, solo si el precio no bajó más de 5 '
                       'o 15 % desde la última, o nunca. No hay azar en los niveles: la semilla de cada corrida (0 a 29) solo fija el desfase de la '
                       'primera regeneración',
              'azar': True, 'semilla': 0, 'semillas': 30,
              'opciones': ['sin_tiempo', 'tiempo_baja5', 'tiempo_baja15']},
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
BAJA_MAXIMA = {'sin_tiempo': 0.0, 'tiempo_baja5': 0.05, 'tiempo_baja15': 0.15}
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
