HIPOTESIS = {
    'id': 'H002',
    'activo': 'MSFT',
    'compara_con': 'H001',
    'cambio': '40, 60, 80, 100, 130 y 180 niveles (6 corridas); pérdida máxima fija en 270 y lo demás igual a H001. La de 180 '
              'es la ganadora de H001 otra vez.',
    'mecanismo': 'En H001 ganó la pérdida máxima de 270 porque deja caber solo 13 OA y la peor caída baja a 51,4 %. Aun así '
                 'quedaron 13 OA abiertas, todas compradas entre 524 y 557 (julio a octubre de 2025), y en 2026 el precio bajó '
                 'cerca de 357. Con 180 niveles hay uno cada 2 USD más o menos, así que el tope se llena en unos 33 USD de '
                 'precio. Ejemplo: con 40 niveles habría uno cada 9 USD y las mismas 13 OA cubrirían más de 100 USD de bajada, '
                 'a un precio promedio menor. A cambio habría menos compras cuando el precio se mueve poco. No se sabe cuál '
                 'pesa más.',
    'comprobacion': 'La de 180 tiene que dar lo mismo que la de 270 de H001 (2.421 USD y peor caída de 51,4 %). Después, para '
                    'cada N, valor final, peor caída, compras, máximo de OA, a qué precios quedan las OA abiertas y cómo '
                    'salen 2022 y 2026. Sin azar, cada valor es una sola corrida: no se sabe cuánto es suerte de la grilla.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': '40, 60, 80, 100, 130 o 180 niveles', 'inicial': 180, 'rango': (40, 180),
              'opciones': [40, 60, 80, 100, 130, 180]},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 270 USD', 'inicial': 270.0, 'rango': (270.0, 270.0)},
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
