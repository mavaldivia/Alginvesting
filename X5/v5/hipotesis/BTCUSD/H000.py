HIPOTESIS = {
    'id': 'H000',
    'activo': 'BTCUSD',
    'compara_con': None,
    'cambio': 'Referencia: grilla equidistante de 180 niveles entre el mínimo y el máximo vistos, regenerada cada 24 horas, '
              'con los parámetros de la demo fijos en el tiempo.',
    'mecanismo': 'Con los niveles repartidos parejo el precio siempre pasa cerca de alguno. Sin ningún ajuste en el tiempo, '
                 'se mide lo que rinde la receta de la demo tal cual.',
    'comprobacion': 'Valor final y peor caída de la cuenta, y en qué años gana y en cuáles pierde. Es la base contra la '
                    'que se comparan H001 en adelante.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 250 USD', 'inicial': 250.0, 'rango': (250.0, 250.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Grilla equidistante entre el mínimo y el máximo vistos', 'azar': False, 'semilla': None},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(HIPOTESIS['reglas']['n']['inicial'], e.minimo, e.maximo, oa=e.niveles_oa).niveles)
