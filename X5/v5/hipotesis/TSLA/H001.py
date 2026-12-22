HIPOTESIS = {
    'id': 'H001',
    'activo': 'TSLA',
    'compara_con': 'H000',
    'cambio': 'Pérdida máxima en 75, 100, 125, 150, 175 y 200 USD (6 corridas); lo demás igual a H000: grilla de 180 niveles '
              'regenerada cada 24 horas, A en 3 y factor_B en 0,5. La de 200 es H000 otra vez.',
    'mecanismo': 'En H000 la cuenta pierde casi todo en 13 cierres por pérdida máxima: suman -2.603 USD, 200 cada uno, y '
                 '7 caen en 2022 y 6 en el primer trimestre de 2025, cuando el precio bajó cerca de 40 % en pocas semanas. '
                 'Los 375 cierres por trailing stop suman +1.402 USD, unos 3,7 USD cada uno: hace falta un cierre por pérdida '
                 'máxima cada 54 trailing stops solo para quedar en cero, y hubo uno cada 29. Con una pérdida máxima menor '
                 'cada corte cuesta menos, pero corta también posiciones que el precio habría recuperado, y se pierde esa '
                 'ganancia. No se sabe cuál efecto pesa más en TSLA, por eso se prueban seis valores y no uno.',
    'comprobacion': 'La de 200 USD tiene que dar lo mismo que H000 (1.433 USD y peor caída de 79,2 %); si no calza, la '
                    'política está mal. Después, para cada valor, cuántos cierres por pérdida máxima hay, cuánto suman y '
                    'cuánto suman los trailing stops. Una pérdida máxima menor mejora el puntaje solo si los cortes que '
                    'evita pesan más que las ganancias que pierde. Como no hay azar, cada valor es una sola corrida: no se '
                    'sabe cuánto de la diferencia es suerte de la grilla.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 75, 100, 125, 150, 175 o 200 USD', 'inicial': 200.0,
                        'rango': (75.0, 200.0), 'opciones': [75.0, 100.0, 125.0, 150.0, 175.0, 200.0]},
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
