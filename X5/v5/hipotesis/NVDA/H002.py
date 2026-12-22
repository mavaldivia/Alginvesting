HIPOTESIS = {
    'id': 'H002',
    'activo': 'NVDA',
    'compara_con': 'H001',
    'cambio': 'Pérdida máxima en 40, 50, 60, 75, 100, 150 y 200 USD (7 corridas); A fijo en 4 y lo demás igual a H001. La de '
              '200 es la ganadora de H001 otra vez.',
    'mecanismo': 'En H001 los puntajes con A entre 0,6 y 3 quedaron casi iguales (0,80 a 0,86) y solo 4 se despegó (0,99). '
                 'De sus +566 USD sobre H000, 285 vienen de 2022: con una sola corrida no se sabe cuánto es suerte. Con 200 '
                 'USD de pérdida máxima ninguna OC de H000 ni de H001 se cerró por pérdida máxima, así que solo pesó en el '
                 'tope de OA, y en 2022 el tope dejó fuera unos 119 niveles en promedio. Ejemplo: con una pérdida máxima de '
                 '50 caben 4 veces más OA que con 200, pero una OA comprada en 150 se corta si el precio baja a 100. No se '
                 'sabe cuál de los dos efectos pesa más.',
    'comprobacion': 'La de 200 USD tiene que dar lo mismo que la A = 4 de H001 (5.901 USD y peor caída de 19,0 %). Después, '
                    'para cada valor, valor final, peor caída, máximo de OA y cuántas OC salen por pérdida máxima y cuánto '
                    'suman. Sin azar, cada valor es una sola corrida.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 4 USD', 'inicial': 4.0, 'rango': (4.0, 4.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 40, 50, 60, 75, 100, 150 o 200 USD', 'inicial': 200.0,
                        'rango': (40.0, 200.0), 'opciones': [40.0, 50.0, 60.0, 75.0, 100.0, 150.0, 200.0]},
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
