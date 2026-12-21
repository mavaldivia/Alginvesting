HIPOTESIS = {
    'id': 'H004',
    'activo': 'BTCUSD',
    'compara_con': 'H003',
    'cambio': 'Parámetros rápidos: A en 3, 6 y 12 USD, factor_B en 0,3, 0,5 y 0,7 y pérdida máxima en 150, 250 y 400 USD, '
              'todas las combinaciones (27). Grilla de 180 niveles con Δ de 7 días, como H003, y cada combinación corre '
              '10 desfases de la primera regeneración (los mismos 10 pares de H003).',
    'mecanismo': 'En H003 la peor caída nunca bajó de 78,8 % con ningún Δ: la regla de salida no está protegiendo la '
                 'cuenta. La pérdida máxima corta una posición cuando pierde más de ese monto: con 150 USD corta antes y '
                 'con 400 la deja respirar. A y factor_B son los parámetros del trailing stop: moverlos cambia cuánto '
                 'espacio tiene el stop. No se sabe cuál de los tres pesa más en BTCUSD, ni si se compensan entre ellos, '
                 'así que se prueban juntos y se mira el efecto de cada uno. Cada combinación usa los mismos desfases que '
                 'H003, para que la suerte de la grilla sea la misma al comparar.',
    'comprobacion': 'La combinación A 3, factor_B 0,5 y pérdida máxima 250 tiene que dar lo mismo que los desfases pares '
                    'de H003 con Δ de 7 días (promedio de 10: puntaje -1,141, desvío 0,72; 2.612 USD; peor caída '
                    '83,1 %). Si no calza, la política está mal. Después, para cada decisión, el efecto sobre el '
                    'puntaje y sobre la peor caída. Cuenta como mejora una combinación cuyo promedio supera al de la '
                    'base por más de 2 errores estándar. Amplitud y profundidad: 27 combinaciones por 10 semillas, 270 '
                    'corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'A de 3, 6 o 12 USD', 'inicial': 3.0, 'rango': (3.0, 12.0), 'opciones': [3.0, 6.0, 12.0]},
        'factor_b': {'regla': 'factor_B de 0,3, 0,5 o 0,7', 'inicial': 0.5, 'rango': (0.3, 0.7),
                     'opciones': [0.3, 0.5, 0.7]},
        'perdida_max': {'regla': 'Pérdida máxima de 150, 250 o 400 USD', 'inicial': 250.0, 'rango': (150.0, 400.0),
                        'opciones': [150.0, 250.0, 400.0]},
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
    # el Δ completo. Con 10 semillas el desfase es k·16,8 horas (redondeado hacia abajo), los mismos de las semillas
    # pares de H003; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
