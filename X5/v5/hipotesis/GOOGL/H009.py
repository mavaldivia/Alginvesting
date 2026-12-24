HIPOTESIS = {
    'id': 'H009',
    'activo': 'GOOGL',
    'compara_con': 'H008',
    'cambio': 'A en 1,5, 2, 3, 4,5 y 6 USD (5 corridas). Lo demás igual a la ganadora de H008: factor_B en 0,5, pérdida máxima en '
              '130 USD, 180 niveles con el 80 % en la banda del 10 % bajo el precio y el otro 20 % parejo en todo el rango, '
              'regenerados cada 7 días. La de 3 es la ganadora de H008 otra vez.',
    'mecanismo': 'En GOOGL A siempre fue 3 USD desde H000, salvo en la receta de la demo. Con la banda del 10 % hay 2.868 compras '
                 'y 134 OA a la vez, así que cada A pesa mucho: A es lo que tiene que subir el precio antes de que el stop '
                 'empiece a seguirlo. Ejemplo: con el precio en 300 USD y los niveles a 0,2 USD uno del otro, una baja de 1 '
                 'USD compra unas 5 veces; con A en 3 hay 15 niveles dentro de un A, y todos esos stops se mueven juntos '
                 'cuando el precio rebota 3 USD. Con A en 1,5 el rebote que cierra es la mitad, así que hay más cierres, de '
                 'menos plata cada uno, y el spread de 0,22 USD por compra pesa más (con A en 3, 631 USD en 4,5 años). Con A en '
                 '6 hay que esperar un rebote del doble y quedan menos cierres. No se sabe qué pesa más con esta forma: en '
                 'H004 el A de 3 salió de la receta de la demo y nunca se movió en GOOGL. Una sola corrida por valor.',
    'comprobacion': 'La de 3 tiene que dar lo mismo que la ganadora de H008 (9.314 USD, peor caída de 52,4 % y puntaje 1,425); si '
                    'no calza, la política está mal. Cuenta como mejora un A que supere ese puntaje y siga operando (12 compras '
                    'al año o más). Mirar compras, máximo de OA, costo de spread y 2022 (-460 USD en H008). Si el ganador queda '
                    'en 6 USD, la siguiente lo pasa otra vez; si queda en 1,5, ya está cerca del piso del activo (0,83) y hay '
                    'que cuidar que B = 0,5 x A no baje de 0,25 USD.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Hasta 180 niveles distintos: con una banda angosta dos niveles pueden caer en el mismo precio y queda '
                       'uno', 'inicial': 180, 'rango': (2, 180)},
        'a': {'regla': 'A de 1,5, 2, 3, 4,5 o 6 USD', 'inicial': 3.0, 'rango': (1.5, 6.0),
              'opciones': [1.5, 2.0, 3.0, 4.5, 6.0]},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 130 USD', 'inicial': 130.0, 'rango': (130.0, 130.0)},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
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
