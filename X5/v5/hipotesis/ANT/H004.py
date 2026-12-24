HIPOTESIS = {
    'id': 'H004',
    'activo': 'ANT',
    'compara_con': 'H003',
    'cambio': 'factor_B en 0,2, 0,35, 0,5, 0,75 y 1 (5 corridas); pérdida máxima fija en 550 USD, la ganadora de H003, y lo '
              'demás igual: A en 1,5, grilla de 180 niveles regenerada cada 24 horas. La de 0,5 es la ganadora de H003 otra '
              'vez.',
    'mecanismo': 'La pérdida máxima ya quedó adentro de lo probado: 550 gana (0,681) y 400, 800 y 1.200 van muy cerca (0,649, '
                 '0,657 y 0,636), con la peor caída casi igual (4 a 5 %). Esa familia está casi plana y lo que baja es el '
                 'valor final (de 3.419 a 3.143 USD). factor_B nunca se movió en ANT: siempre 0,5 con A en 1,5, o sea B de '
                 '0,75 USD. factor_B es una proporción de A entre 0 y 1: con 0,2 el stop queda a 0,3 USD del precio y '
                 'con 1 queda a 1,5, justo en el precio de compra cuando el stop parte. En H003 los 181 cierres fueron todos '
                 'por trailing stop, con 1,72 USD de ganancia media. Un B más chico asegura la ganancia antes pero se activa '
                 'por ruido (el piso de 0,25 USD es para no saturar a MT5); uno más grande deja respirar al precio. No se sabe '
                 'cuál pesa más aquí. Son 32 días y un solo camino de precios, así que una diferencia chica puede ser suerte.',
    'comprobacion': 'La de 0,5 tiene que dar lo mismo que la ganadora de H003 (3.284 USD, peor caída de 4,2 % y puntaje '
                    '0,681). Cuenta como mejora un valor que supere ese puntaje. Si la diferencia entre valores es menos de '
                    '50 USD de valor final y menos de un punto de caída, no se separa de la suerte y la siguiente repite la '
                    'mejor con niveles al azar y 10 semillas o más. Si el ganador queda en 1, ahí se queda. Sin azar, cada '
                    'valor es una corrida.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 1,5 USD', 'inicial': 1.5, 'rango': (1.5, 1.5)},
        'factor_b': {'regla': 'factor_B de 0,2, 0,35, 0,5, 0,75 o 1', 'inicial': 0.5, 'rango': (0.2, 1.0),
                     'opciones': [0.2, 0.35, 0.5, 0.75, 1.0]},
        'perdida_max': {'regla': 'Siempre 550 USD', 'inicial': 550.0, 'rango': (550.0, 550.0)},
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
