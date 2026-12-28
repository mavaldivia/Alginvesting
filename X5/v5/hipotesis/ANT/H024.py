HIPOTESIS = {
    'id': 'H024',
    'activo': 'ANT',
    'compara_con': 'H023',
    'cambio': 'Se pasan los bordes del tope de OA de la ganadora de H023 (base de 1.800 USD, un cuarto arriba, Δ de 2 días, A en 1,5 USD): pérdida máxima base de 1.800, 2.100, '
              '2.400 o 2.700 USD y cuánto baja con el precio en la mitad de arriba del rango visto (no baja, a la mitad o a un cuarto), cuatro formas de niveles '
              '(grilla pareja, 80 o 95 % en la banda de 3 %, y 60 % en la de 6 %), Δ de 1 o 2 días, A en 1,5, 1,875 o 2,25 USD y factor_B en 0,75 o 1 (576 combinaciones). Lo demás es la '
              'ganadora de H023: 250 niveles, sin espera y nivel de riesgo 14.',
    'mecanismo': 'En la mejor corrida de H023 las OA están en el tope de OA el 43,5 % de las horas; el tope va de 1 a 10 OA y la mediana es 6, con la cuenta en 3.140 USD (la mediana). '
                 'Con la pérdida máxima base de 1.800 USD (el precio en la mitad de abajo del rango visto, 87 de las 439 horas) el tope es 1 OA, y con 450 USD (un cuarto, el precio en la '
                 'mitad de arriba, 352 horas) es 6 o 7. El tope es floor(0,99 x cuenta / pérdida máxima): con la cuenta en 3.000 USD da 1 OA con 1.800 y con 2.700 USD y 6 con 450; con '
                 '3.000 USD o más de base el tope parte en 0 y no se compra nunca. En H023 un cuarto, un octavo y un dieciseisavo dieron 0,89, 0,84 y 0,78 con '
                 'valor final de 3.475, 3.636 y 3.977 USD y peor caída de 2,8, 5,0 y 8,5 %, y la base de 900, 1.200, 1.500 y 1.800 USD dio 0,81, 0,83, 0,85 y 0,86: menos tope sube el puntaje porque la caída '
                 'pesa la mitad y la de ANT es pequeña. Con tope cero el valor final queda en 3.000 USD y el puntaje en 0,88 (w1 x 1 con la caída en 0), por debajo de la mejor (1,323), así que '
                 'hay un óptimo adentro y se busca dónde. Son 32 días y un solo camino de precios; la mejor sale de elegir entre 576 combinaciones sin semillas.',
    'comprobacion': 'La combinación de banda de 3 % con 80 % de los niveles, un cuarto, base de 1.800 USD, Δ de 2 días, A en 1,5 USD, factor_B en 1 y 250 niveles es la ganadora de H023 '
                    'otra vez (1,323; 4.831 USD, peor caída de 2,1 %, 378 compras): tiene que dar lo mismo. Cuenta como mejora una combinación con puntaje sobre 1,323 y 12 compras al '
                    'año o más; las que no operan quedan como "sin operar". Mirar el promedio por base (1.800 a 2.700) y por cuánto baja la zona de arriba: si sigue subiendo, el óptimo está más allá; si baja, el '
                    'óptimo quedó entre 1.800 y 2.700. Mirar las compras, el valor final y la peor caída (pesa la mitad), y cuántas combinaciones quedan en "sin operar". Si la ganadora queda en un borde (base de 1.800 o '
                    '2.700, sin bajar o un cuarto, Δ de 1 o de 2 días, A de 1,5 o 2,25, factor_B de 0,75 o 1) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 1,5, 1,875 o 2,25 USD (1,5 es el piso)', 'inicial': 1.5, 'rango': (1.5, 2.25), 'opciones': [1.5, 1.875, 2.25]},
        'factor_b': {'regla': 'factor_B de 0,75 o 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (0.75, 1.0), 'opciones': [0.75, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima base de 1.800, 2.100, 2.400 o 2.700 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad o a un cuarto '
                                 '(450 a 2.700 USD)',
                        'inicial': 1800.0, 'rango': (450.0, 2700.0), 'opciones': [1800.0, 2100.0, 2400.0, 2700.0]},
        'delta_h': {'regla': 'Cada 1 o 2 días', 'inicial': 48.0, 'rango': (24.0, 48.0), 'opciones': [24.0, 48.0]},
        'd': {'regla': 'Forma de los niveles y cuánto baja la pérdida máxima arriba: "b3-95_4" es el 95 % de los niveles en el 3 % de abajo del precio, '
                       'el otro 5 % parejo, y un cuarto de la pérdida máxima con el precio en el 50 % de arriba del rango visto; "_1" es no bajarla; "pareja_4" es la grilla '
                       'equidistante',
              'azar': False, 'semilla': None,
              'opciones': [f'{f}_{r}' for f in ('pareja', 'b3-95', 'b3-80', 'b6-60') for r in (1, 2, 4)]},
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
    if forma_txt == 'pareja':
        return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles, perdida_max=pm)
    ancho_txt, peso_txt = forma_txt[1:].split('-')
    ancho = int(ancho_txt) / 100
    peso = int(peso_txt) / 100
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles, perdida_max=pm)
