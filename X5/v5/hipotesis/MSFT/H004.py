HIPOTESIS = {
    'id': 'H004',
    'activo': 'MSFT',
    'compara_con': 'H003',
    'cambio': '8, 6, 4, 3 y 2 niveles (5 corridas); pérdida máxima fija en 270, A en 3, factor_B en 0,5 y lo demás igual a '
              'H003. Los 8 son la ganadora de H003 otra vez.',
    'mecanismo': 'En H003 el mejor puntaje fue con 8 niveles, lo menos que se probó (8 a 40): 0,540 contra 0,426 con 40, y la '
                 'peor caída bajó de 34,9 % a 16,3 %. A cambio el valor final bajó de 4.425 a 3.518 USD, y la ganancia de '
                 'cada año se achicó (2023 de 1.176 a 528). Con 8 niveles hubo 168 compras y nunca más de 8 OA, o sea que '
                 'N es el tope de OA, porque las OA cuentan dentro de N. Los 166 cierres fueron todos por trailing stop, '
                 '+569 USD, unos 3,4 cada uno. Con el rango visto de unos 340 USD, 8 niveles quedan a 49 USD uno del otro y '
                 '4 a 114 USD. No se sabe dónde se acaba: el valor final baja a cada paso y la caída también, y el puntaje '
                 'depende de cuánto pesa cada una. Puede que con 2 o 3 niveles casi no se compre.',
    'comprobacion': 'Los 8 niveles tienen que dar lo mismo que la ganadora de H003 (3.518 USD, peor caída de 16,3 % y puntaje '
                    '0,540). Cuenta como mejora un N que supere ese puntaje. Si el ganador vuelve a quedar en el borde (2 '
                    'niveles), ya no hay más para bajar y la siguiente cambia de familia. Mirar compras y máximo de OA. Sin '
                    'azar, cada valor es una corrida y no se sabe cuánto es suerte de la grilla.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': '8, 6, 4, 3 o 2 niveles', 'inicial': 8, 'rango': (2, 8), 'opciones': [8, 6, 4, 3, 2]},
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
