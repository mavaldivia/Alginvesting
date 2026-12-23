HIPOTESIS = {
    'id': 'H006',
    'activo': 'ETHUSD',
    'compara_con': 'H005',
    'cambio': 'Pérdida máxima en 500, 600, 750, 1.000, 1.500 y 2.000 USD (6 corridas); lo demás igual a la mejor de H005: '
              'grilla de 180 niveles regenerada cada 24 horas, A en 6 USD y factor_B en 0,2. La de 500 es la ganadora de '
              'H005 otra vez.',
    'mecanismo': 'En H005 el valor final subió de 1.089 a 2.415 USD al pasar la pérdida máxima de 200 a 500, y la peor '
                 'caída bajó de 66,5 % a 29,7 %. Las compras cayeron de 382 a 65 y el máximo de OA a la vez de 7 a 3: con '
                 'el corte tan lejos casi no se corta, así que casi no se vuelve a comprar, y se paga menos spread (5 USD '
                 'contra 77). La mejor quedó en 500, el borde de lo probado, y la regla pide pasarlo. Con 1.000 USD una OA '
                 'aguanta caer casi un tercio de la cuenta de 3.000 antes de cortarse: si el precio vuelve, se salva; si '
                 'no, un solo corte se come el resultado de varios meses. Desde algún punto el corte deja de existir en la '
                 'práctica (con 2.000 USD casi nunca se alcanza) y la cuenta queda expuesta a la caída del precio. No se '
                 'sabe dónde cae ese punto en ETHUSD, y el tramo que se mira tiene un solo año grande de caída (2022).',
    'comprobacion': 'La de 500 tiene que dar lo mismo que la ganadora de H005 (2.415 USD y peor caída de 29,7 %); si no '
                    'calza, la política está mal. Para cada valor, mirar si la peor caída sube y si aparece alguna cuenta '
                    'quemada con 1.500 o 2.000. Cuenta como mejora una pérdida máxima que suba el puntaje contra H005 '
                    '(0,078). Si la ganadora cae en 2.000, el borde de este tramo, la siguiente la sigue desafiando. No '
                    'hay azar: cada valor es una corrida y no se sabe cuánto de la diferencia es suerte de la grilla.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Pérdida máxima de 500, 600, 750, 1.000, 1.500 o 2.000 USD', 'inicial': 500.0,
                        'rango': (500.0, 2000.0), 'opciones': [500.0, 600.0, 750.0, 1000.0, 1500.0, 2000.0]},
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
