HIPOTESIS = {
    'id': 'H025',
    'activo': 'TSLA',
    'compara_con': 'H024',
    'cambio': 'Se pasa el borde del tramo de H024 (50 % de abajo del rango visto): los niveles al azar ocupan el 40, 50, 60, 75 o 100 % de abajo del rango '
              'visto (100 % es todo el rango). Se cruza con A en 25, 30 o 35 USD y factor_B en 0,85 o 1 (30 combinaciones). Lo demás es la ganadora de '
              'H024: espera de 100 % antes de poner niveles, nivel de riesgo 5, pérdida máxima de 85 USD con el precio en la mitad de abajo del rango '
              'visto y 250 USD fuera, Δ de 24 horas y 180 niveles al azar. Cada combinación corre 20 semillas (600 corridas).',
    'mecanismo': 'En H024 el tramo de 20, 25, 33, 40 y 50 % dio 3,38, 3,53, 5,66, 7,58 y 7,34 (compras de 105, 141, 248, 393 y 483), y la mejor (8,592; '
                 '16.521 USD, peor caída de 44,6 %) usó 50 % con A en 25 USD: con 50 % A de 25 USD dio 8,31 y A de 20 USD 6,37, así que A subió con '
                 'el tramo y 25 USD es el borde. El resultado de 2026 fue de +17 USD en promedio, y con el precio en 389,6 USD el 2026-12-22 (mínimo '
                 'visto de 101,2 y máximo de 498,8) el tramo de 50 % llega hasta 300,0 USD, o sea que los niveles quedan casi 90 USD bajo el precio y '
                 'no compran hasta que cae. Con 75 % el tramo llega a 399,1 USD y con 100 % cubre todo el rango. Más tramo reparte los '
                 '180 niveles más cerca del precio cuando el precio está arriba en el rango, y menos niveles cerca del mínimo; no se sabe si '
                 'la ganancia de 33 a 40 % sigue o se da vuelta. Con A en 25 USD el descarte de niveles a menos de A del precio es mayor, así '
                 'que se prueba también A en 30 y 35 USD.',
    'comprobacion': 'La combinación de tramo de 50 %, A en 25 USD, factor_B en 1 y 85 USD adentro es la ganadora de H024 otra vez (8,592; 16.521 USD, peor '
                    'caída de 44,6 %; el promedio por semilla fue 8,668): tiene que dar parecido con 20 semillas. Cuenta como mejora una '
                    'combinación con puntaje sobre 8,592 y 12 compras al año o más. Mirar el promedio por tramo y por A: si sube sobre 50 % y '
                    'sobre 25 USD, el borde seguía abierto; si baja, el óptimo está entre 40 y 60 %. Mirar la peor caída (pesa la mitad en el '
                    'puntaje), el máximo de OA, y el resultado por año (2022 en -786 USD y 2026 en +122 en la mejor de H024). Si la ganadora queda '
                    'en un borde (tramo de 40 o de 100 %, A de 25 o de 35, factor_B de 0,85 o de 1) la siguiente lo pasa; factor_B de 1 es el tope.',
    'nivel_riesgo': 5,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 180, 'rango': (2, 250)},
        'a': {'regla': 'A de 25, 30 o 35 USD', 'inicial': 25.0, 'rango': (25.0, 35.0), 'opciones': [25.0, 30.0, 35.0]},
        'factor_b': {'regla': 'factor_B de 0,85 o 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (0.85, 1.0), 'opciones': [0.85, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima de 250 USD fuera de la mitad de abajo del rango visto; dentro vale 85 USD',
                        'inicial': 250.0, 'rango': (85.0, 250.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Tramo de abajo: "t50" es poner los niveles al azar en el 50 % de abajo del rango visto, con espera de 100 % antes de poner '
                       'niveles (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 20, 'opciones': ['t40', 't50', 't60', 't75', 't100']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ZONA = 0.50
ESPERA = 1.0
PM_ZONA = 85.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de abajo del rango visto (posición hasta 0,50).
    if pos is not None and pos <= ZONA:
        pm = PM_ZONA
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    tramo = int(p.d[1:]) / 100
    forma = niv.tramo(e.minimo, e.minimo + (e.maximo - e.minimo) * tramo)
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles, perdida_max=pm)
