HIPOTESIS = {
    'id': 'H007',
    'activo': 'TSLA',
    'compara_con': 'H006',
    'cambio': 'Pérdida máxima en 200, 300, 450 y 700 USD (4 corridas); lo demás igual a la ganadora de H006: A en 18 USD, '
              'factor_B en 0,85, 180 niveles regenerados cada 24 horas. La de 200 es la ganadora de H006 otra vez.',
    'mecanismo': 'En TSLA la pérdida máxima solo se probó hasta 200 (H001, con A en 3: de 75 a 200, y 200 ganó) y nadie la subió. '
                 'En la ganadora de H006 hay 16 cierres por pérdida máxima que suman -3.206 USD contra +3.434 USD de 119 '
                 'trailing stops: lo que ganan los trailing se lo comen los cortes. La pérdida máxima hace dos cosas: corta la '
                 'OA cuando el precio baja ese monto bajo la compra, y fija el tope de OA (0,85 x cuenta / pérdida máxima: '
                 '12 con 200 y 5 con 500 con 3.000 USD). Ejemplo: una OA comprada en 390 en enero de 2022 se corta en 190 con '
                 '200 y en 90 con 300, que el precio no tocó hasta fines de 2022; con 700 casi nunca se corta. A cambio con '
                 'un tope más bajo hay menos OA a la vez y se compra menos. No se sabe si el corte de -200 es lo que '
                 'convierte una caída en pérdida real o si en una acción que se recupera conviene dejarlas correr.',
    'comprobacion': 'La de 200 tiene que dar lo mismo que la ganadora de H006 (2.699 USD, peor caída de 54,1 % y puntaje '
                    '1,261). Cuenta como mejora un valor que supere ese puntaje y opere (si el tope de OA queda en 0, la '
                    'cuenta no compra y el puntaje se infla). Mirar cierres por pérdida máxima, compras y máximo de OA. Si el '
                    'ganador queda en 700, la siguiente lo pasa otra vez. Sin azar, cada valor es una corrida.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 18 USD', 'inicial': 18.0, 'rango': (18.0, 18.0)},
        'factor_b': {'regla': 'Siempre 0,85', 'inicial': 0.85, 'rango': (0.85, 0.85)},
        'perdida_max': {'regla': 'Pérdida máxima de 200, 300, 450 o 700 USD', 'inicial': 200.0,
                        'rango': (200.0, 700.0), 'opciones': [200.0, 300.0, 450.0, 700.0]},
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
