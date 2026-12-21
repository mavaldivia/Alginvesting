HIPOTESIS = {
    'id': 'H007',
    'activo': 'BTCUSD',
    'compara_con': 'H006',
    'cambio': 'Δ de 24 horas, 3, 7, 14 y 30 días con la mejor de H006 (40 niveles en grilla pareja en dólares, A 3, '
              'factor_B 0,5, pérdida máxima 400), con los mismos 10 desfases.',
    'mecanismo': 'En H003 (180 niveles y pérdida máxima 250) ganaron 7 y 14 días, y perdieron 24 horas, 3 y 30 días. '
                 'Ahora hay 40 niveles y pérdida máxima 400, y el mejor Δ puede ser otro. Con el mínimo visto en 20.000 y '
                 'el máximo en 100.000, 40 niveles dejan uno cada 2.000 USD: regenerar cada 24 horas mueve la grilla '
                 'poco respecto del precio, y cada 30 días la deja atrasada. No se sabe si con 40 niveles conviene '
                 'regenerar más seguido o menos. En H003 la diferencia entre 7 y 14 días no se distinguía de la suerte.',
    'comprobacion': 'Δ de 7 días tiene que dar lo mismo que la ganadora de H006 (promedio de 10 desfases: puntaje -0,044, '
                    '4.956 USD, peor caída 54,2 %, 2.220 compras). Si no calza, la política está mal. Para cada Δ: '
                    'promedio y desvío contra 7 días. Mejora si la diferencia pasa de 2 errores estándar. 5 Δ por 10 '
                    'semillas, 50 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles', 'inicial': 40, 'rango': (40, 40)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 400 USD', 'inicial': 400.0, 'rango': (400.0, 400.0)},
        'delta_h': {'regla': 'Cada 24 horas, 3, 7, 14 o 30 días; la primera vez se espera entre 1 hora y Δ según el '
                             'desfase',
                    'inicial': 168.0, 'rango': (1.0, 720.0), 'opciones': [24.0, 72.0, 168.0, 336.0, 720.0]},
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
    # el Δ completo. Con cada Δ el desfase es k/10 de Δ; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
