HIPOTESIS = {
    'id': 'H008',
    'activo': 'TSLA',
    'compara_con': 'H006',
    'cambio': 'Cómo se reparten los 180 niveles entre el mínimo y el máximo vistos: pareja en dólares, pareja en porcentaje, todos '
              'en la mitad de abajo del rango o todos en el tercio de abajo (4 corridas). Lo demás igual a la ganadora de H006: '
              'A en 18 USD, factor_B en 0,85, pérdida máxima en 200 USD, regenerados cada 24 horas. La pareja en dólares es la '
              'ganadora de H006 otra vez.',
    'mecanismo': 'En TSLA el reparto de los niveles nunca se movió: siempre pareja en dólares, y la propia memoria (L006) dice '
                 'que lo que falta mirar es una forma que no apile OA el primer día ni cerca de máximos. En la ganadora de H006 '
                 'hay 16 cierres por pérdida máxima que suman -3.206 USD: 7 son las OA del 4 de enero de 2022 compradas cerca de '
                 '390 con un día de velas, y 5 son de febrero y marzo de 2025 compradas cerca de 470. El precio de TSLA va de '
                 '101 a 499 USD; con 180 niveles parejos en ese rango queda uno cada 2,2 USD, igual de denso a 470 que a 110. '
                 'Ejemplo: con los niveles en el tercio de abajo del rango (101 a 233) no hay ningún nivel sobre 233 y esas '
                 'compras de 390 y 470 no existen, pero tampoco se compra nada mientras el precio está arriba (casi todo 2024 '
                 'a 2026). Pareja en porcentaje los deja a 0,6 % uno del otro y pone menos arriba. No se sabe si lo que se '
                 'evita pierde más de lo que lo que se deja de comprar ganaba. Una sola corrida por forma.',
    'comprobacion': 'La pareja en dólares tiene que dar lo mismo que la ganadora de H006 (2.699 USD, peor caída de 54,1 % y '
                    'puntaje 1,608). Cuenta como mejora una forma que supere ese puntaje y siga operando (12 compras al año o '
                    'más). Mirar cierres por pérdida máxima (los 16 de H006), compras, máximo de OA y 2022. Sin azar, cada forma '
                    'es una corrida y no se sabe cuánto es suerte de la grilla.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Hasta 180 niveles distintos: con una forma que junta niveles en un tramo angosto, dos pueden caer en el '
                       'mismo precio y queda uno', 'inicial': 180, 'rango': (2, 180)},
        'a': {'regla': 'Siempre 18 USD', 'inicial': 18.0, 'rango': (18.0, 18.0)},
        'factor_b': {'regla': 'Siempre 0,85', 'inicial': 0.85, 'rango': (0.85, 0.85)},
        'perdida_max': {'regla': 'Siempre 200 USD', 'inicial': 200.0, 'rango': (200.0, 200.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Reparto de los niveles: uniforme (pareja en dólares), porcentaje (pareja en porcentaje), mitad_abajo '
                       '(todos en la mitad de abajo del rango visto) o tercio_abajo (todos en el tercio de abajo)',
              'azar': False, 'semilla': None,
              'opciones': ['uniforme', 'porcentaje', 'mitad_abajo', 'tercio_abajo']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def _forma(nombre, e):
    if nombre == 'uniforme':
        return niv.uniforme
    if nombre == 'porcentaje':
        return lambda x: 1.0 / x
    if nombre == 'mitad_abajo':
        return niv.tramo(e.minimo, e.minimo + 0.5 * (e.maximo - e.minimo))
    if nombre == 'tercio_abajo':
        return niv.tramo(e.minimo, e.minimo + (e.maximo - e.minimo) / 3.0)
    raise ValueError(f'reparto desconocido: {nombre}')


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=_forma(p.d, e), oa=e.niveles_oa).niveles)
