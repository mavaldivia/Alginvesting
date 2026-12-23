HIPOTESIS = {
    'id': 'H023',
    'activo': 'BTCUSD',
    'compara_con': 'H022',
    'cambio': 'Nivel de riesgo 20 (tope de OA de 1,2 veces la cuenta) en vez de 10 (0,85). Lo demás igual a la opción de '
              '400 USD de H022, que es la mejor combinación de H019 (40 niveles, 95 % entre la mitad del precio y el '
              'precio con peso t + 0,1 y el resto pareja, A 3, factor_B 0,2, pérdida máxima 400, Δ de 5 días), con los '
              'mismos 30 desfases.',
    'mecanismo': 'En H022 subir la pérdida máxima bajó el cupo de OA y el valor final se cayó a la mitad: con 600 USD '
                 'el máximo de OA a la vez fue 10, con 800 fue 6 y con 1.200 fue 3, contra 16 con 400. Eso sugiere que '
                 'a 400 USD el cupo ya manda, y que lo que importa es cuántas OA caben. El cupo sale de tope por valor '
                 'de la cuenta dividido por la pérdida máxima: con la cuenta en 6.000 USD y tope 0,85 caben 12 OA; con '
                 'tope 1,2 caben 18. Si el cupo es lo que frena, más OA a la vez deberían comprar más y ganar más, a '
                 'cambio de más caída cuando el precio baja. En X5_V4 la quema empezaba sobre tope 1,0 (L003), con '
                 'otra grilla y otra pérdida máxima, así que no se sabe si aquí pasa lo mismo. El techo de 14 es para '
                 'la plata real, no para la búsqueda: si 20 mejora, el análisis lo dice y queda para decidir.',
    'comprobacion': 'Misma semilla, diferencia pareada contra la opción de 400 USD de H022 (promedio de 30: 7.600 USD, '
                    '2.788 compras, 15,9 OA a la vez, 55,5 % de peor caída, puntaje por semilla 0,815): mejora si pasa '
                    'de 2 errores estándar. Además, compras, OA a la vez, peor caída promedio y cuántas cuentas se '
                    'queman (si aparece alguna quemada, el tope 1,2 ya no sirve). 1 opción por 30 semillas, 30 '
                    'corridas.',
    'nivel_riesgo': 20,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles', 'inicial': 40, 'rango': (40, 40)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 400 USD', 'inicial': 400.0, 'rango': (400.0, 400.0)},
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
    # el Δ completo. Desfase de k/30 de Δ, como en H015 a H022; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
