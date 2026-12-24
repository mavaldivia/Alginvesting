HIPOTESIS = {
    'id': 'H010',
    'activo': 'NVDA',
    'compara_con': 'H008',
    'cambio': 'Pérdida máxima en 50, 75, 100, 150 y 250 USD (5 corridas). Lo demás igual a la ganadora de H008: 720 niveles con el '
              '80 % en la banda del 15 % bajo el precio y el 20 % parejo, A en 6 USD, factor_B en 1, regenerados cada 24 horas. '
              'La de 50 es la ganadora de H008 otra vez.',
    'mecanismo': 'En NVDA la pérdida máxima se fijó en 50 USD en H002, con la grilla pareja y 180 niveles, y no se movió más. La '
                 'ganadora de H008 llega a 516 OA a la vez y 8.263 compras: con 40.000 USD de cuenta el tope de OA '
                 '(0,85 x cuenta / pérdida máxima) es de unas 680. Cada OA se cierra por trailing stop casi siempre, pero '
                 'hay 94 cierres por pérdida máxima (-4.799 USD) en la de 180 niveles (L006). Ejemplo: con pérdida máxima de '
                 '150 USD el tope baja a un tercio, unas 230 OA con 40.000 USD, y cada corte duele tres veces más pero hay '
                 'menos cortes y menos OA abiertas a la vez. Dos preguntas: cuánto vale el puntaje si el tope baja (y con él '
                 'el riesgo de que MT5 no aguante tantas órdenes en la cuenta real), y si el óptimo de 50 USD, que salió con '
                 'otra forma de niveles, se movió. No se sabe cuánto pesa cada una. Una sola corrida por valor y un solo '
                 'camino de precios.',
    'comprobacion': 'La de 50 tiene que dar lo mismo que la ganadora de H008 (42.025 USD, peor caída de 64,0 % y puntaje 3,826); '
                    'si no calza, la política está mal. Cuenta como mejora un valor que supere ese puntaje y siga operando (12 '
                    'compras al año o más). Mirar máximo de OA (para cada valor, cuántas bajan), compras, cierres por pérdida '
                    'máxima y peor caída. Si el ganador queda en 250 USD, la siguiente lo pasa otra vez; si queda en 50, se '
                    'anota cuánto cuesta cada paso de bajar el máximo de OA.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 720 niveles libres, más las OA abiertas (con una banda angosta dos niveles pueden caer en el '
                       'mismo precio y queda uno)', 'inicial': 720, 'rango': (2, 720)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 50, 75, 100, 150 o 250 USD', 'inicial': 50.0, 'rango': (50.0, 250.0),
                        'opciones': [50.0, 75.0, 100.0, 150.0, 250.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'El 80 % de los niveles en la banda del 15 % bajo el precio y el 20 % parejo en todo el rango',
              'azar': False, 'semilla': None},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = 0.15


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((0.8, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (0.2, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles)
