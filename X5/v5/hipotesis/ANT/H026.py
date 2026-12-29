HIPOTESIS = {
    'id': 'H026',
    'activo': 'ANT',
    'compara_con': 'H025',
    'cambio': 'Con niveles al azar y 24 semillas por combinación se mira el ancho de la banda bajo el precio (2, 3, 4 o 5 %), la parte de los niveles en ella (95 o 99 %) y A en 1,875, 2,0625 o 2,25 USD (24 combinaciones). '
              'Lo demás es la ganadora de H025: base de la pérdida máxima de 2.400 USD que baja a la mitad con el precio en el 50 % de arriba del rango visto, Δ de 2 días, factor_B en 1, 250 niveles, '
              'sin espera y nivel de riesgo 14. Cada combinación corre 24 semillas (576 corridas).',
    'mecanismo': 'En H025 los niveles al azar de la zona de H024 dieron 1,196 de promedio (30 semillas, desvío de 0,065) contra 1,333 de la grilla, y la banda de 3 % fue la única que se probó con azar. En ANT el precio va de 77,25 a 155,1 USD en las 439 horas '
                 '(parte en 98,27 y termina en 143,9), así que la banda de 3 % mide entre 2,3 y 4,6 USD, de 1,2 a 2,5 veces A en 1,875 USD; con 2 % mide entre 1,5 y 3,1 USD y con 5 % entre 3,9 y 7,8 USD. '
                 'En H025 la parte en la banda de 95 contra 80 % dio 1,07 contra 1,01 (con la mitad de la pérdida máxima y banda de 3 %) y A de 1,875 y 2,25 USD dieron 1,12 y 1,11: meseta entre los dos. '
                 'En la mejor corrida de H025 las OA están en el tope el 45,6 % de las horas, con un máximo de 3 OA a la vez y un tope mediano de 2: el tope aprieta con la base de 2.400 USD, así que el ancho de la banda cambia '
                 'cuáles niveles se llenan antes de llegar a ese tope. No se sabe si una banda más ancha o más angosta que 3 % da más o menos con niveles al azar. '
                 'Son 32 días y un solo camino de precios (el precio sube de 98 a 144 USD): puede ser que una banda cerca del precio compre caídas chicas dentro de una subida, pero no se midió.',
    'comprobacion': 'La combinación de banda de 3 %, 95 % en ella y A en 1,875 USD es la de H025 con 24 semillas (1,196 con 30; 4.192 USD, peor caída de 0,8 %, 193 compras) y tiene que dar parecido. Cuenta como mejora un promedio de combinación sobre 1,333 (la grilla de H024) '
                    'con 12 compras al año o más; sobre 1,196 solo mejora el azar. Mirar el promedio y el desvío por ancho (2, 3, 4 y 5 %), por parte en la banda (95 y 99 %) y por A, las compras, el valor final y la peor caída (pesa la mitad). Si la ganadora queda '
                    'en un borde (banda de 2 o 5 %, 99 %, A de 1,875 o 2,25 USD) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 1,875, 2,0625 o 2,25 USD', 'inicial': 2.0625, 'rango': (1.875, 2.25), 'opciones': [1.875, 2.0625, 2.25]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad (1.200 USD)',
                        'inicial': 2400.0, 'rango': (1200.0, 2400.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Forma de los niveles y cuánto baja la pérdida máxima arriba: "b3-95_2" es el 95 % de los niveles en el 3 % de abajo del precio, '
                       'el otro 5 % parejo, y la mitad de la pérdida máxima con el precio en el 50 % de arriba del rango visto. Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 24, 'opciones': ['b2-95_2', 'b2-99_2', 'b3-95_2', 'b3-99_2', 'b4-95_2', 'b4-99_2', 'b5-95_2', 'b5-99_2']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = 0.50


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    forma_txt, ratio_txt = p.d.split('_')
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en el 50 % de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - UMBRAL:
        pm = p.perdida_max / int(ratio_txt)
    if not e.actualiza:
        return Ajuste(perdida_max=pm)
    ancho_txt, peso_txt = forma_txt[1:].split('-')
    ancho = int(ancho_txt) / 100
    peso = int(peso_txt) / 100
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles, perdida_max=pm)
