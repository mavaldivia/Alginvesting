HIPOTESIS = {
    'id': 'H020',
    'activo': 'ANT',
    'compara_con': 'H019',
    'cambio': 'A deja de ser fijo y pasa a ser un porcentaje del precio: A es el mayor entre 1,5 USD (el piso) y el 1,5, 2, 2,5 o 3 % del precio de ese '
              'momento (con 0 se queda en 2,25 USD fijos, el control). Se cruza con factor_B en 0,5 o 1, pérdida máxima base de 600 o 900 USD y '
              'Δ de 2 o 3 días (40 combinaciones). Lo demás es la ganadora de H019: espera de 45 %, zona de arriba de 40 % con un octavo de la '
              'pérdida máxima dentro, 250 niveles y nivel de riesgo 14, pero con los niveles al azar y 13 semillas para tener un error '
              'estándar (520 corridas).',
    'mecanismo': 'ANT sube de 98 USD el 2026-11-17 a 144 USD el 2026-12-22 (con 155 en la semana del 2026-12-20), así que un A fijo de 2,25 USD es el 2,3 % '
                 'del precio al partir y el 1,6 % al terminar. Ejemplo: con A en 2,5 % del precio, A es 2,45 USD con el precio en 98 y 3,60 USD '
                 'con el precio en 144; con 1,5 % el piso de 1,5 USD manda hasta que el precio llega a 100 USD. En H012 y H019 A en USD fijos '
                 'movió el promedio en menos de 0,03 (de 1,5 a 3 USD) con un solo camino de precios, y en H005 los niveles al azar casi no cambiaron '
                 'el resultado (promedio 0,686 contra 0,695), así que se pasa a niveles al azar solo para tener un desvío entre semillas. No '
                 'se sabe si A como porcentaje ayuda o solo agrega otra forma de ajustar a 32 días: lo que cambia es cuántas OE '
                 'entran en cada nivel de precio cuando el precio sube.',
    'comprobacion': 'La combinación de A fijo en 2,25 USD (control), factor_B en 1, base de 600 USD y Δ de 2 días con niveles al azar se compara contra la '
                    'ganadora de H019 con grilla (1,118, 4.386 USD, peor caída de 3,7 %): tiene que dar parecido, con la diferencia que da el '
                    'azar de los niveles. Cuenta como mejora una combinación con puntaje sobre 1,118 y 12 compras al año o más; las que no operan '
                    'quedan como "sin operar". Mirar el promedio por A (0, 1,5, 2, 2,5, 3 %): si sube con el porcentaje, importa que A siga al '
                    'precio; si da lo mismo, A es una meseta. Mirar valor final, peor caída y máximo de OA. Si la ganadora queda en un borde (A de 3 % '
                    'o de 1,5 %, factor_B de 1, Δ de 2 o 3 días, base de 600 o de 900) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas; al azar dos pueden caer en el mismo precio y queda uno',
              'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A fijo en 2,25 USD solo en el control; con porcentaje del precio es el mayor entre 1,5 USD y ese porcentaje',
              'inicial': 2.25, 'rango': (1.5, 6.0)},
        'factor_b': {'regla': 'factor_B de 0,5 o 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (0.5, 1.0), 'opciones': [0.5, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima base de 600 o 900 USD; con la condición de posición cumplida baja a un octavo (75 a 112,5 USD)',
                        'inicial': 600.0, 'rango': (75.0, 900.0), 'opciones': [600.0, 900.0]},
        'delta_h': {'regla': 'Cada 2 o 3 días', 'inicial': 48.0, 'rango': (48.0, 72.0), 'opciones': [48.0, 72.0]},
        'd': {'regla': 'A como porcentaje del precio: "p25" es A en 2,5 % del precio, con piso de 1,5 USD; "p0" es A fijo. Espera de 45 % antes de '
                       'poner niveles y un octavo de la pérdida máxima con el precio en el 40 % de arriba del rango visto. Los niveles son '
                       'al azar entre el mínimo y el máximo vistos (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 13, 'opciones': ['p0', 'p15', 'p20', 'p25', 'p30']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

RATIO = 8
ZONA = 0.40
ESPERA = 0.45
A_PISO = 1.5


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pct = int(p.d[1:]) / 1000
    a = max(A_PISO, pct * e.precio) if pct > 0 else p.a
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en el 40 % de arriba del rango visto (posición desde 0,60).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = p.perdida_max / RATIO
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(a=a, perdida_max=pm)
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles,
                  a=a, perdida_max=pm)
