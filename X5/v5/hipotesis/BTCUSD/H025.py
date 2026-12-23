HIPOTESIS = {
    'id': 'H025',
    'activo': 'BTCUSD',
    'compara_con': 'H022',
    'cambio': 'Pérdida máxima de 300, 350, 450 y 500 USD, entre lo ya probado (250 en H004, 400 y 600 después). Lo demás '
              'igual a la opción de 400 de H022, que es la mejor combinación de H019 (40 niveles, 95 % entre la mitad del '
              'precio y el precio con peso t + 0,1 y el resto pareja, A 3, factor_B 0,2, nivel de riesgo 10, Δ de 5 '
              'días), con los mismos 30 desfases.',
    'mecanismo': 'La pérdida máxima de 400 USD salió ganadora en H004 contra 150 y 250, y en H022 y H024 contra 600, 800 '
                 'y 1.200, incluso con el mismo cupo de OA (600 con nivel 22 dio 0,548 contra 0,815 de 400). Entonces '
                 '400 es un máximo entre 250 y 600, y falta ver dónde cae justo. Digamos que el máximo está en 330: '
                 'con 400 se estaría perdiendo un poco por dejar caer de más a cada OA; si está en 480, por cortarlas '
                 'antes de que se recuperen. En el nivel de riesgo 10 el cupo depende de la pérdida máxima (con la '
                 'cuenta en 6.000, 300 USD deja 17 OA y 500 deja 10), así que este barrido mezcla las dos cosas, pero '
                 'es lo que se opera con ese tope; en H022 y H024 la parte del cupo ya se separó y no era lo '
                 'principal. No se sabe si habrá una opción mejor que 400 o si el máximo es plano alrededor.',
    'comprobacion': 'Misma semilla, diferencia pareada de cada opción contra la de 400 USD de H022 (promedio de 30: 0,815 '
                    'de puntaje por semilla, 7.600 USD, 2.788 compras, 15,9 OA a la vez, 55,5 % de peor caída): mejora '
                    'si pasa de 2 errores estándar. Además, compras, OA a la vez, peor caída promedio y resultado por '
                    'año, en especial 2026, que fue donde 600 perdió más. 4 opciones por 30 semillas, 120 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles', 'inicial': 40, 'rango': (40, 40)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Pérdida máxima de 300, 350, 450 o 500 USD', 'inicial': 350.0,
                        'rango': (300.0, 500.0), 'opciones': [300.0, 350.0, 450.0, 500.0]},
        'delta_h': {'regla': 'Cada 5 días; la primera vez se espera entre 1 hora y 5 días según el desfase',
                    'inicial': 120.0, 'rango': (1.0, 120.0)},
        'd': {'regla': '95 % de los niveles entre la mitad del precio y el precio, con más peso cerca del precio '
                       '(t + 0,1); el resto pareja entre el mínimo y el máximo vistos. No hay azar en los niveles: la '
                       'semilla de cada corrida (0 a 29) solo fija el desfase de la primera regeneración',
              'azar': True, 'semilla': 0, 'semillas': 30},
    },
}

import numpy as np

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


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    forma = niv.mezcla((PARTE, _tramo(e.precio)), (1.0 - PARTE, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles
    # Sin niveles puestos todavía es la primera regeneración: la siguiente cae `fase` horas después y desde ahí vuelve
    # el Δ completo. Desfase de k/30 de Δ, como en H015 a H024; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
