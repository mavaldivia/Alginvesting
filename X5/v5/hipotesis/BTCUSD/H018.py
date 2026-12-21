HIPOTESIS = {
    'id': 'H018',
    'activo': 'BTCUSD',
    'compara_con': 'H017',
    'cambio': 'Cuánta pendiente tiene el tramo entre la mitad del precio y el precio: suave (peso t + 0,5), la ganadora '
              'de H017 (peso t + 0,1), fuerte (t² + 0,05) y extrema (t⁴ + 0,02), donde t va de 0 en la mitad del precio '
              'a 1 en el precio. El 80 % de los niveles va en el tramo y el resto pareja. Lo demás igual a H017 (40 '
              'niveles, A 3, factor_B 0,2, pérdida máxima 400, Δ de 5 días), con los mismos 30 desfases.',
    'mecanismo': 'En H017, más niveles cerca del precio le ganó al parejo por 0,052 y al revés perdió 0,235: la '
                 'pendiente ayuda en un sentido y pega fuerte en el otro. Digamos precio 60.000 y 32 niveles en el tramo '
                 '30.000 a 60.000: con peso t + 0,1 el nivel más cercano al precio queda a unos 500 USD; con t⁴ + 0,02 '
                 'a unos 150 USD, y casi todos los niveles en el último 30 % del tramo. Cerca del precio el stop de '
                 'una compra se alcanza antes y las OE se llenan más seguido: más rotación y más compras. No se sabe '
                 'si hay un punto donde pasar de más rotación a más exposición empiece a costar caída, ni si el '
                 'efecto de más compras se agota. En H017 las compras subieron 28 % y la caída solo 1,3 puntos; la '
                 'corrida guardada tuvo 8 puntos más, así que hay que mirar el promedio y no una corrida.',
    'comprobacion': 'La opción "creciente" tiene que dar lo mismo que la opción creciente de H017, semilla por semilla '
                    '(promedio de 30: puntaje 0,322, 7.336 USD, 2.774 compras). Si no calza, la política está mal. Para '
                    'cada otra opción, promedio y error estándar de las 30 semillas contra "creciente" (pareado, misma '
                    'semilla): mejora si la diferencia pasa de 2 errores estándar. Además, compras, OA a la vez y peor '
                    'caída promedio. 4 opciones por 30 semillas, 120 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles', 'inicial': 40, 'rango': (40, 40)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 400 USD', 'inicial': 400.0, 'rango': (400.0, 400.0)},
        'delta_h': {'regla': 'Cada 5 días; la primera vez se espera entre 1 hora y 5 días según el desfase',
                    'inicial': 120.0, 'rango': (1.0, 120.0)},
        'd': {'regla': '80 % de los niveles entre la mitad del precio y el precio, con más peso cerca del precio '
                       '(suave, creciente, fuerte o extrema); el resto pareja entre el mínimo y el máximo vistos. No '
                       'hay azar en los niveles: la semilla de cada corrida (0 a 29) solo fija el desfase de la '
                       'primera regeneración',
              'azar': True, 'semilla': 0, 'semillas': 30,
              'opciones': ['suave', 'creciente', 'fuerte', 'extrema']},
    },
}

import numpy as np

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']


def _peso(perfil, t):
    # t va de 0 (la mitad del precio) a 1 (el precio). El piso deja algo de peso en el extremo menos denso.
    if perfil == 'suave':
        return t + 0.5
    if perfil == 'creciente':
        return t + 0.1
    if perfil == 'fuerte':
        return t ** 2 + 0.05
    if perfil == 'extrema':
        return t ** 4 + 0.02
    raise ValueError(f'perfil desconocido: {perfil}')


def _tramo(perfil, precio):
    def forma(p):
        t = np.clip((p - 0.5 * precio) / (0.5 * precio), 0.0, 1.0)
        return np.where((p >= 0.5 * precio) & (p <= precio), _peso(perfil, t), 0.0)
    return forma


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    forma = niv.mezcla((0.8, _tramo(p.d, e.precio)), (0.2, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles
    # Sin niveles puestos todavía es la primera regeneración: la siguiente cae `fase` horas después y desde ahí vuelve
    # el Δ completo. Desfase de k/30 de Δ, como en H015 a H017; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
