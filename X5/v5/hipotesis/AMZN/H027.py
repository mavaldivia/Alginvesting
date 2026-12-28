HIPOTESIS = {
    'id': 'H027',
    'activo': 'AMZN',
    'compara_con': 'H026',
    'cambio': 'Se afinan los bordes que dejó H026: parte de los niveles en la banda de 98, 99 o 99,5 %, banda de 7, 8 o 9 % bajo el precio y A en 13, 14 o 15 USD (27 combinaciones). Lo demás es la ganadora de H026: 250 niveles al azar, pérdida máxima de 85 USD '
              'fuera de la mitad de arriba del rango visto y 74 USD dentro, factor_B en 0,1, Δ de 3 días, espera de 100 % antes de poner niveles y nivel de riesgo 14. Cada combinación corre 22 semillas (594 corridas).',
    'mecanismo': 'En H026 el 99 % de los niveles en la banda de 8 % dio 9,20 de promedio contra 9,01 con 95 % (250 niveles), y 99 % era el borde de lo probado. La banda de 6, 8, 10 y 12 % con 95 % dio 8,37, 8,76, 8,12 y 7,15 en H025, y 7 y 9 % no se han probado. '
                 'A de 14,5 y 15 USD dio lo mismo en H023 y H024 y no se ha probado bajo 14,5 con la banda de 8 %. A en 15 USD es el 12,2 % del precio mediano de 2022 (122,7 USD) y el 6,0 % del de 2026 (250,7 USD); con A en 13 USD son el 10,6 y el 5,2 %. '
                 'En la mejor corrida de H026 las OA llegan al tope de OA el 14,1 % de las horas y a 250 o más el 3,3 % (máximo de 267 OA), con 250 niveles ya en el máximo permitido. En H026 la banda anclada a A bajo el precio dio mucho menos, y una lectura posible, no verificada, '
                 'es que lo que sirve de la banda de 8 % son los niveles que quedan a menos de A del precio (O0) y pasan a OE cuando el precio sube; si eso es así, A más chico debería cambiar cuántos niveles de la banda son O0 en 2023 y 2024. Es un camino de precios.',
    'comprobacion': 'La combinación de banda de 8 %, 99 % de los niveles en ella y A en 15 USD es la ganadora de H026 otra vez (9,131; 44.176 USD, peor caída de 55,0 %; el promedio de sus 28 semillas fue 9,197) y tiene que dar parecido con 22 semillas. '
                    'Cuenta como mejora una combinación con puntaje sobre 9,131 y 12 compras al año o más. Mirar el promedio por parte en la banda (98, 99 y 99,5 %), por ancho de banda y por A, la peor caída (pesa la mitad en el puntaje), el máximo de OA, las corridas quemadas y el resultado por año. '
                    'Si la ganadora queda en un borde (7 o 9 % de banda, 99,5 % en ella, A de 13 o 15 USD) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 13, 14 o 15 USD', 'inicial': 15.0, 'rango': (13.0, 15.0), 'opciones': [13.0, 14.0, 15.0]},
        'factor_b': {'regla': 'Siempre 0,1', 'inicial': 0.1, 'rango': (0.1, 0.1)},
        'perdida_max': {'regla': 'Pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto; dentro vale 74 USD',
                        'inicial': 85.0, 'rango': (74.0, 85.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Forma de los niveles: "b8_w99" es el 99 % de los niveles en el 8 % de abajo del precio y el 1 % parejo; "w99.5" es el 99,5 %. Espera de 100 % antes de poner niveles (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 22, 'opciones': ['b7_w98', 'b7_w99', 'b7_w99.5', 'b8_w98', 'b8_w99', 'b8_w99.5', 'b9_w98', 'b9_w99', 'b9_w99.5']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.50
ESPERA = 1.0
PM_ZONA = 74.0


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
    ancho_txt, peso_txt = p.d.split('_')
    ancho = int(ancho_txt[1:]) / 100
    peso = float(peso_txt[1:]) / 100
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
