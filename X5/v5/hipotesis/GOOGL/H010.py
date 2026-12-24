HIPOTESIS = {
    'id': 'H010',
    'activo': 'GOOGL',
    'compara_con': 'H008',
    'cambio': 'Pérdida máxima en 70, 100, 130, 170 y 230 USD (5 corridas). Lo demás igual a la ganadora de H008: A en 3 USD, factor_B '
              'en 0,5, 180 niveles con el 80 % en la banda del 10 % bajo el precio y el otro 20 % parejo en todo el rango, '
              'regenerados cada 7 días. La de 130 es la ganadora de H008 otra vez.',
    'mecanismo': 'En GOOGL la pérdida máxima se movió en H001 con la grilla pareja y 24 horas, y ahí actuó por el tope de OA (0,85 x '
                 'cuenta / pérdida máxima) y no cortando posiciones: con 130 USD hubo 0 cierres por pérdida máxima y las compras '
                 'subieron de 715 a 911 (L004). Desde entonces la forma cambió a la banda del 10 % y Δ a 7 días, y hay 2.868 '
                 'compras y 134 OA a la vez, o sea que el tope pesa mucho más. Ejemplo: con la cuenta en 9.000 USD, el tope con '
                 '130 USD es de unas 59 OA; con 230 USD baja a unas 33 y con 70 USD sube a unas 109, así que cada paso cambia '
                 'cuántas OA caben a la vez y cuánto se pierde si el precio se cae. En H001 más valor y más caída venían '
                 'juntos. Lo que se mira es si con esta forma el óptimo se movió: la peor caída de H008 es 52,4 % y el '
                 'puntaje la cobra con peso de 0,5. No se sabe cuánto es suerte: una sola corrida por valor y un solo camino '
                 'de precios.',
    'comprobacion': 'La de 130 tiene que dar lo mismo que la ganadora de H008 (9.314 USD, peor caída de 52,4 % y puntaje 1,425); '
                    'si no calza, la política está mal. Cuenta como mejora un valor que supere ese puntaje y siga operando '
                    '(12 compras al año o más). Mirar compras, máximo de OA, cierres por pérdida máxima y 2022 (-460 USD). Si '
                    'el ganador queda en 230 USD, la siguiente lo pasa otra vez; si queda en 70 USD, la caída tiene que bajar '
                    'o el puntaje solo sube por comprar más.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Hasta 180 niveles distintos: con una banda angosta dos niveles pueden caer en el mismo precio y queda '
                       'uno', 'inicial': 180, 'rango': (2, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 70, 100, 130, 170 o 230 USD', 'inicial': 130.0, 'rango': (70.0, 230.0),
                        'opciones': [70.0, 100.0, 130.0, 170.0, 230.0]},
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
