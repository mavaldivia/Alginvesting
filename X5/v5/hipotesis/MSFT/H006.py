HIPOTESIS = {
    'id': 'H006',
    'activo': 'MSFT',
    'compara_con': 'H005',
    'cambio': 'Pérdida máxima en 270, 400, 600 y 900 USD (4 corridas); 2 niveles libres, A en 6 USD, factor_B en 0,5, la '
              'ganadora de H005, y lo demás igual: regenerados cada 24 horas. La de 270 es la ganadora de H005 otra vez.',
    'mecanismo': 'En MSFT la pérdida máxima solo se probó hasta 270 (H001: de 100 a 270, y 270 ganó, lo más alto) y nadie la '
                 'subió después. Con 2 niveles la cuenta casi no opera: unas 40 compras en 4,5 años, y todos los cierres de las '
                 'H003 y H004 fueron por trailing stop, ninguno por pérdida máxima. Entonces la pérdida máxima solo pesa en '
                 'el tope de OA (0,85 x cuenta / pérdida máxima por lote: 9 con 270 y 2 con 900 con 3.000 USD). Con 2 niveles '
                 'ya hay a lo más 2 a 3 OA a la vez, así que el tope casi no se toca y subir la pérdida máxima no debería '
                 'cambiar nada hasta que el tope baje de 3. Es justo lo que se quiere comprobar: si con 600 (4 OA) o 900 (2 '
                 'OA) sigue igual, la familia no tiene efecto con 2 niveles; si cae, el tope ya pesa. Una sola corrida por '
                 'valor y se cuida que no llegue a 0 OA.',
    'comprobacion': 'La de 270 tiene que dar lo mismo que la ganadora de H005 (3.081 USD, peor caída de 1,4 % y puntaje '
                    '0,700). Cuenta como mejora un valor que supere ese puntaje y opere (compras sobre cero). Si todos dan lo '
                    'mismo, la familia no mueve nada con 2 niveles y la siguiente cambia de familia. Mirar compras y máximo de '
                    'OA. Sin azar, cada valor es una corrida.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 2 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 2, 'rango': (2, 12)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 270, 400, 600 o 900 USD', 'inicial': 270.0, 'rango': (270.0, 900.0),
                        'opciones': [270.0, 400.0, 600.0, 900.0]},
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
