HIPOTESIS = {
    'id': 'H026',
    'activo': 'AMZN',
    'compara_con': 'H025',
    'cambio': 'La banda de niveles deja de ser un porcentaje del precio y pasa a empezar justo a A de distancia del precio: va desde (precio - A) hasta (precio - A x (1 + k)), con k de 0,25, 0,5, 1 y 2 (el ancho es k veces A, '
              'o sea 3,75, 7,5, 15 y 30 USD con A en 15 USD), con el 95 o el 99 % de los niveles en ella y el resto parejo. El control es la banda de 8 % de H025 con los mismos pesos. Se cruza con 200 o 250 niveles libres '
              '(20 combinaciones). Lo demás es la ganadora de H025: pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto y 74 USD dentro, A en 15 USD, factor_B en 0,1, Δ de 3 días, espera de 100 % antes de poner niveles y nivel de riesgo 14. '
              'Cada combinación corre 28 semillas (560 corridas).',
    'mecanismo': 'A en 15 USD es el 12,2 y el 11,8 % del precio mediano de 2022 y 2023 (122,7 y 126,6 USD), el 8,2 % en 2024 y el 6,8 y el 6,0 % en 2025 y 2026. La banda de 8 % mide 9,8, 10,1, 14,7, 17,8 y 20,1 USD en esos años, así que en 2022 y '
                 '2023 cae entera dentro de A y en 2025 y 2026 solo le quedan 2,8 y 5,1 USD a más de A del precio. En la mejor corrida de H025 el promedio de niveles que quedan a menos de A del precio es 107,5, 65,6, 21,9, 4,1 y 7,9 por actualización '
                 'en 2022 a 2026 (de 125, 219, 229, 232 y 234 niveles): en 2023 casi un tercio de los niveles se descarta y en 2025 casi ninguno; no se miró cómo quedan repartidos en la franja que queda a más de A del precio. En H025 la banda de 6, 8, 10 y 12 % con el 95 % dio 8,37, 8,76, 8,12 y 7,15: '
                 'el óptimo en porcentaje es 8 %, y como en 2026 8 % es A más 2 % del precio, puede ser que lo que cuente sea la distancia a A y no el porcentaje. No se sabe cuánto de la '
                 'mejora de H025 viene de poner los niveles justo bajo A. Con N en 250 el máximo de OA llegó a 262 en H025: las OA ocupan la mitad de la lista (112 de 228 niveles en promedio), y no se ha probado 200. '
                 'Es un camino de precios y A en 15 USD es fijo.',
    'comprobacion': 'El control es la banda de 8 % con el 95 % de los niveles y 250 niveles libres: es la ganadora de H025 (8,911; 43.278 USD, peor caída de 56,3 %; el promedio de sus 12 semillas fue 8,966), y con 28 semillas tiene que dar parecido. '
                    'Cuenta como mejora una combinación con puntaje sobre 8,911 y 12 compras al año o más. Mirar el promedio por k (0,25, 0,5, 1 y 2) contra el 8 %, por peso (95 y 99 %) y por número de niveles, la peor caída (pesa la mitad en el puntaje), '
                    'el máximo de OA, los niveles descartados por quedar a menos de A (`distancia_menor_a_A`) y el resultado por año. Si la ganadora queda en un borde (k de 0,25 o de 2, 99 % en la banda, 200 niveles) la siguiente lo pasa; si los k de A '
                    'quedan bajo el 8 %, la distancia a A no es lo que importa y la banda en porcentaje del precio era mejor.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '200 o 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250), 'opciones': [200, 250]},
        'a': {'regla': 'Siempre 15 USD', 'inicial': 15.0, 'rango': (15.0, 15.0)},
        'factor_b': {'regla': 'Siempre 0,1', 'inicial': 0.1, 'rango': (0.1, 0.1)},
        'perdida_max': {'regla': 'Pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto; dentro vale 74 USD',
                        'inicial': 85.0, 'rango': (74.0, 85.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Forma de los niveles: "k50_w95" es el 95 % de los niveles en una banda que va desde A bajo el precio hasta 1,5 veces A bajo el precio (ancho de 0,5 veces A) y el 5 % parejo; "b8_w95" es el 95 % en el 8 % de abajo del '
                       'precio (el control). Espera de 100 % antes de poner niveles (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 28, 'opciones': ['k25_w95', 'k25_w99', 'k50_w95', 'k50_w99', 'k100_w95', 'k100_w99', 'k200_w95', 'k200_w99', 'b8_w95', 'b8_w99']},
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
    tipo_txt, peso_txt = p.d.split('_')
    peso = int(peso_txt[1:]) / 100
    if tipo_txt[0] == 'b':
        banda = niv.tramo((1.0 - int(tipo_txt[1:]) / 100) * e.precio, e.precio)
    else:
        k = int(tipo_txt[1:]) / 100
        banda = niv.tramo(e.precio - e.a * (1.0 + k), e.precio - e.a)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, banda), (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
