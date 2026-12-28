HIPOTESIS = {
    'id': 'H029',
    'activo': 'NVDA',
    'compara_con': 'H028',
    'cambio': 'Se mueve qué parte de los niveles va en la banda bajo el precio, que no se ha movido con la espera: 80, 90, 95 o 99 %, con la banda de 6, 8 o 10 % del precio y Δ de 2 o 3 días (24 combinaciones). '
              'Lo demás es la ganadora de H028: pérdida máxima de 65 USD fuera de la zona de arriba (30 % del rango visto) y 45 USD dentro, A en 6 USD, factor_B en 0,7, espera de 35 % antes de poner niveles, nivel de riesgo 14 y 250 niveles al azar con el resto '
              'parejo. Cada combinación corre 24 semillas (576 corridas).',
    'mecanismo': 'La parte en la banda se fijó en 80 % desde antes de la espera (H012 miró 60, 80 y 95 % con bandas de 5 a 15 %, sin espera y con A en 6 USD, factor_B en 1 y pérdida máxima de 50 USD: con la banda de 8 % dio 1,85, 2,20 y 2,19, y con '
                 '12 y 15 % subía hacia 95 %: 1,57, 1,72 y 1,76 con 12 % y 1,34, 1,48 y 1,61 con 15 %). Desde entonces cambiaron la espera, A, factor_B, la pérdida máxima por zona y Δ, y la banda ganó 6 %. '
                 'Con la banda de 6 % y A en 6 USD, en la mejor corrida de H028 la mediana del precio es 17,3, 41,7, 114,9, 158,2 y 197,8 USD en 2022 a 2026, o sea que la banda mide 1,0 a 11,9 USD y en 2022 y 2023 cae entera dentro de A; '
                 'el promedio por actualización de niveles a menos de A es 27,3, 36,8, 12,5, 5,5 y 2,8 (de 120, 164, 211, 222 y 228). No se sabe si una parte mayor en la banda ayuda cuando A ya deja la banda casi entera dentro de la distancia mínima, '
                 'y la parte pareja (20 %) es la que queda en el resto del rango. Las OA llegan al tope de OA el 21,8 % de las horas (en 2022 y 2023 el máximo de OA es 45 y 88 contra un tope mediano de 42 y 81, con la cuenta en 2.795 y 3.713 USD). Es un camino de precios de casi 5 años.',
    'comprobacion': 'La combinación de banda de 6 %, 80 % de los niveles en ella y Δ de 2 días es la ganadora de H028 otra vez (3,232; 35.100 USD, peor caída de 49,3 %; el promedio de sus 30 semillas fue 3,260) y tiene que dar parecido con 24 semillas. '
                    'Cuenta como mejora una combinación con puntaje sobre 3,232 y 12 compras al año o más. Mirar el promedio por parte en la banda (80, 90, 95 y 99 %) dentro de cada ancho: si sube con la parte, el borde de 80 % estaba mal; si baja, queda como estaba. Mirar la peor '
                    'caída (pesa la mitad en el puntaje), el máximo de OA, las compras y las corridas quemadas. Si la ganadora queda en un borde (banda de 6 o de 10 %, 99 % en la banda, Δ de 3 días) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD fuera de la zona de arriba del rango visto; dentro de ella vale 45 USD',
                        'inicial': 65.0, 'rango': (45.0, 65.0)},
        'delta_h': {'regla': 'Cada 2 o 3 días', 'inicial': 48.0, 'rango': (48.0, 72.0), 'opciones': [48.0, 72.0]},
        'd': {'regla': 'Banda y parte de los niveles en ella: "b6_w80" es el 80 % de los niveles en el 6 % de abajo del precio y el 20 % parejo. Zona de arriba de 30 % del rango visto con 45 USD dentro y '
                       'espera de 35 % antes de poner niveles (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 24, 'opciones': ['b6_w80', 'b6_w90', 'b6_w95', 'b6_w99', 'b8_w80', 'b8_w90', 'b8_w95', 'b8_w99', 'b10_w80', 'b10_w90', 'b10_w95', 'b10_w99']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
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
    ancho_txt, peso_txt = p.d.split('_')
    ancho = int(ancho_txt[1:]) / 100
    peso = int(peso_txt[1:]) / 100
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
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
