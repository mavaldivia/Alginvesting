HIPOTESIS = {
    'id': 'H002',
    'activo': 'ETHUSD',
    'compara_con': 'H000',
    'cambio': 'Los 180 niveles se sortean uniformes entre el mínimo y el máximo vistos en vez de ir en grilla equidistante, '
              'con 20 semillas; Δ de 24 horas y lo demás igual a H000.',
    'mecanismo': 'H001 (Δ de 7 días) quedó a 15 USD de H000, así que en ETHUSD regenerar cada 7 días en vez de cada día no '
                 'cambia nada que se vea. Falta saber cuánto se mueve el resultado solo por dónde cae la grilla. Con niveles '
                 'al azar, cada semilla es otro reparto de los mismos 180 niveles: la dispersión entre las 20 semillas dice '
                 'cuánto cambia el valor final por suerte. Si es mucho mayor que esos 15 USD, la diferencia entre H000 y H001 '
                 'no dice nada, y la grilla parejo no es mejor ni peor que un reparto al azar.',
    'comprobacion': 'Valor final y peor caída de las 20 semillas: promedio y desvío. Se compara el promedio con H000 '
                    '(grilla vs azar) y el desvío con la diferencia H001 - H000 (suerte vs efecto de Δ). Hipótesis de '
                    'profundidad: una sola configuración, 20 semillas.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 200 USD', 'inicial': 200.0, 'rango': (200.0, 200.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Uniforme al azar entre el mínimo y el máximo vistos, otra semilla en cada corrida',
              'azar': True, 'semilla': 1, 'semillas': 20},
    },
}

import math

import numpy as np

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # La semilla de la corrida más la hora: cada regeneración sortea un reparto distinto y la corrida se repite igual.
    # Con un rango angosto dos niveles pueden caer en el mismo tick: se vuelve a sortear (intento 1, 2, ...) hasta tener
    # los N distintos, porque N es 180 niveles y no "hasta 180".
    hora = int(e.ts.timestamp() // 3600)
    for intento in range(50):
        g = niv.generar(p.n, e.minimo, e.maximo, modo='azar', semilla=[p.semilla, hora, intento], oa=e.niveles_oa)
        if g.repetidos == 0:
            break
    niveles = g.niveles
    if g.repetidos:
        # En ETHUSD el rango de las primeras horas es de ~1.500 ticks (el precio es ~3.700 USD y el tick 0,01): 180
        # sorteos casi nunca caen en ticks distintos, ni en 50 intentos. Los que faltan se sortean entre los ticks libres,
        # sin repetir: queda el mismo reparto uniforme de N niveles distintos.
        k_ini, k_fin = math.ceil(e.minimo / niv.TICK - 1e-9), math.floor(e.maximo / niv.TICK + 1e-9)
        usados = {round(x / niv.TICK) for x in niveles}
        libres = [k for k in range(k_ini, k_fin + 1) if k not in usados]
        azar = np.random.default_rng([p.semilla, hora, 50])
        extra = azar.choice(libres, size=min(g.repetidos, len(libres)), replace=False)
        niveles = tuple(sorted(set(niveles) | {round(float(k) * niv.TICK, 10) for k in extra}))
    return Ajuste(niveles=niveles)
