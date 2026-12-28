HIPOTESIS = {
    'id': 'H022',
    'activo': 'AMZN',
    'compara_con': 'H021',
    'cambio': 'Se afina alrededor de la ganadora de H021: A fijo en 12, 13, 14, 15 o 16 USD y factor_B en 0,1, 0,15 o 0,2 (el borde de H021 era 0,2), '
              'con Δ de 2 o 3 días (30 combinaciones). Lo demás es la ganadora de H021: espera de 100 % antes de poner niveles, pérdida máxima de '
              '95 USD fuera de la mitad de arriba del rango visto y 85 USD dentro, nivel de riesgo 10 y 250 niveles al azar con el 80 % en la '
              'banda del 10 % bajo el precio y el 20 % parejo. Cada combinación corre 20 semillas (600 corridas).',
    'mecanismo': 'En H021 A fijo de 14, 18 y 22 USD dio 6,07, 4,96 y 3,44 (en H020 A de 10, 12 y 14 daba 4,41, 4,62 y 4,99), así que el máximo queda '
                 'entre 12 y 18 USD y 13, 15 y 16 no se probaron. factor_B de 0,2 y 0,35 dio 5,25 y 4,68 (con A fijo de 14 USD, 6,47 y 5,68), y '
                 'en H020 0,35 había ganado a 0,5 y 0,7: el puntaje sube cada vez que baja factor_B y 0,2 es el borde. factor_B fija la '
                 'distancia del trailing stop, B = factor_B x A. Ejemplo con A en 14 USD: con factor_B en 0,2 B es 2,8 USD, con 0,15 2,1 USD y con '
                 '0,1 1,4 USD, o sea 0,5 % de un precio de 270 USD. Un B más chico cierra antes las subidas chicas y deja menos ganancia por '
                 'compra, pero libera cupo de OA más rápido; no se sabe si eso sigue ayudando bajo 0,2 o si pasa a cerrar por ruido. Con '
                 'más compras sube el costo de spread (225 USD estimados en la mejor de H021, con 2.046 compras). Δ de 3 días ganó a 4 en '
                 'H021 (5,22 y 4,71), y 2 días no se probó junto con esta espera.',
    'comprobacion': 'La combinación de A en 14 USD, factor_B en 0,2 y Δ de 3 días es la ganadora de H021 otra vez (6,443; 32.039 USD, peor caída de '
                    '47,6 %; el promedio por semilla fue 6,512): tiene que dar parecido con 20 semillas. Cuenta como mejora una combinación con '
                    'puntaje sobre 6,443 y 12 compras al año o más. Mirar el promedio por factor_B (0,1, 0,15, 0,2): si sigue subiendo al bajar, el '
                    'borde sigue abierto; si baja, el óptimo está entre 0,15 y 0,2. Mirar el promedio por A (12 a 16 USD), el valor final, la peor '
                    'caída (pesa la mitad en el puntaje), el máximo de OA y el resultado por año (2022 en 0, 2023 en +3.967 USD). Si la ganadora queda en un '
                    'borde (A de 12 o de 16 USD, factor_B de 0,1, Δ de 2 o de 3 días) la siguiente lo pasa.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A fijo de 12, 13, 14, 15 o 16 USD', 'inicial': 14.0, 'rango': (12.0, 16.0), 'opciones': [12.0, 13.0, 14.0, 15.0, 16.0]},
        'factor_b': {'regla': 'factor_B de 0,1, 0,15 o 0,2', 'inicial': 0.2, 'rango': (0.1, 0.2), 'opciones': [0.1, 0.15, 0.2]},
        'perdida_max': {'regla': 'Pérdida máxima de 95 USD fuera de la mitad de arriba del rango visto; dentro vale 85 USD',
                        'inicial': 95.0, 'rango': (85.0, 95.0)},
        'delta_h': {'regla': 'Cada 2 o 3 días', 'inicial': 72.0, 'rango': (48.0, 72.0), 'opciones': [48.0, 72.0]},
        'd': {'regla': 'Espera de 100 % antes de poner niveles y niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % '
                       'parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 20},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.10
PESO = 0.8
PM_ZONA = 85.0
ZONA = 0.50
ESPERA = 1.0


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
    # El precio está en la mitad de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = PM_ZONA
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
