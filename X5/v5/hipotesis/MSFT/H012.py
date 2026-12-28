HIPOTESIS = {
    'id': 'H012',
    'activo': 'MSFT',
    'compara_con': 'H011',
    'cambio': 'Cada cuánto se regeneran los niveles (30, 60 o 90 días), cuántos niveles hay (6, 8 o 12) y A (4,5, 6 o 9 USD), todas las '
              'combinaciones (27 combinaciones). Los niveles se sortean al azar entre el mínimo y el máximo vistos, en vez de en '
              'grilla pareja, y cada combinación corre 20 semillas (540 corridas). Lo demás igual a la ganadora de H011: '
              'factor_B en 0,2, pérdida máxima en 270 USD.',
    'mecanismo': 'En H011 el mejor Δ fue el más largo que se probó, 30 días (0,879 contra 0,857 de 24 horas), y quedó en el borde: falta '
                 'pasarlo (L009). Con 6 niveles y el rango visto de unos 340 USD, la grilla deja un nivel cada 57 USD, y dónde '
                 'cae cada uno decide qué compra y qué no: con 15 compras al año, una compra más o menos mueve el puntaje. '
                 'Ejemplo: si la grilla pone un nivel en 410 USD y el precio rebota en 412, no compra; con el nivel en 413 '
                 'compra. Toda la MSFT se probó con una sola grilla pareja, así que no se sabe cuánto de 0,879 es de esa '
                 'grilla. Con los niveles al azar y 20 semillas por combinación el promedio y el error estándar lo dicen. '
                 'Δ, N y A se cruzan porque con Δ largo los niveles viejos pueden quedar lejos del precio y más niveles '
                 '(8 o 12) o un A distinto podrían compensarlo; en H008 y H010 se movieron con la grilla pareja y Δ de 24 '
                 'horas y sumaron poco. Con Δ largo y pocos niveles las compras al año pueden caer bajo 12, y entonces la '
                 'combinación no cuenta como mejor.',
    'comprobacion': 'No hay una combinación que repita H011 (era grilla pareja, aquí es azar): la más parecida es Δ de 30 días, 6 niveles y '
                    'A en 6 USD, que en H011 dio 3.494 USD, peor caída de 5,6 % y puntaje 0,879. Con azar el promedio puede '
                    'quedar más abajo; si cae mucho, el valor de H011 era de esa grilla. Cuenta como mejora una combinación '
                    'con puntaje sobre 0,879 y 12 compras al año o más. Mirar compras al año, valor final, peor caída y el '
                    'desvío entre semillas. Si la ganadora queda en un borde (Δ de 90 días, 6 o 12 niveles, A de 4,5 o de 9) la '
                    'siguiente lo pasa.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': '6, 8 o 12 niveles libres, más las OA abiertas (que suman a la lista); al azar dos pueden caer en el mismo '
                       'precio y queda uno', 'inicial': 6, 'rango': (2, 15), 'opciones': [6, 8, 12]},
        'a': {'regla': 'A de 4,5, 6 o 9 USD', 'inicial': 6.0, 'rango': (4.5, 9.0), 'opciones': [4.5, 6.0, 9.0]},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 270 USD', 'inicial': 270.0, 'rango': (270.0, 270.0)},
        'delta_h': {'regla': 'Cada 30, 60 o 90 días', 'inicial': 720.0, 'rango': (720.0, 2160.0),
                    'opciones': [720.0, 1440.0, 2160.0]},
        'd': {'regla': 'Niveles al azar entre el mínimo y el máximo vistos (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 20},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles)
