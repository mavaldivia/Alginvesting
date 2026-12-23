HIPOTESIS = {
    'id': 'H026',
    'activo': 'BTCUSD',
    'compara_con': 'H025',
    'cambio': 'factor_B de 0,09, 0,12 y 0,15, pasando el borde de lo probado (0,2). Con A 3, B vale 0,27, 0,36 y 0,45 USD. '
              'Lo demás igual a la opción de 350 USD de H025, la mejor del criterio v3 (40 niveles, 95 % entre la mitad '
              'del precio y el precio con peso t + 0,1 y el resto pareja, A 3, pérdida máxima 350, nivel de riesgo 10, '
              'Δ de 5 días), con los mismos 30 desfases.',
    'mecanismo': 'En H013, con A 3, factor_B 0,2 le ganó a 0,3, y desde H008 se repite que factor_B más bajo ayuda; 0,2 '
                 'quedó como borde de lo probado y la regla dice que se desafía. B = factor_B · A es el paso del '
                 'trailing stop: con A 3 y factor_B 0,2 el stop sube 0,6 USD cada vez que el precio sube 0,6 sobre lo '
                 'ya ganado; con 0,09 sube 0,27, casi pegado al precio. Digamos una OA en ganancia: un B más chico la '
                 'corta antes cuando el precio se devuelve y captura casi todo lo que subió; uno más grande la deja '
                 'respirar. Si 0,09 gana, el seguimiento pegado sirve; si 0,15 gana a 0,09, el máximo está entre medio. '
                 'El piso de B es 0,25 USD (un trailing más pegado mueve el stop casi en cada tick y MT5 se satura de '
                 'solicitudes): 0,09 da 0,27, justo arriba. No se sabe si en el simulador (que mira velas y no '
                 'ticks) un B tan chico se parece a lo que pasaría en MT5.',
    'comprobacion': 'Misma semilla, diferencia pareada de cada opción contra la de 350 USD de H025 (promedio de 30: 0,780 '
                    'de puntaje por semilla, 8.108 USD, 3.056 compras, 65,2 % de peor caída): mejora si pasa de 2 '
                    'errores estándar. Además, compras y resultado por año. 3 opciones por 30 semillas, 90 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles', 'inicial': 40, 'rango': (40, 40)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'factor_B de 0,09, 0,12 o 0,15', 'inicial': 0.12, 'rango': (0.09, 0.15),
                     'opciones': [0.09, 0.12, 0.15]},
        'perdida_max': {'regla': 'Siempre 350 USD', 'inicial': 350.0, 'rango': (350.0, 350.0)},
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
    # el Δ completo. Desfase de k/30 de Δ, como en H015 a H025; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
