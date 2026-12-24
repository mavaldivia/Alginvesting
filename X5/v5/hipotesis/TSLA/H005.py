HIPOTESIS = {
    'id': 'H005',
    'activo': 'TSLA',
    'compara_con': 'H002',
    'cambio': 'A en 12, 15, 18 y 24 USD y factor_B en 0,7, 0,85 y 1, todas las combinaciones (12 corridas); pérdida máxima '
              'en 200 USD y lo demás igual a H002: grilla de 180 niveles regenerada cada 24 horas. La de A 12 con 0,7 es '
              'la ganadora de H002 otra vez.',
    'mecanismo': 'En H002 la mejor combinación quedó en el borde de A: 12 es lo más alto que se probó (3 a 12), y el mejor '
                 'puntaje por A subía parejo (0,20 con A 3, 0,50 con A 9, 0,62 con A 12). Por eso se pasa el borde con A en '
                 '15, 18 y 24 (1,25, 1,5 y 2 veces). factor_B también ganó con lo más alto (0,7), pero es una proporción de A '
                 'y llega hasta 1: se prueba 0,85 y 1 (con 1, B = A y el primer stop queda justo en el precio de compra). '
                 'Con A más grande hay menos compras (150 con A 12 contra 392 con A 3) y cada ganancia es mayor, pero el '
                 'precio tiene que llegar más lejos para cerrar en positivo. En los eventos de H002 los 12 cierres por '
                 'pérdida máxima suman -2.409 USD y los 132 trailing stops +1.848 USD; 7 de esos 12 son las OA compradas el '
                 '4 de enero de 2022 cerca de 390, con la grilla armada con un día de velas, y A no mueve ese 2022. Esta '
                 'hipótesis solo mira si más A sigue sumando en el resto de los años. No hay resultados válidos todavía con '
                 'A sobre 12 en TSLA y no se sabe cuánto de lo que salga es suerte de una sola corrida.',
    'comprobacion': 'La combinación A 12 y factor_B 0,7 tiene que dar lo mismo que la ganadora de H002 (1.896 USD, peor '
                    'caída de 59,0 % y puntaje 0,617). Cuenta como mejora una combinación que supere ese puntaje. Si el '
                    'ganador queda en A 24, la siguiente lo pasa otra vez; si queda en factor_B 1, ahí se queda. Sin azar, '
                    'cada combinación es una corrida y con A grande hay menos de 150 compras: una diferencia entre vecinas '
                    'puede ser de una o dos operaciones.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'A de 12, 15, 18 o 24 USD', 'inicial': 12.0, 'rango': (12.0, 24.0),
              'opciones': [12.0, 15.0, 18.0, 24.0]},
        'factor_b': {'regla': 'factor_B de 0,7, 0,85 o 1', 'inicial': 0.7, 'rango': (0.7, 1.0),
                     'opciones': [0.7, 0.85, 1.0]},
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
