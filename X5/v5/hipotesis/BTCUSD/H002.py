HIPOTESIS = {
    'id': 'H002',
    'activo': 'BTCUSD',
    'compara_con': 'H001',
    'cambio': 'Los 180 niveles se sortean uniformes entre el mínimo y el máximo vistos en vez de ir en grilla equidistante, '
              'con 20 semillas; Δ de 7 días y lo demás igual a H001.',
    'mecanismo': 'H001 le ganó a H000 por unos 3.000 USD, pero no se sabe cuánto de eso es la regla (regenerar cada 7 días) '
                 'y cuánto es la posición puntual de la grilla. Con niveles al azar, cada semilla es otro reparto de los '
                 'mismos 180 niveles: la dispersión entre las 20 semillas dice cuánto se mueve el resultado solo por suerte. '
                 'Si esa dispersión es mucho menor que los 3.000 USD, la ventaja de H001 es real.',
    'comprobacion': 'Valor final y peor caída de las 20 semillas: promedio y desvío. Se compara el promedio con H001 '
                    '(grilla vs azar) y el desvío con la diferencia H001 - H000 (suerte vs efecto de Δ). Hipótesis de '
                    'profundidad: una sola configuración, 20 semillas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 250 USD', 'inicial': 250.0, 'rango': (250.0, 250.0)},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'Uniforme al azar entre el mínimo y el máximo vistos, otra semilla en cada corrida',
              'azar': True, 'semilla': 1, 'semillas': 20},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # La semilla de la corrida más la hora: cada regeneración sortea un reparto distinto y la corrida se repite igual.
    # Con un rango angosto (las primeras horas) dos niveles pueden caer en el mismo tick: se vuelve a sortear (intento
    # 1, 2, ...) hasta tener los N distintos, porque N es 180 niveles y no "hasta 180".
    hora = int(e.ts.timestamp() // 3600)
    for intento in range(50):
        g = niv.generar(p.n, e.minimo, e.maximo, modo='azar', semilla=[p.semilla, hora, intento], oa=e.niveles_oa)
        if g.repetidos == 0:
            break
    return Ajuste(niveles=g.niveles)
