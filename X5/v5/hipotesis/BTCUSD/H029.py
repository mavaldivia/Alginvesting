HIPOTESIS = {
    'id': 'H029',
    'activo': 'BTCUSD',
    'compara_con': 'H027',
    'cambio': 'Un filtro de tendencia sobre la cantidad de niveles: cuando el precio está bajo su media de las últimas 10, 30 '
              'o 60 días, cada regeneración deja 8 niveles en vez de 35; si no, 35. La opción "sin" no filtra y es la '
              'ganadora de H027. Lo demás igual a H027 (95 % entre la mitad del precio y el precio con peso t + 0,1 y el '
              'resto pareja, A 3, factor_B 0,15, pérdida máxima 350, nivel de riesgo 10, Δ de 5 días), con los mismos '
              '30 desfases.',
    'mecanismo': 'Las pérdidas del año se concentran cuando el precio baja y las ganancias cuando sube: en H027, con 35 '
                 'niveles, 2022 da -1.752 USD, 2023 +1.834, 2024 +3.506, 2025 +2.627 y 2026 -1.205 (promedios de 30 '
                 'semillas). La peor caída (64 %) sale del 2022, con la cuenta todavía en 3.000 USD. Digamos que el '
                 'precio cae de 47.000 a 16.000 en un año: cada nivel bajo el precio se llena, la OA cae más y se corta '
                 'en la pérdida máxima, y la regeneración de cada 5 días vuelve a poner niveles justo debajo del precio '
                 'nuevo. Con menos niveles cuando el precio está bajo su media, hay menos compras en la caída y se '
                 'pierde menos; el costo es perder compras en rebotes que parten bajo la media. L001 de X5_V4 dice que '
                 'el estado no ayudó a mover A, factor_B ni pérdida máxima; aquí lo que se mueve es la cantidad de '
                 'niveles, que no se ha probado con el estado. No se sabe si el filtro llega tarde (la media de 30 o 60 '
                 'días se da vuelta semanas después del precio) o si evita lo suficiente del 2022. La ventana es la '
                 'decisión: 10 días reacciona rápido y se equivoca más, 60 reacciona tarde.',
    'comprobacion': 'La opción "sin" tiene que dar lo mismo que la combinación de 35 niveles de H027, semilla por semilla '
                    '(promedio de 30: 0,773 de puntaje por semilla, 2.790 compras, 16,8 OA a la vez). Si no calza, la '
                    'política está mal. Para cada ventana, diferencia pareada contra "sin": mejora si pasa de 2 errores '
                    'estándar. Además, resultado por año (2022 tendría que perder menos), compras, OA a la vez y peor '
                    'caída promedio. 4 opciones por 30 semillas, 120 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': '35 niveles; 8 mientras el precio esté bajo su media', 'inicial': 35, 'rango': (8, 35)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,15', 'inicial': 0.15, 'rango': (0.15, 0.15)},
        'perdida_max': {'regla': 'Siempre 350 USD', 'inicial': 350.0, 'rango': (350.0, 350.0)},
        'delta_h': {'regla': 'Cada 5 días; la primera vez se espera entre 1 hora y 5 días según el desfase',
                    'inicial': 120.0, 'rango': (1.0, 120.0)},
        'd': {'regla': '95 % de los niveles entre la mitad del precio y el precio, con más peso cerca del precio '
                       '(t + 0,1); el resto pareja entre el mínimo y el máximo vistos. Sin filtro, o con una media de '
                       '10, 30 o 60 días que baja los niveles a 8 mientras el precio esté bajo ella. No hay azar en '
                       'los niveles: la semilla de cada corrida (0 a 29) solo fija el desfase de la primera '
                       'regeneración',
              'azar': True, 'semilla': 0, 'semillas': 30,
              'opciones': ['sin', 'media10d', 'media30d', 'media60d']},
    },
}

import numpy as np

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']

PARTE = 0.95   # parte de los niveles que va en el tramo
PISO = 0.5     # el tramo empieza en la mitad del precio
N_ALTO = 35
N_BAJO = 8
# Horas de la media de cierres; None = sin filtro.
VENTANAS = {'sin': None, 'media10d': 240, 'media30d': 720, 'media60d': 1440}


class _Visto:
    """Cierres que la política ya vio. El motor la llama una vez por hora; se borra cuando `e.ts` no avanza, porque el
    mismo módulo corre otra combinación o semilla y sin borrar vería el futuro de la corrida anterior."""

    def __init__(self):
        self.ts = None
        self.cierres = []

    def ver(self, e):
        if self.ts is not None and e.ts <= self.ts:
            self.cierres = []
        self.ts = e.ts
        if e.precio is not None:
            self.cierres.append(e.precio)

    def bajo_la_media(self, horas):
        # Sin las horas completas de historia no hay media y no se filtra.
        if horas is None or len(self.cierres) < horas:
            return False
        return self.cierres[-1] < float(np.mean(self.cierres[-horas:]))


_VISTO = _Visto()


def _tramo(precio):
    # t va de 0 (la mitad del precio) a 1 (el precio); el 0,1 deja algo de peso en el extremo menos denso.
    desde = PISO * precio

    def forma(p):
        t = np.clip((p - desde) / (precio - desde), 0.0, 1.0)
        return np.where((p >= desde) & (p <= precio), t + 0.1, 0.0)
    return forma


def politica(e, p):
    horas = VENTANAS[p.d]
    if horas is not None:
        _VISTO.ver(e)   # con "sin" no se guarda nada: cuesta lo mismo que H027
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    n = N_BAJO if _VISTO.bajo_la_media(horas) else p.n
    forma = niv.mezcla((PARTE, _tramo(e.precio)), (1.0 - PARTE, niv.uniforme))
    niveles = niv.generar(n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles
    # Sin niveles puestos todavía es la primera regeneración: la siguiente cae `fase` horas después y desde ahí vuelve
    # el Δ completo. Desfase de k/30 de Δ, como en H015 a H028; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
