HIPOTESIS = {
    'id': 'H032',
    'activo': 'BTCUSD',
    'compara_con': 'H027',
    'cambio': 'Regenerar los niveles antes de los 5 días si el precio subió 3, 6 o 10 % desde la última regeneración. Sin '
              'esa regla ("sin") es la ganadora de H027. Lo demás igual a H027 (35 niveles, 95 % entre la mitad del '
              'precio y el precio con peso t + 0,1 y el resto pareja, A 3, factor_B 0,15, pérdida máxima 350, nivel de '
              'riesgo 10, regeneración cada 5 días con los mismos 30 desfases de la primera).',
    'mecanismo': 'Con Δ de 5 días, si el precio sube mientras tanto los niveles quedan cada vez más abajo: digamos que '
                 'se regeneran con el precio en 60.000 y siete días después está en 66.000; el nivel más cercano está '
                 'a 6.000 del precio y no compra nada en la subida. En H030 regenerar cada 24 a 48 horas fue peor que '
                 'cada 5 días, pero ahí también se regeneraba cuando el precio bajaba, y puede que con eso los niveles '
                 'se corrieran abajo justo cuando conviene que esperen. Aquí solo se regenera antes cuando el precio '
                 'subió; si bajó, se espera igual los 5 días. Si ayuda, hay más compras en las subidas sin tocar lo '
                 'que pasa en las bajadas; si empeora, regenerar seguido no sirve ni siquiera en una dirección. Con 3 %, '
                 'en un año de mucha subida habría decenas de regeneraciones extra; con 10 %, pocas.',
    'comprobacion': '"sin" tiene que dar lo mismo que la combinación de 35 niveles de H027 semilla por semilla (0,773 de '
                    'puntaje por semilla, 2.790 compras). Si no calza, la política está mal. Para cada umbral, diferencia '
                    'pareada contra "sin": mejora si pasa de 2 errores estándar. Además, cuántas regeneraciones hubo, '
                    'compras, OA a la vez, peor caída promedio y el desvío entre semillas. 4 opciones por 30 semillas, '
                    '120 corridas.',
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
                       'subir el precio desde la última regeneración para regenerar antes de los 5 días (3, 6 o 10 %), '
                       'o "sin". No hay azar en los niveles: la semilla de cada corrida (0 a 29) solo fija el desfase '
                       'de la primera regeneración',
              'azar': True, 'semilla': 0, 'semillas': 30,
              'opciones': ['sin', 'sube3', 'sube6', 'sube10']},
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


SUBIDAS = {'sin': None, 'sube3': 0.03, 'sube6': 0.06, 'sube10': 0.10}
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
    if subida is None:
        # Igual que H027: regenera cada 5 días y la primera vez se desfasa k/30 de Δ.
        if not e.actualiza or e.minimo is None:
            return None
        niveles = _niveles(e, p)
        if len(e.niveles) == 0:
            fase = (p.semilla * p.delta_h) // SEMILLAS
            return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
        return Ajuste(niveles=niveles, delta_h=p.delta_h)
    # Con la regla de subida el reloj toca cada hora y la política decide si regenera: a la hora programada (la primera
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
