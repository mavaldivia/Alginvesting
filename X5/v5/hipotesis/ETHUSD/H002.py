HIPOTESIS = {
    'id': 'H002',
    'activo': 'ETHUSD',
    'compara_con': 'H001',
    'cambio': 'Pérdida máxima en 70, 100, 130, 160 y 200 USD (5 corridas); lo demás igual a la mejor de H001: grilla de 180 '
              'niveles regenerada cada 24 horas, A en 6 USD y factor_B en 0,5. La de 200 es la ganadora de H001 otra vez.',
    'mecanismo': 'En H001 la A casi no movió el puntaje, así que lo que pesa son los cierres por pérdida máxima: en H000 son '
                 '19 y suman -3.815 USD, 200 cada uno, 7 en 2022 y 12 en 2025. Los 761 trailing stops suman +2.334 USD, unos '
                 '3 USD cada uno. Con una pérdida máxima de 100, cada corte costaría 100 y no 200: esos 19 cortes bajarían '
                 'a unos 1.900 USD. Pero se corta antes, también posiciones que el precio habría recuperado, y los cortes '
                 'pueden ser más de 19. No se sabe cuál efecto pesa más en ETHUSD, por eso se prueban cinco valores. El 200 '
                 'es el tope de lo que permite la ficha, así que el único lado que se puede mirar es hacia abajo.',
    'comprobacion': 'La de 200 USD tiene que dar lo mismo que la ganadora de H001 (1.014 USD y peor caída de 68,7 %); si no '
                    'calza, la política está mal. Para cada valor, cuántos cierres por pérdida máxima hay, cuánto suman y '
                    'cuánto suman los trailing stops. Una pérdida máxima menor mejora el puntaje solo si lo que ahorra en '
                    'cada corte pesa más que las ganancias que pierde por cortar antes. No hay azar: cada valor es una '
                    'corrida y no se sabe cuánto de la diferencia es suerte de la grilla.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 70, 100, 130, 160 o 200 USD', 'inicial': 200.0,
                        'rango': (70.0, 200.0), 'opciones': [70.0, 100.0, 130.0, 160.0, 200.0]},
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
