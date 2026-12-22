HIPOTESIS = {
    'id': 'H002',
    'activo': 'TSLA',
    'compara_con': 'H000',
    'cambio': 'A en 3, 4,5, 6, 9 y 12 USD y factor_B en 0,3, 0,5 y 0,7, todas las combinaciones (15 corridas); pérdida máxima '
              'en 200 USD y lo demás igual a H000: grilla de 180 niveles regenerada cada 24 horas.',
    'mecanismo': 'En H001 bajar la pérdida máxima empeoró el puntaje en los cinco valores (de -0,88 con 200 a -1,10 con 175 y '
                 'entre -1,19 y -1,45 con 150 o menos): cortar antes saca posiciones que después se recuperan. Así que el '
                 'corte no se arregla por ahí. Queda el otro lado de la cuenta: en H000 los 375 trailing stops dan 3,7 USD '
                 'cada uno y cada cierre por pérdida máxima cuesta 200, o sea que hacen falta 54 ganancias por cada pérdida y '
                 'hubo una cada 29. A fija a qué distancia del soporte se pone la orden y con qué espacio parte el stop, y '
                 'factor_B cuánto se acerca el stop al precio: con A más grande cada ganancia debería ser más grande, a costa '
                 'de menos compras (hoy 392 en 4,5 años) y de que el precio no llegue. No se sabe cuál de las dos compensa '
                 'más en TSLA, ni si se compensan entre ellas.',
    'comprobacion': 'La combinación A 3 y factor_B 0,5 tiene que dar lo mismo que H000 (1.433 USD y peor caída de 79,2 %). '
                    'Después, para cada A y cada factor_B, las compras, la ganancia media de los trailing stops y el '
                    'número de cierres por pérdida máxima. Cuenta como mejora una combinación que baje la peor caída y '
                    'suba el valor final contra H000; si solo sube el valor final con más caída, no. Como no hay azar, cada '
                    'combinación es una sola corrida y no se sabe cuánto es suerte de la grilla.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'A de 3, 4,5, 6, 9 o 12 USD', 'inicial': 3.0, 'rango': (3.0, 12.0),
              'opciones': [3.0, 4.5, 6.0, 9.0, 12.0]},
        'factor_b': {'regla': 'factor_B de 0,3, 0,5 o 0,7', 'inicial': 0.5, 'rango': (0.3, 0.7), 'opciones': [0.3, 0.5, 0.7]},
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
