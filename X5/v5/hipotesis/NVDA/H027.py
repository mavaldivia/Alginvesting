HIPOTESIS = {
    'id': 'H027',
    'activo': 'NVDA',
    'compara_con': 'H026',
    'cambio': 'Se afinan los bordes que dejó H026: banda de 6, 7 u 8 % bajo el precio (ahí va el 80 % de los niveles), Δ de 1, 2 o 3 días, A en 5, 5,5 o 6 USD '
              'y factor_B en 0,6 o 0,7 (54 combinaciones). Lo demás es la ganadora de H026: pérdida máxima de 65 USD fuera del 30 % de arriba del rango visto '
              'y 45 USD dentro, espera de 35 % antes de poner niveles, nivel de riesgo 14 y 250 niveles al azar con el otro 20 % parejo. Cada combinación corre '
              '12 semillas (648 corridas).',
    'mecanismo': 'En H026 la banda de 4, 5 y 6 % dio 2,08, 2,56 y 3,07 de puntaje promedio (compras de 4.991, 5.379 y 5.490; peor caída de 53,8, 47,9 y 44,8 %), y en H024 la de 6, 8 y 10 % dio 2,93, 2,90 y 2,72: el óptimo está entre 6 y 8 % y 7 % '
                 'no se ha probado. Δ de 2 y 3 días dio 2,62 y 2,52 en H026 (con banda de 6 %: 3,11 y 3,02), pero en H023 con banda de 8 % 3 días ganaba (2,93 contra 2,75), así que la '
                 'diferencia depende de la banda y 1 día no se ha probado con la espera (en H015, sin espera, 1, 2 y 3 días dieron 2,34, 2,53 y 2,47 con bandas de 8, 12 y 16 % juntas). A de 6 y 7 USD dio 2,65 y 2,49 en H026 y 6 '
                 'es el borde. factor_B de 0,7, 0,85 y 1 dio 3,01, 2,85 y 2,66 en H023; el óptimo queda entre 0,55 y 0,7 (en H017 0,4, 0,55 y 0,7 dieron 1,86, 2,43 y 2,78) y 0,6 no se probó. '
                 'Ejemplo con el precio en 100 USD y A en 6 USD: una banda de 6 % mide 6 USD y los niveles quedan todos a menos de A del precio, así que de la banda solo valen los '
                 'niveles que el precio deja a más de A cuando se mueve entre una actualización y otra; con 8 % quedan 2 USD usables. No se sabe si '
                 'eso es parte de por qué 6 % gana. Son casi 5 años de datos y un solo camino de precios, y la mejor de H026 es +0,05 sobre la de H024, del tamaño del ruido.',
    'comprobacion': 'La combinación de banda de 6 %, Δ de 2 días, A en 6 USD, factor_B en 0,7 y pérdida máxima de 65 USD fuera de la zona es la ganadora de H026 otra vez '
                    '(3,223; 35.100 USD, peor caída de 49,3 %; el promedio por semilla fue 3,253): tiene que dar parecido con 12 semillas. Cuenta como mejora una '
                    'combinación con puntaje sobre 3,223 y 12 compras al año o más; con la diferencia entre H024 y H026 en +0,05, del tamaño del ruido, hace falta más que eso para '
                    'decir que algo mejoró. Mirar el promedio por banda (6, 7 y 8 %) dentro de cada Δ: si 7 % queda arriba de las dos, el óptimo era 7 %; si 6 % sigue arriba, el borde '
                    'estaba bien. Mirar el promedio por Δ (1, 2 y 3 días), por A y por factor_B, la peor caída (pesa la mitad en el puntaje), el máximo de OA y las corridas '
                    'quemadas. Si la ganadora queda en un borde (banda de 6 u 8 %, Δ de 1 o de 3 días, A de 5 o de 6, factor_B de 0,6 o de 0,7) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 5, 5,5 o 6 USD', 'inicial': 6.0, 'rango': (5.0, 6.0), 'opciones': [5.0, 5.5, 6.0]},
        'factor_b': {'regla': 'factor_B de 0,6 o 0,7', 'inicial': 0.7, 'rango': (0.6, 0.7), 'opciones': [0.6, 0.7]},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD fuera del 30 % de arriba del rango visto; dentro vale 45 USD',
                        'inicial': 65.0, 'rango': (45.0, 65.0)},
        'delta_h': {'regla': 'Cada 1, 2 o 3 días', 'inicial': 48.0, 'rango': (24.0, 72.0), 'opciones': [24.0, 48.0, 72.0]},
        'd': {'regla': 'Ancho de la banda: "b7" es el 80 % de los niveles en el 7 % de abajo del precio y el 20 % parejo (la semilla fija el '
                       'sorteo). Espera de 35 % antes de poner niveles',
              'azar': True, 'semilla': 0, 'semillas': 12, 'opciones': ['b6', 'b7', 'b8']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO = 0.8
PM_ZONA = 45.0
ZONA = 0.30
ESPERA = 0.35


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    ancho = int(p.d[1:]) / 100
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en el 30 % de arriba del rango visto (posición desde 0,70).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = PM_ZONA
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
