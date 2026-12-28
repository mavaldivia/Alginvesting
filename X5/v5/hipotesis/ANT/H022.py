HIPOTESIS = {
    'id': 'H022',
    'activo': 'ANT',
    'compara_con': 'H021',
    'cambio': 'Se afina la banda de H021 (la mejor usó el 80 % de los niveles en el 3 % de abajo del precio): ancho de 2, 3, 4 o 6 % y parte de los niveles '
              'que va en la banda de 60, 80 o 95 % (el resto parejo en todo el rango). Se cruza con Δ de 2 o 3 días, A en 1,5 o 2,25 USD, '
              'factor_B en 0,5 o 1, 90 o 250 niveles y pérdida máxima base de 600, 900 o 1.200 USD (576 combinaciones). Lo demás es la ganadora de H021: '
              'sin espera, nivel de riesgo 14 y la pérdida máxima baja a un octavo cuando el precio está en el 50 % de arriba del rango visto.',
    'mecanismo': 'En H021 la banda de 3 % con Δ de 2 días dio 1,01, 1,06 y 1,15 con base de 450, 600 y 900 USD (valor final de 5.859, 5.524 y 5.231 USD), '
                 'contra 0,46 a 0,72 con Δ de 3 y 4 días, y fue la única de las 540 combinaciones sobre 1,118. En promedio la banda de 3 % '
                 'compró más que la grilla (614 contra 412 compras) con 2,7 veces la caída (11,2 contra 4,1 %). No se sabe si 3 % es un '
                 'óptimo o solo la banda más angosta que se probó: con A en 1,5 USD y el precio en 100, el 3 % mide 3 USD y 1,5 de ellos '
                 'quedan a menos de A y se descartan; con 2 % mide 2 USD y quedan 0,5 útiles; con 6 % quedan 4,5. La parte que va en la '
                 'banda (80 % en H021) tampoco se movió: con 95 % casi todos los niveles juntos cerca del precio compran más, y con 60 % '
                 'quedan más repartidos hacia abajo. La base de 900 USD fue el borde de H021, así que se agrega 1.200. Son 32 días y un '
                 'solo camino de precios, y las 576 combinaciones corren sin semillas (la banda va en modo regular): la mejor sale de elegir '
                 'entre 576 y no se espera que se mantenga en vivo.',
    'comprobacion': 'La combinación de banda de 3 %, 80 % en la banda, Δ de 2 días, base de 900 USD, A en 1,5 USD, factor_B en 1 y 250 niveles es la '
                    'ganadora de H021 otra vez (1,151; 5.231 USD, peor caída de 8,5 %, 849 compras): tiene que dar lo mismo. Cuenta como mejora una '
                    'combinación con puntaje sobre 1,151 y 12 compras al año o más; las que no operan quedan como "sin operar". Mirar el promedio '
                    'por ancho de banda y por parte en la banda, sobre todo con Δ de 2 días, y no solo la mejor combinación. Mirar el valor final, la peor '
                    'caída (pesa la mitad en el puntaje), las compras y el máximo de OA. Si la ganadora queda en un borde (banda de 2 o de 6 %, '
                    '60 o 95 % en la banda, Δ de 2 o de 3 días, base de 600 o de 1.200, A de 1,5 o de 2,25, 90 niveles) la siguiente lo pasa; '
                    'factor_B de 1 y N de 250 son topes.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '90 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [90, 250]},
        'a': {'regla': 'A de 1,5 o 2,25 USD (1,5 es el piso)', 'inicial': 1.5, 'rango': (1.5, 2.25), 'opciones': [1.5, 2.25]},
        'factor_b': {'regla': 'factor_B de 0,5 o 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (0.5, 1.0), 'opciones': [0.5, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima base de 600, 900 o 1.200 USD; con el precio en el 50 % de arriba del rango visto baja a un octavo '
                                 '(75 a 150 USD)',
                        'inicial': 900.0, 'rango': (50.0, 1200.0), 'opciones': [600.0, 900.0, 1200.0]},
        'delta_h': {'regla': 'Cada 2 o 3 días', 'inicial': 48.0, 'rango': (48.0, 72.0), 'opciones': [48.0, 72.0]},
        'd': {'regla': 'Forma de los niveles: "b3_80" es el 80 % de los niveles en el 3 % de abajo del precio y el otro 20 % parejo en todo '
                       'el rango visto',
              'azar': False, 'semilla': None,
              'opciones': [f'b{a}_{w}' for a in (2, 3, 4, 6) for w in (60, 80, 95)]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

RATIO = 8
UMBRAL = 0.50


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
    # El precio está en el 50 % de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - UMBRAL:
        pm = p.perdida_max / RATIO
    if not e.actualiza:
        return Ajuste(perdida_max=pm)
    ancho_txt, peso_txt = p.d.split('_')
    ancho = int(ancho_txt[1:]) / 100
    peso = int(peso_txt) / 100
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles, perdida_max=pm)
