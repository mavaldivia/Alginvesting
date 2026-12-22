HIPOTESIS = {
    'id': 'H002',
    'activo': 'AMZN',
    'compara_con': 'H000',
    'cambio': 'Pérdida máxima en 60, 75, 90, 110, 140, 170 y 200 USD (7 corridas); lo demás igual a H000: grilla de 180 '
              'niveles regenerada cada 24 horas, A en 3 y factor_B en 0,5. La de 200 es H000 otra vez.',
    'mecanismo': 'H001 mostró que la cantidad de niveles casi no mueve el problema: con 40 o con 180 el 2022 queda entre '
                 '-1.005 y -1.028 USD y la peor caída en 35 %. Las 12 OA del primer día (cerca de 169) siguen abiertas hasta '
                 '2024 y el tope no deja comprar nada más, con el precio en 82 a fines de 2022. Ejemplo: con pérdida máxima '
                 '75, una OA comprada en 169 se corta en 94 y deja el cupo libre para comprar abajo; con 200 nunca se '
                 'corta. Además, con una pérdida máxima menor caben más OA, porque el tope depende de ella. No se sabe si lo '
                 'que se gana operando en 2022 y 2023 paga las pérdidas de los cortes.',
    'comprobacion': 'La de 200 USD tiene que dar lo mismo que H000 (4.555 USD, peor caída 35,2 %, puntaje 0,460). Después, '
                    'para cada valor, valor final, peor caída, máximo de OA, cuántas OC salen por pérdida máxima y cuánto '
                    'suman, y cómo salen 2022 y 2023. Sin azar, cada valor es una sola corrida: no se sabe cuánto es suerte.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 60, 75, 90, 110, 140, 170 o 200 USD', 'inicial': 200.0,
                        'rango': (60.0, 200.0), 'opciones': [60.0, 75.0, 90.0, 110.0, 140.0, 170.0, 200.0]},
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
