HIPOTESIS = {
    'id': 'H006',
    'activo': 'ANT',
    'compara_con': 'H004',
    'cambio': 'Cada cuánto se regeneran los niveles: 3, 6, 24 horas, 3 o 7 días (5 corridas). Lo demás igual a la ganadora de '
              'H004: A en 1,5 USD, factor_B en 0,75, pérdida máxima en 550 USD, 180 niveles en grilla pareja. La de 24 horas es '
              'la ganadora de H004 otra vez.',
    'mecanismo': 'En ANT los niveles se regeneraron siempre cada 24 horas (H000 a H005): nunca se movió Δ. En los 32 días el '
                 'precio va de 96 a 144 USD (+50 %), así que el máximo visto sube casi cada día y la grilla de 180 niveles se '
                 'corre hacia arriba con él. En H004 hay 193 compras, 188 trailing stops que suman +338 USD (1,8 cada uno), '
                 'ninguno por pérdida máxima y hasta 17 OA a la vez. Ejemplo: con Δ de 7 días la grilla se arma 4 veces en '
                 'todo el periodo y los niveles quedan por debajo del precio que subió, así que compra menos; con Δ de 3 '
                 'horas se rearma 10 veces al día y cada vela nueva tiene niveles justo bajo el precio, así que compra más. No '
                 'se sabe si una grilla que sigue al precio más de cerca ayuda o hace comprar de más. Son solo 32 días y un '
                 'camino de precios: una corrida por Δ.',
    'comprobacion': 'La de 24 horas tiene que dar lo mismo que la ganadora de H004 (3.310 USD, peor caída de 4,2 % y puntaje '
                    '0,806). Cuenta como mejora un Δ que supere ese puntaje y siga operando (12 compras al año o más; con 32 '
                    'días son 2). Si el ganador queda en 3 horas o en 7 días, la siguiente lo pasa otra vez. Sin azar, cada Δ '
                    'es una corrida y no se sabe cuánto es suerte.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 1,5 USD', 'inicial': 1.5, 'rango': (1.5, 1.5)},
        'factor_b': {'regla': 'Siempre 0,75', 'inicial': 0.75, 'rango': (0.75, 0.75)},
        'perdida_max': {'regla': 'Siempre 550 USD', 'inicial': 550.0, 'rango': (550.0, 550.0)},
        'delta_h': {'regla': 'Cada 3, 6 o 24 horas, 3 o 7 días', 'inicial': 24.0, 'rango': (3.0, 168.0),
                    'opciones': [3.0, 6.0, 24.0, 72.0, 168.0]},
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
