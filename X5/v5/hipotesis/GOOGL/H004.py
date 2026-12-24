HIPOTESIS = {
    'id': 'H004',
    'activo': 'GOOGL',
    'compara_con': 'H002',
    'cambio': 'Cada cuánto se regeneran los niveles: 24 horas, 3, 7, 14 o 30 días (5 corridas). Lo demás igual a la ganadora '
              'de H002: A en 3 USD, factor_B en 0,5, pérdida máxima en 130 USD, 180 niveles en grilla. Las 24 horas son '
              'la ganadora de H002 otra vez.',
    'mecanismo': 'En GOOGL Δ nunca se movió: siempre 24 horas. La ganadora de H002 compra 1.142 veces en 4,5 años y casi todo '
                 'sale por trailing stop (1.102 cierres que suman +4.927 USD, unos 4,5 cada uno); los 7 cierres por '
                 'pérdida máxima de 2026 suman -911 USD. Con la grilla regenerada cada día, los niveles se mueven con el '
                 'mínimo y el máximo vistos y la orden en espera (OE) se cambia de lugar casi todos los días. Ejemplo: con el '
                 'rango de 322 USD de 2026 y 180 niveles, uno cada 1,8 USD; si el máximo sube 2 USD, todos los niveles se '
                 'corren 1 USD. Con Δ de 7 días se corren una vez a la semana y las OE quedan quietas entre medio. No se sabe '
                 'si eso es mejor o peor: puede que dejar los niveles quietos pierda los que sirven cuando el precio se '
                 'mueve, o que el movimiento diario sea solo ruido. Las 24 horas son el punto de comparación.',
    'comprobacion': 'Las 24 horas tienen que dar lo mismo que la ganadora de H002 (5.078 USD, peor caída de 43,9 % y '
                    'puntaje 0,246); si no calza, la política está mal. Para cada Δ: compras, máximo de OA y cierres por '
                    'pérdida máxima. Cuenta como mejora un Δ que supere ese puntaje. Si el ganador queda en 30 días, la '
                    'siguiente lo pasa otra vez. Sin azar, cada Δ es una corrida y no se sabe cuánto es suerte.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 130 USD', 'inicial': 130.0, 'rango': (130.0, 130.0)},
        'delta_h': {'regla': 'Cada 24 horas, 3, 7, 14 o 30 días', 'inicial': 24.0, 'rango': (24.0, 720.0),
                    'opciones': [24.0, 72.0, 168.0, 336.0, 720.0]},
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
