HIPOTESIS = {
    'id': 'H003',
    'activo': 'BTCUSD',
    'compara_con': 'H001',
    'cambio': 'La grilla de H001 con cinco Δ (24 horas, 3, 7, 14 y 30 días), cada uno corrido 20 veces con la primera '
              'regeneración desfasada: 0, 1/20, 2/20... de Δ. Lo demás igual a H001.',
    'mecanismo': 'La grilla no tiene semilla, pero sí tiene suerte: depende de a qué hora cae cada regeneración. Con '
                 'Δ de 7 días, un desfase de 8 horas corre todas las regeneraciones 8 horas más tarde, y cada grilla se '
                 'arma con otro mínimo y máximo visto. Si H001 (desfase 0) queda en la punta alta de sus 20 desfases, '
                 'parte de su ventaja sobre H000 fue suerte. Con los cinco Δ juntos se ve además si alguno gana aun '
                 'descontando esa suerte. No se sabe todavía cuánto pesa.',
    'comprobacion': 'El desfase 0 con Δ de 7 días tiene que dar lo mismo que H001 (4.135 USD y 78,9 % de peor caída); '
                    'si no calza, la política está mal. Por cada Δ: promedio y desvío de los 20 desfases. Se compara el '
                    'promedio de 7 días con H001 y el de 24 horas con H000 (1.091 USD). Si la diferencia entre dos Δ es '
                    'menor que el desvío de cada uno, no se distinguen de la suerte. Amplitud y profundidad a la vez: '
                    '5 combinaciones por 20 semillas, 100 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 250 USD', 'inicial': 250.0, 'rango': (250.0, 250.0)},
        'delta_h': {'regla': 'Cada 24 horas, 3, 7, 14 o 30 días; la primera vez se espera entre 1 hora y Δ según el desfase',
                    'inicial': 168.0, 'rango': (1.0, 720.0), 'opciones': [24.0, 72.0, 168.0, 336.0, 720.0]},
        'd': {'regla': 'Grilla equidistante entre el mínimo y el máximo vistos. No hay azar en los niveles: la semilla '
                       'de cada corrida (0 a 19) solo fija el desfase de la primera regeneración',
              'azar': True, 'semilla': 0, 'semillas': 20},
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
    # el Δ completo. La semilla 0 no desfasa nada y debe dar lo mismo que H001.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
