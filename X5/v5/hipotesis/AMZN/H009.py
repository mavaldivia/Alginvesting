HIPOTESIS = {
    'id': 'H009',
    'activo': 'AMZN',
    'compara_con': 'H008',
    'cambio': 'Cada cuánto se regeneran los niveles: 24 horas, 3, 7, 14 o 30 días (5 corridas). Lo demás igual a la ganadora de '
              'H008: A en 3 USD, factor_B en 0,5, pérdida máxima en 140 USD, 180 niveles con el 80 % en la banda del 10 % bajo '
              'el precio y el otro 20 % parejo en todo el rango. Las 24 horas son la ganadora de H008 otra vez.',
    'mecanismo': 'En AMZN Δ nunca se movió: siempre 24 horas, desde la receta de la demo. Con la banda del 10 % pegada al precio '
                 'hay 1.739 compras y hasta 60 OA a la vez, y cada día los niveles se corren con el precio. Ejemplo: con el '
                 'precio en 230 USD, la banda va de 207 a 230 y 144 niveles quedan a 0,16 USD uno del otro; si al día '
                 'siguiente el precio sube 3 USD, toda la banda sube 3 USD y las órdenes en espera (OE) se cambian de lugar. '
                 'Con Δ de 7 días las OE quedan quietas una semana: se pierde la banda pegada al precio si este cae más que '
                 'la banda (23 USD) en esos días, y se gana no mover las OE y no perseguir al precio hacia arriba. No se sabe '
                 'cuál pesa más con esta forma. El efecto de Δ en otros activos con la forma pareja no sirve de guía: aquí '
                 'cada Δ cambia qué tan pegada queda la banda. Una sola corrida por Δ y un solo camino de precios.',
    'comprobacion': 'Las 24 horas tienen que dar lo mismo que la ganadora de H008 (8.852 USD, peor caída de 52,6 % y puntaje '
                    '0,960); si no calza, la política está mal. Cuenta como mejora un Δ que supere ese puntaje y siga operando '
                    '(12 compras al año o más). Mirar compras, máximo de OA y el 2022 (-1.541 USD, de las OA del primer día). '
                    'Si el ganador queda en 30 días, la siguiente lo pasa otra vez; si queda en 24 horas, no hay más abajo '
                    'porque la regeneración es una vez al día de sesión.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Hasta 180 niveles distintos: con una banda angosta dos niveles pueden caer en el mismo precio y queda '
                       'uno', 'inicial': 180, 'rango': (2, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 140 USD', 'inicial': 140.0, 'rango': (140.0, 140.0)},
        'delta_h': {'regla': 'Cada 24 horas, 3, 7, 14 o 30 días', 'inicial': 24.0, 'rango': (24.0, 720.0),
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
