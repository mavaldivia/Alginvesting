HIPOTESIS = {
    'id': 'H003',
    'activo': 'MSFT',
    'compara_con': 'H002',
    'cambio': '40, 30, 20, 12 y 8 niveles (5 corridas); pérdida máxima fija en 270, A en 3, factor_B en 0,5 y lo demás igual '
              'a H002. Los 40 son la ganadora de H002 otra vez.',
    'mecanismo': 'En H002 el mejor puntaje fue con 40 niveles, que es lo menos que se probó (40 a 180): 0,426 contra -0,036 '
                 'con 180, y bajó la peor caída de 53,3 % a 34,9 %. Mientras menos niveles, más separados quedan y menos '
                 'compras se apilan: con 40 hubo 503 compras y a lo más 12 OA a la vez, con 180 hubo 586 y 14. Ejemplo: con '
                 'el rango visto de unos 340 USD, 40 niveles quedan a 8,7 USD uno del otro, 20 a 18 USD y 8 a 49 USD. No se '
                 'sabe dónde se acaba la mejora: puede que con muy pocos niveles el precio pase de largo entre uno y otro y '
                 'casi no se compre. Los cierres de la ganadora fueron todos por trailing stop (495, +1.798 USD) y ninguno '
                 'por pérdida máxima.',
    'comprobacion': 'Los 40 niveles tienen que dar lo mismo que la ganadora de H002 (4.425 USD, peor caída de 34,9 % y '
                    'puntaje 0,426). Cuenta como mejora un N que supere ese puntaje. Si el ganador vuelve a quedar en el '
                    'borde (8 niveles), la siguiente lo pasa otra vez. Mirar compras y máximo de OA a la vez. Sin azar, '
                    'cada valor es una corrida y no se sabe cuánto es suerte de la grilla.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': '40, 30, 20, 12 u 8 niveles', 'inicial': 40, 'rango': (8, 40),
              'opciones': [40, 30, 20, 12, 8]},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 270 USD', 'inicial': 270.0, 'rango': (270.0, 270.0)},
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
