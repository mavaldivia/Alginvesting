HIPOTESIS = {
    'id': 'H009',
    'activo': 'TSLA',
    'compara_con': 'H008',
    'cambio': 'Qué parte de abajo del rango visto ocupan los 180 niveles: el 33, 25, 15 u 8 % del rango, desde el mínimo (4 '
              'corridas). Lo demás igual a la ganadora de H008: A en 18 USD, factor_B en 0,85, pérdida máxima en 200 USD, '
              'regenerados cada 24 horas. La de 33 % es la ganadora de H008 otra vez.',
    'mecanismo': 'En H008 el puntaje subió a medida que los niveles se juntaron abajo (pareja: 1,608, mitad de abajo: 2,840, tercio '
                 'de abajo: 3,710) y el ganador quedó en el tramo más angosto que se probó. Con el tercio hay 135 compras, hasta 26 '
                 'OA a la vez y 5.723 USD, y los cierres por pérdida máxima bajan de 16 a 7 (los de enero de 2022). Ejemplo: con '
                 'el rango visto de 101 a 499 USD, el tercio de abajo va de 101 a 233 y el 15 % va de 101 a 161; como TSLA pasó '
                 'de 249 a fines de 2023, con el 15 % los niveles quedan siempre bajo el precio y casi no se compra desde 2024. '
                 'Con el 25 % pasa desde mediados de 2023. Lo que se gana es no comprar arriba; lo que se pierde son las '
                 'compras de 2024 y 2025, que dieron +2.094 y +1.561 USD. No se sabe dónde se corta. Una sola corrida por tramo.',
    'comprobacion': 'El 33 % tiene que dar lo mismo que la ganadora de H008 (5.723 USD, peor caída de 67,7 % y puntaje 3,710). '
                    'Cuenta como mejora un tramo que supere ese puntaje y siga operando (12 compras al año o más: con 135 '
                    'compras en 5 años son 27, y bajo 60 compras la hipótesis queda sin operar). Mirar compras por año y '
                    'cierres por pérdida máxima. Sin azar, cada tramo es una corrida y no se sabe cuánto es suerte de la grilla.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Hasta 180 niveles distintos: con un tramo angosto dos niveles pueden caer en el mismo precio y queda '
                       'uno', 'inicial': 180, 'rango': (2, 180)},
        'a': {'regla': 'Siempre 18 USD', 'inicial': 18.0, 'rango': (18.0, 18.0)},
        'factor_b': {'regla': 'Siempre 0,85', 'inicial': 0.85, 'rango': (0.85, 0.85)},
        'perdida_max': {'regla': 'Siempre 200 USD', 'inicial': 200.0, 'rango': (200.0, 200.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Parte de abajo del rango visto donde van todos los niveles: tramo_33, tramo_25, tramo_15 o tramo_08, '
                       'el porcentaje del rango que sube desde el mínimo',
              'azar': False, 'semilla': None,
              'opciones': ['tramo_33', 'tramo_25', 'tramo_15', 'tramo_08']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

FRACCION = {'tramo_33': 1.0 / 3.0, 'tramo_25': 0.25, 'tramo_15': 0.15, 'tramo_08': 0.08}


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    forma = niv.tramo(e.minimo, e.minimo + FRACCION[p.d] * (e.maximo - e.minimo))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles)
