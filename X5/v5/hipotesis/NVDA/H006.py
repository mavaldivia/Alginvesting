HIPOTESIS = {
    'id': 'H006',
    'activo': 'NVDA',
    'compara_con': 'H005',
    'cambio': '180, 120, 80, 40 y 20 niveles (5 corridas); A en 6 USD, factor_B en 1, pérdida máxima en 50 USD, la ganadora de '
              'H005, y lo demás igual: regenerados cada 24 horas. Los 180 son la ganadora de H005 otra vez.',
    'mecanismo': 'En NVDA N nunca se movió: siempre 180 niveles. El rango visto va de unos 30 a 242 USD, así que 180 niveles '
                 'quedan a 1,2 USD uno del otro cuando A es 6: hay cinco niveles dentro de un solo A. La ganadora de H005 llega '
                 'a 49 OA a la vez, 846 trailing stops que suman +7.225 USD (unos 8,5 cada uno) y 40 cierres por pérdida '
                 'máxima que suman -2.047 USD. Ejemplo: con 40 niveles quedan a 5,3 USD (casi un A) y con 20 a 10,6 USD (más de '
                 'un A), así que las OA no se apilan en el mismo lugar. A cambio hay menos compras (900 con 180) y puede que '
                 'se pierdan las entradas que daban la ganancia. No se sabe si el precio de NVDA, que subió casi todo el '
                 'periodo, premia comprar más veces o menos. Una sola corrida por valor.',
    'comprobacion': 'Los 180 niveles tienen que dar lo mismo que la ganadora de H005 (7.940 USD, peor caída de 22,1 % y '
                    'puntaje 1,000). Cuenta como mejora un N que supere ese puntaje, y vale más si lo hace sin dejar de '
                    'operar (compras y ganancia por operación). Si el ganador queda en 20, la siguiente lo pasa otra vez. Sin '
                    'azar, cada valor es una corrida y no se sabe cuánto es suerte de la grilla.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': '180, 120, 80, 40 o 20 niveles libres, más las OA abiertas', 'inicial': 180, 'rango': (20, 180),
              'opciones': [180, 120, 80, 40, 20]},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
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
