HIPOTESIS = {
    'id': 'H003',
    'activo': 'NVDA',
    'compara_con': 'H002',
    'cambio': 'A en 4, 5, 6, 8 y 12 USD y factor_B en 0,3, 0,5 y 0,7, todas las combinaciones (15 corridas); pérdida máxima '
              'fija en 50 USD, la ganadora de H002, y lo demás igual: 180 niveles regenerados cada 24 horas.',
    'mecanismo': 'En H001 la mejor A fue 4, que era lo más alto que se probó (0,6 a 4), y en H002 se dejó quieta para mirar '
                 'la pérdida máxima. Queda pendiente pasar ese borde. La pérdida máxima ganó con 50 USD (puntaje 0,740 contra '
                 '-0,198 con 200) y es un valor de adentro: 40 y 60 puntúan menos. Con 50 los cierres por pérdida máxima son '
                 '47 y suman -2.377 USD, y los 1.464 trailing stops suman +6.473 USD, o sea unos 4,4 USD cada uno. Con A más '
                 'grande cada ganancia debería ser mayor, a costa de menos compras (1.525 con A 4), y factor_B cambia cuánto '
                 'se acerca el stop al precio. El precio pasó de 12 a 230 USD, así que A de 4 es mucho en 2022 y poco en '
                 '2026; no se sabe si A y factor_B se compensan entre ellos.',
    'comprobacion': 'La combinación A 4 y factor_B 0,5 tiene que dar lo mismo que la ganadora de H002 con 50 USD (6.931 USD, '
                    'peor caída de 24,1 % y puntaje 0,740). Cuenta como mejora una combinación que supere ese puntaje. Si '
                    'el ganador queda en el borde de lo probado (A 12 o factor_B 0,7), la siguiente lo pasa otra vez. Sin '
                    'azar, cada combinación es una corrida y no se sabe cuánto es suerte de la grilla.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'A de 4, 5, 6, 8 o 12 USD', 'inicial': 4.0, 'rango': (4.0, 12.0),
              'opciones': [4.0, 5.0, 6.0, 8.0, 12.0]},
        'factor_b': {'regla': 'factor_B de 0,3, 0,5 o 0,7', 'inicial': 0.5, 'rango': (0.3, 0.7), 'opciones': [0.3, 0.5, 0.7]},
        'perdida_max': {'regla': 'Siempre 50 USD', 'inicial': 50.0, 'rango': (50.0, 50.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Grilla equidistante entre el mínimo y el máximo vistos', 'azar': False, 'semilla': None},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles)
