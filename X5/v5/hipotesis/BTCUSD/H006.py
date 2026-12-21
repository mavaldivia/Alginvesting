HIPOTESIS = {
    'id': 'H006',
    'activo': 'BTCUSD',
    'compara_con': 'H004',
    'cambio': 'Cantidad de niveles N: 40, 80, 120 y 180. Lo demás igual a la ganadora de H004 (grilla pareja en dólares, '
              'A 3, factor_B 0,5, pérdida máxima 400, Δ de 7 días), con los mismos 10 desfases.',
    'mecanismo': 'Con el mínimo visto en 20.000 y el máximo en 100.000, 180 niveles dejan uno cada 444 USD y 40 niveles, '
                 'uno cada 2.000. Con menos niveles cada uno cubre un tramo de precio más ancho y hay menos lugares '
                 'donde comprar. Además cada compra es una OA aparte y las OA cuentan dentro de N: con N chico las OA '
                 'ocupan una parte mayor de los niveles. En H004 la máxima fue de 26 OA a la vez, así que con 40 niveles '
                 'más de la mitad podrían ser OA. No se sabe si el resultado de 180 viene de comprar más veces o de '
                 'comprar en los niveles correctos.',
    'comprobacion': 'N = 180 tiene que dar lo mismo que la ganadora de H004 (promedio de 10 desfases: puntaje -0,252, '
                    '4.754 USD, peor caída 70,6 %, 4.305 compras, 26,3 OA a la vez). Si no calza, la política está mal. '
                    'Para cada N: promedio y desvío contra N = 180, junto con las compras y las OA a la vez. Mejora si la '
                    'diferencia pasa de 2 errores estándar. 4 valores de N por 10 semillas, 40 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'N de 40, 80, 120 o 180 niveles', 'inicial': 180, 'rango': (40, 180),
              'opciones': [40, 80, 120, 180]},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 400 USD', 'inicial': 400.0, 'rango': (400.0, 400.0)},
        'delta_h': {'regla': 'Cada 7 días; la primera vez se espera entre 1 hora y 7 días según el desfase',
                    'inicial': 168.0, 'rango': (1.0, 168.0)},
        'd': {'regla': 'Grilla equidistante entre el mínimo y el máximo vistos. No hay azar en los niveles: la semilla '
                       'de cada corrida (0 a 9) solo fija el desfase de la primera regeneración',
              'azar': True, 'semilla': 0, 'semillas': 10},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    niveles = niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles
    # Sin niveles puestos todavía es la primera regeneración: la siguiente cae `fase` horas después y desde ahí vuelve
    # el Δ completo. Los mismos desfases de H004; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
