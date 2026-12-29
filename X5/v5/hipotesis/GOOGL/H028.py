HIPOTESIS = {
    'id': 'H028',
    'activo': 'GOOGL',
    'compara_con': 'H027',
    'cambio': 'El ancho de la banda pasa a depender de qué tan lejos está el precio de su máximo visto: con el precio a menos de 6 o 10 % del máximo la banda es angosta (6 u 8 % bajo el precio) y más lejos es de 10 o 14 %, contra 10 % siempre (9 combinaciones). '
              'Lo demás es la ganadora de H026: espera de 40 % antes de poner niveles, 99 % de los niveles en la banda y el resto parejo, 250 niveles al azar, A en 3,5 USD, pérdida máxima fija de 70 USD, Δ de 7 días, factor_B en 1 y nivel de riesgo 14. '
              'Cada combinación corre 60 semillas (540 corridas).',
    'mecanismo': 'En H027 las bandas angostas en USD (12 y 16 USD) dieron +10.828 y +8.629 USD en 2025 contra +6.024 con 10 % del precio, y -6.124 y -6.658 en 2026 contra +6.851: ganan en un año de subida y se hunden en el siguiente. '
                 'La volatilidad no separa los dos años (el ATR en % mediano es 0,81 % en 2025 y 0,78 % en 2026) y la tendencia de 50 velas (trend_slope_50) separa las medianas (+1,47 y -0,13 %) pero no las horas (el 58 y el 49 % de las horas tienen pendiente positiva). '
                 'La distancia del precio a su máximo visto sí cambia por año: la mediana es 6,2, 5,9 y 6,5 % en 2023 a 2025 y 12,8 y 14,0 % en 2022 y 2026, y el precio está a menos de 6 % del máximo el 27, 48, 50, 48 y 21 % de las horas de 2022 a 2026 (a menos de 10 %: 41, 62, 64, 56 y 28 %). '
                 'No se sabe si esa distancia es la señal o solo coincide con los años en que la banda angosta ganó; las compras de las bandas angostas de 2025 y 2026 no se miraron una por una. La banda de 6 y 8 % del precio mide 11,6 y 15,4 USD con el precio de 2025 (193 mediana) y 20 y 26,6 USD con el de 2026 (332,9); '
                 'los 12 y 16 USD de H027 eran el 6,2 y el 8,3 % en 2025 y el 3,6 y el 4,8 % en 2026. En H007 la banda de 5 % dio 1,168 contra 1,252 con 10 % y la de 3 % se rompió. Es un camino de precios y la espera de 40 % parte el 2022-05-23.',
    'comprobacion': 'La combinación de banda de 10 % siempre (p10) es la ganadora de H026 otra vez (5,269; 27.834 USD, peor caída de 62,6 %; el promedio de sus 28 semillas fue 5,296) y tiene que dar parecido con 60 semillas. Cuenta como mejora una combinación con puntaje sobre 5,269 y 12 compras al año o más. '
                    'Mirar el promedio por distancia (6 y 10 %), por banda angosta (6 y 8 %) y por banda de lejos (10 y 14 %), el resultado por año (2025 y 2026, donde la banda angosta se separó), la peor caída (pesa la mitad en el puntaje), el máximo de OA y las corridas quemadas. '
                    'Si la ganadora queda en un borde (distancia de 6 o 10 %, banda angosta de 6 u 8 %, banda de lejos de 14 %) la siguiente lo pasa; si gana p10, el ancho fijo en porcentaje queda como regla.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 3,5 USD', 'inicial': 3.5, 'rango': (3.5, 3.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 70 USD', 'inicial': 70.0, 'rango': (70.0, 70.0)},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'Ancho de la banda según la distancia al máximo visto: "m06_b08_w14" es banda de 8 % bajo el precio si el precio está a menos de 6 % de su máximo y de 14 % si está más lejos; "p10" es 10 % siempre. '
                       'El 99 % de los niveles va en la banda y el resto parejo; espera de 40 % antes de poner niveles (el rango visto tiene que llegar al 40 % del precio; la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 60, 'opciones': ['p10', 'm06_b06_w10', 'm06_b08_w10', 'm10_b06_w10', 'm10_b08_w10', 'm06_b06_w14', 'm06_b08_w14', 'm10_b06_w14', 'm10_b08_w14']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ESPERA = 0.40
PESO = 0.99
ANCHO_BASE = 0.10


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.niveles and (e.maximo - e.minimo) / e.precio < ESPERA:
        return None
    ancho = ANCHO_BASE
    if p.d != 'p10':
        dist_txt, cerca_txt, lejos_txt = p.d.split('_')
        distancia = int(dist_txt[1:]) / 100
        cerca = int(cerca_txt[1:]) / 100
        lejos = int(lejos_txt[1:]) / 100
        # Qué tan abajo está el precio del máximo visto (0 = en el máximo).
        ancho = cerca if (e.maximo - e.precio) / e.maximo <= distancia else lejos
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles)
