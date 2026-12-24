HIPOTESIS = {
    'id': 'H011',
    'activo': 'AMZN',
    'compara_con': 'H010',
    'cambio': 'Pérdida máxima en 70, 100, 140, 200 y 300 USD (5 corridas). Lo demás igual a la ganadora de H010: A en 6 USD, factor_B '
              'en 0,5, 180 niveles con el 80 % en la banda del 10 % bajo el precio y el otro 20 % parejo en todo el rango, '
              'regenerados cada 3 días. La de 140 es la ganadora de H010 otra vez.',
    'mecanismo': 'En AMZN la pérdida máxima se movió en H002 y H003 (de 60 a 500 USD) con la grilla pareja y 24 horas, y 140 USD '
                 'quedó como ganadora (L004: con 90 USD el valor final subió de 4.555 a 6.226 USD pero la caída pasó de 35 a '
                 '81 %). Desde entonces cambiaron la forma (banda del 10 %), Δ (3 días) y A (6 USD), y la ganadora de H010 '
                 'llega a 115 OA a la vez. La pérdida máxima actúa por el tope de OA (0,85 x cuenta / pérdida máxima): con la '
                 'cuenta en 10.000 USD, con 140 USD caben unas 60 OA, con 70 USD unas 121 y con 300 USD unas 28. En GOOGL '
                 'bajarla subió el puntaje en cada paso (de 1,124 con 230 a 1,998 con 70), pero eso es de GOOGL. Lo que se mira '
                 'en AMZN es si con esta forma el óptimo de 140 se movió y cuánto cuesta en caída (la de H010 es 48,9 %). El '
                 '2022 (-1.358 USD) viene de las OA del primer día y la pérdida máxima las corta a -140 USD cada una; con 70 '
                 'USD se cortan antes pero con menos pérdida. No se sabe cuánto es suerte: una sola corrida por valor y un solo '
                 'camino de precios.',
    'comprobacion': 'La de 140 tiene que dar lo mismo que la ganadora de H010 (10.497 USD, peor caída de 48,9 % y puntaje 1,426); si '
                    'no calza, la política está mal. Cuenta como mejora un valor que supere ese puntaje y siga operando (12 '
                    'compras al año o más). Mirar compras, máximo de OA, cierres por pérdida máxima, peor caída y 2022. Si el '
                    'ganador queda en 70 o en 300 USD, la siguiente lo pasa otra vez.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Hasta 180 niveles distintos: con una banda angosta dos niveles pueden caer en el mismo precio y queda '
                       'uno', 'inicial': 180, 'rango': (2, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 70, 100, 140, 200 o 300 USD', 'inicial': 140.0, 'rango': (70.0, 300.0),
                        'opciones': [70.0, 100.0, 140.0, 200.0, 300.0]},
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
