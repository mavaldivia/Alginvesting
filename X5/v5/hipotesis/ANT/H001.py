HIPOTESIS = {
    'id': 'H001',
    'activo': 'ANT',
    'compara_con': 'H000',
    'cambio': 'A en 1,5, 2, 3, 4,5, 6 y 9 USD (6 corridas); lo demás igual a H000: grilla de 180 niveles regenerada '
              'cada 24 horas, factor_B en 0,5 y pérdida máxima en 200. La de 3 es H000 otra vez.',
    'mecanismo': 'En H000 los 194 cierres fueron por trailing stop y cada uno ganó 3,5 USD en promedio (el mínimo posible '
                 'con A en 3 es 1,5). Ninguno fue por pérdida máxima. En el aprendizaje el precio pasó de 98 a 155, con un '
                 'valle de 77 el 2026-11-25. Una vela H1 en sesión tiene un rango mediano de 3,3 USD, así que A en 3 es '
                 'más o menos una vela. Con A más grande una OA espera más antes de armar el trailing: si el precio sigue '
                 'subiendo gana más por cierre, pero en una caída queda abierta más tiempo. Ese fue el caso de la peor '
                 'caída de H000 (11,9 %): 13 OA abiertas con un flotante de -378 USD el 2026-11-25. Con A más chico sale '
                 'antes y libera cupo para comprar de nuevo, pero cada cierre gana menos. No se sabe cuál efecto pesa más '
                 'ni cuánto de esto es suerte: son 32 días y un solo camino de precios, con una suba de 58 %.',
    'comprobacion': 'La de 3 USD tiene que dar lo mismo que H000 (3.680 USD y peor caída de 11,9 %). Después, para cada A, '
                    'valor final, peor caída, cuántos cierres hay y cuánto flotante tenía el 2026-11-25. Cuenta como mejora '
                    'un A que baje la peor caída y no baje el valor final contra H000, o que suba el valor final sin '
                    'subir la caída; si solo mejora un lado a costa del otro, hay que mirar cuánto cambia cada uno. '
                    'El simulador no descuenta el spread del valor: con A en 1,5 el mínimo ganado es 0,75 y el spread '
                    'de compra es 0,04, así que un A chico que gane se mira restando el costo de spread. Sin azar, cada '
                    'valor es una sola corrida.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'A de 1,5, 2, 3, 4,5, 6 o 9 USD', 'inicial': 3.0, 'rango': (1.5, 9.0),
              'opciones': [1.5, 2.0, 3.0, 4.5, 6.0, 9.0]},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 200 USD', 'inicial': 200.0, 'rango': (200.0, 200.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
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
