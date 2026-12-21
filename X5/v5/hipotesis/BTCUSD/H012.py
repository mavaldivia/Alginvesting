HIPOTESIS = {
    'id': 'H012',
    'activo': 'BTCUSD',
    'compara_con': 'H011',
    'cambio': 'Cantidad de niveles N: 40, 60, 80 y 120, con el reparto de H009 a H011 (80 % entre la mitad del precio y '
              'el precio, el resto pareja). Lo demás igual a la ganadora de H011 (A 4,5, factor_B 0,2, pérdida máxima '
              '400, Δ de 7 días), con los mismos 10 desfases.',
    'mecanismo': 'En H006, con la grilla pareja, 40 niveles le ganaron a 80, 120 y 180. En H009 el reparto que junta '
                 'niveles bajo el precio ganó con 40 y había perdido con 180 en H005: el mejor reparto dependió de N. '
                 'Puede pasar lo mismo al revés: con el reparto nuevo, tal vez 40 ya no sea el mejor N. Digamos precio '
                 '60.000: con 40 niveles hay 32 entre 30.000 y 60.000 (uno cada 940 USD); con 80, 64 (uno cada 470 '
                 'USD). Más niveles dejan más OE cerca del precio y más compras, y con pérdida máxima 400 también más '
                 'exposición. No se sabe si el efecto de N sigue siendo el de H006. 40 es el borde del rango '
                 'permitido (40 a 180), así que solo se puede ir hacia arriba.',
    'comprobacion': 'N 40 tiene que dar lo mismo que la ganadora de H011 (promedio de 10 desfases con Δ de 7 días: '
                    'puntaje 0,190, 6.781 USD, peor caída 59,7 %, 1.496 compras). Si no calza, la política está mal. '
                    'Para cada otro N, promedio y desvío contra N 40: mejora si la diferencia pasa de 2 errores '
                    'estándar. Además, compras y OA a la vez. 4 N por 10 semillas, 40 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'N de 40, 60, 80 o 120 niveles', 'inicial': 40, 'rango': (40, 120),
              'opciones': [40, 60, 80, 120]},
        'a': {'regla': 'Siempre 4,5 USD', 'inicial': 4.5, 'rango': (4.5, 4.5)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 400 USD', 'inicial': 400.0, 'rango': (400.0, 400.0)},
        'delta_h': {'regla': 'Cada 7 días; la primera vez se espera entre 1 hora y 7 días según el desfase',
                    'inicial': 168.0, 'rango': (1.0, 168.0)},
        'd': {'regla': '80 % de los niveles entre la mitad del precio y el precio y el resto pareja entre el mínimo y '
                       'el máximo vistos. No hay azar en los niveles: la semilla de cada corrida (0 a 9) solo fija el '
                       'desfase de la primera regeneración',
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
    # 80 % de los niveles entre la mitad del precio y el precio, el resto pareja (la ganadora de H009 a H011).
    forma = niv.mezcla((0.8, niv.tramo(0.5 * e.precio, e.precio)), (0.2, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles
    # Sin niveles puestos todavía es la primera regeneración: la siguiente cae `fase` horas después y desde ahí vuelve
    # el Δ completo. Desfase de k/10 de Δ (Δ de 7 días); la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
