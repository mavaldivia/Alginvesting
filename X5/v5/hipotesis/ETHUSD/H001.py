HIPOTESIS = {
    'id': 'H001',
    'activo': 'ETHUSD',
    'compara_con': 'H000',
    'cambio': 'A en 1,5, 3, 4,5, 6 y 9 USD (5 corridas); factor_B en 0,5, pérdida máxima en 200 USD y lo demás igual a H000: '
              'grilla de 180 niveles regenerada cada 24 horas.',
    'mecanismo': 'En H000 los 761 trailing stops dan 3,07 USD cada uno (2.334 en total) y los 19 cierres por pérdida máxima '
                 'cuestan 200,8 (3.815 en total): para quedar parejos hacen falta 65 ganancias por cada pérdida y hubo una '
                 'cada 40. Las pérdidas vienen en dos tramos, 7 en 2022 (-1.406 USD) y 12 en 2025 (-2.410), y en 2023 y 2024 la '
                 'receta ganó. A fija a qué distancia del soporte se pone la orden y con qué espacio parte el stop: con una A '
                 'más grande cada ganancia debería ser más grande, a costa de menos compras (hoy 783) y de que el precio no '
                 'llegue. Se mueve solo A, para ver cuánto pesa, antes de tocar factor_B o la pérdida máxima.',
    'comprobacion': 'La A de 3 tiene que dar lo mismo que H000 (1.005 USD y peor caída de 69,5 %). Para cada A, las compras, la '
                    'ganancia media de los trailing stops y los cierres por pérdida máxima. Cuenta como mejora una A que baje '
                    'la peor caída y suba el valor final contra H000; si solo sube el valor final con más caída, no. Es una '
                    'corrida por A y no hay azar, así que no se mide cuánto es suerte de la grilla.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'A de 1,5, 3, 4,5, 6 o 9 USD', 'inicial': 3.0, 'rango': (1.5, 9.0),
              'opciones': [1.5, 3.0, 4.5, 6.0, 9.0]},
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
