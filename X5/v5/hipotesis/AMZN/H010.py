HIPOTESIS = {
    'id': 'H010',
    'activo': 'AMZN',
    'compara_con': 'H009',
    'cambio': 'A en 2, 3, 4,5, 6 y 9 USD (5 corridas). Lo demás igual a la ganadora de H009: factor_B en 0,5, pérdida máxima en 140 '
              'USD, 180 niveles con el 80 % en la banda del 10 % bajo el precio y el otro 20 % parejo en todo el rango, '
              'regenerados cada 3 días. La de 3 es la ganadora de H009 otra vez.',
    'mecanismo': 'En AMZN A siempre fue 3 USD en las hipótesis que operan: H006 lo movió de 3 a 12, pero con pérdida máxima de 1.200 '
                 'USD, donde la cuenta casi no compra (puntaje 0,476 por no hacer nada), así que no dice nada de cómo se '
                 'comporta A con la banda pegada al precio. Con la ganadora de H009 hay 1.891 compras y 84 OA a la vez, y '
                 '1.248 de los cierres (en H007) fueron trailing stops de unos 3,6 USD cada uno. Ejemplo: con A en 6 el stop '
                 'sigue al precio cuando sube 6 USD y cada cierre deja cerca de 7, el doble, pero hay que esperar un rebote '
                 'del doble y las compras bajan (en H006, de 138 con A en 3 a 45 con A en 12). Con A en 2 los cierres son más '
                 'rápidos y de menos plata y el spread pesa más (0,11 USD por compra). En GOOGL, A en 3 fue el óptimo y con '
                 '1,5 y 2 se rompió, pero eso es de GOOGL. No se sabe dónde queda el óptimo en AMZN. Una sola corrida por '
                 'valor y un solo camino de precios.',
    'comprobacion': 'La de 3 tiene que dar lo mismo que la ganadora de H009 (9.856 USD, peor caída de 52,4 % y puntaje 1,201); si '
                    'no calza, la política está mal. Cuenta como mejora un A que supere ese puntaje y siga operando (12 '
                    'compras al año o más). Mirar compras, máximo de OA, costo de spread y 2022 (-1.529 USD). Si el ganador '
                    'queda en 9 USD, la siguiente lo pasa otra vez; si queda en 2 USD, B = 1 USD y el piso de A (0,98) queda '
                    'lejos.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Hasta 180 niveles distintos: con una banda angosta dos niveles pueden caer en el mismo precio y queda '
                       'uno', 'inicial': 180, 'rango': (2, 180)},
        'a': {'regla': 'A de 2, 3, 4,5, 6 o 9 USD', 'inicial': 3.0, 'rango': (2.0, 9.0),
              'opciones': [2.0, 3.0, 4.5, 6.0, 9.0]},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 140 USD', 'inicial': 140.0, 'rango': (140.0, 140.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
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
