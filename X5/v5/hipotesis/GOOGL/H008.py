HIPOTESIS = {
    'id': 'H008',
    'activo': 'GOOGL',
    'compara_con': 'H007',
    'cambio': 'Cada cuánto se regeneran los niveles: 24 horas, 3, 7, 14 o 30 días (5 corridas). Lo demás igual a la ganadora de '
              'H007: A en 3 USD, factor_B en 0,5, pérdida máxima en 130 USD, 180 niveles con el 80 % en la banda del 10 % bajo '
              'el precio y el otro 20 % parejo en todo el rango. Los 14 días son la ganadora de H007 otra vez.',
    'mecanismo': 'Los 14 días salieron de H004, cuando los niveles eran una grilla pareja entre el mínimo y el máximo. Con la '
                 'banda angosta pegada al precio la cuenta cambia: los niveles se arman con el precio de ese día y quedan '
                 'quietos las dos semanas siguientes. Ejemplo: con el precio en 300 USD, la banda va de 270 a 300; si en 14 '
                 'días baja a 255, el 80 % de los niveles quedó sobre el precio y no compra nada hasta la siguiente '
                 'regeneración, solo el 20 % parejo. Con Δ de 3 días la banda se corre antes y el precio de 255 vuelve a '
                 'tener niveles encima. Pero el costo es que cada regeneración cambia de lugar las órdenes en espera (OE), y '
                 'en H004 con la grilla pareja Δ largo ganó. No se sabe cuál pesa más con la banda. Una sola corrida por Δ '
                 'y un solo camino de precios.',
    'comprobacion': 'Los 14 días tienen que dar lo mismo que la ganadora de H007 (8.159 USD, peor caída de 51,0 % y puntaje '
                    '1,252); si no calza, la política está mal. Cuenta como mejora un Δ que supere ese puntaje y siga '
                    'operando. Mirar compras, máximo de OA y 2022 (-1.144 USD en H007). Si el ganador queda en 30 días, la '
                    'siguiente lo pasa otra vez; si queda en 24 horas, no hay más abajo porque la regeneración es una vez al '
                    'día de sesión.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Hasta 180 niveles distintos: con una banda angosta dos niveles pueden caer en el mismo precio y queda '
                       'uno', 'inicial': 180, 'rango': (2, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 130 USD', 'inicial': 130.0, 'rango': (130.0, 130.0)},
        'delta_h': {'regla': 'Cada 24 horas, 3, 7, 14 o 30 días', 'inicial': 336.0, 'rango': (24.0, 720.0),
                    'opciones': [24.0, 72.0, 168.0, 336.0, 720.0]},
        'd': {'regla': 'El 80 % de los niveles en la banda del 10 % bajo el precio y el 20 % parejo en todo el rango',
              'azar': False, 'semilla': None},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = 0.10


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((0.8, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (0.2, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles)
