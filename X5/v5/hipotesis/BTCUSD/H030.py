HIPOTESIS = {
    'id': 'H030',
    'activo': 'BTCUSD',
    'compara_con': 'H027',
    'cambio': 'Δ de 24, 36 y 48 horas, más corto que lo probado (3 días en H028). Lo demás igual a la ganadora de H027 (35 '
              'niveles, 95 % entre la mitad del precio y el precio con peso t + 0,1 y el resto pareja, A 3, factor_B 0,15, '
              'pérdida máxima 350, nivel de riesgo 10). Cada Δ corre los mismos 30 desfases de la primera regeneración, '
              'repartidos en k/30 de su Δ; el 5 días de H027 es la referencia.',
    'mecanismo': 'En H028 el Δ no movió el puntaje por semilla (entre 0,748 y 0,805), pero sí el desvío entre semillas '
                 '(de 0,115 a 0,306), y el criterio v3 descuenta 20,2 por cada error estándar: la dispersión pesa casi '
                 'tanto como el promedio. La dispersión viene de en qué hora cae cada regeneración; con Δ de 5 días '
                 'hay 30 formas distintas de caer, y unas pocas son malas. Digamos que se regenera cada 24 horas: el '
                 'desfase de la primera regeneración mueve todas las siguientes entre 0 y 23 horas, un cambio chico '
                 'respecto de cinco días, así que las 30 semillas se parecerían más y el desvío bajaría. A cambio, los '
                 'niveles se mueven al precio de ese día cada día; en H011 y H003, con otra base, 24 horas era peor '
                 'que 7 días, y no se sabe si con la base nueva sigue siéndolo. Si el promedio no cae mucho y el desvío '
                 'baja, el puntaje sube aunque el promedio sea algo menor.',
    'comprobacion': 'Misma semilla, diferencia pareada de cada Δ contra el 5 días de H027 (N 35: 0,773 de puntaje por '
                    'semilla, desvío 0,115, 2.790 compras, 16,8 OA a la vez, 64,3 % de peor caída). Se mira por separado '
                    'el promedio (mejora si pasa de 2 errores estándar) y el desvío entre semillas de cada Δ, que es lo '
                    'que se quiere bajar. Además, compras, OA a la vez y peor caída promedio. 3 opciones por 30 semillas, '
                    '90 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 35 niveles', 'inicial': 35, 'rango': (35, 35)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,15', 'inicial': 0.15, 'rango': (0.15, 0.15)},
        'perdida_max': {'regla': 'Siempre 350 USD', 'inicial': 350.0, 'rango': (350.0, 350.0)},
        'delta_h': {'regla': 'Cada 24, 36 o 48 horas; la primera vez se espera entre 1 hora y un Δ según el desfase',
                    'inicial': 36.0, 'rango': (1.0, 48.0), 'opciones': [24.0, 36.0, 48.0]},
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
    # el Δ completo. Desfase de k/30 de cada Δ, como en H015 a H029; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
