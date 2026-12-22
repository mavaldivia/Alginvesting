HIPOTESIS = {
    'id': 'H001',
    'activo': 'AMZN',
    'compara_con': 'H000',
    'cambio': 'Cantidad de niveles: 40, 50, 60, 90, 120 o 180. El resto queda igual a H000 (grilla equidistante, '
              'regenerada cada 24 horas, A 3 USD, factor_B 0,5 y pérdida máxima 200 USD).',
    'mecanismo': 'En H000 las primeras 12 OA se compraron el 2022-01-04 entre 168,71 y 169,01 USD, o sea, 12 compras '
                 'dentro de 30 centavos. Quedaron abiertas hasta febrero de 2024 y la cuenta casi no operó en esos dos '
                 'años. Ahí están la peor caída (35,2 %) y el 2022 en -1.028 USD. Con 180 niveles, un rango de 120 USD '
                 'deja uno cada 0,7 USD, así que las OA se juntan en una franja angosta. Con 40 niveles quedan cada '
                 '3 USD y las mismas OA cubren más precio. A cambio se compraría menos seguido. Ojo: el primer día el '
                 'rango visto era de 1 USD y con cualquier cantidad los niveles quedan pegados, así que no sé si cambiar '
                 'N alcanza para evitar ese primer atasco.',
    'comprobacion': 'La opción de 180 niveles tiene que dar lo mismo que H000 (4.555 USD, peor caída 35,2 %, puntaje '
                    '0,460). Después, para cada cantidad: valor final, peor caída, puntaje, cuántas compras hace y '
                    'cuántas OA quedan pegadas en 2022. No hay azar: 6 corridas, una por cantidad.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'De 40 a 180 niveles', 'inicial': 180, 'rango': (40, 180),
              'opciones': [40, 50, 60, 90, 120, 180]},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 200 USD', 'inicial': 200.0, 'rango': (200.0, 200.0)},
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
