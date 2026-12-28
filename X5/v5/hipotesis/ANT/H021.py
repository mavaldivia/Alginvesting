HIPOTESIS = {
    'id': 'H021',
    'activo': 'ANT',
    'compara_con': 'H018',
    'cambio': 'Se vuelve a probar cómo se reparten los niveles, ahora que el tope de OA ya no aprieta: grilla pareja, o el 80 % de los niveles en una '
              'banda de 3, 5, 10 o 20 % bajo el precio y el otro 20 % parejo. Se cruza con Δ de 2, 3 o 4 días, A en 1,5, 1,875 o 2,25 USD, '
              'factor_B en 0,5 o 1, 90 o 250 niveles y pérdida máxima base de 450, 600 o 900 USD (540 combinaciones). Lo demás es la '
              'ganadora de H018: sin espera, nivel de riesgo 14 y la pérdida máxima baja a un octavo cuando el precio está en el 50 % de '
              'arriba del rango visto.',
    'mecanismo': 'En H008 la forma de los niveles no movió nada (puntaje de 0,817 con la grilla y de 0,803 a 0,804 con la banda de 20, 10, 5 y 2 %), '
                 'con pérdida máxima de 550 USD y un tope de unas 4 OA, y la grilla llegó a 4 OA a la vez: la idea era que lo que limitaba '
                 'era el tope y no dónde iban los niveles. Después la regla de tope por posición subió el tope (en la mejor de H019 el tope '
                 'va de 4 a 58 OA y las OA máximas son 38) y esa mejor de H019 tiene OA sobre el cupo solo en el 1,4 % de las horas '
                 '(6 de 439). Con el tope suelto la forma sí podría importar. Ejemplo con el precio en 100 USD y el rango visto entre 75,6 y unos 155: '
                 'la grilla de 250 niveles deja 77 bajo el precio (250 x (100 - 75,6) / (155 - 75,6)); con la banda de 5 y el 80 %, 200 niveles '
                 'caen entre 95 y 100 USD, más unos 15 de la parte pareja bajo el precio. Más niveles cerca del precio podrían comprar más '
                 'en las bajadas chicas, que en ANT son las que hay (el precio subió de 98 a unos 155 en 32 días con una caída de 23 % al medio), '
                 'pero con A en 1,5 USD los niveles a menos de A del precio se descartan, así que una banda de 3 % (3 USD de ancho con el '
                 'precio en 100) deja pocos niveles útiles. No se sabe cuál ancho rinde más. Son 32 días y un solo camino de precios, así '
                 'que una diferencia chica entre formas no se puede distinguir de ruido.',
    'comprobacion': 'La combinación de grilla pareja, A en 1,5 USD, factor_B en 1, 250 niveles, base de 600 USD y Δ de 3 días es la ganadora de H018 '
                    'otra vez (1,111, 4.337 USD, peor caída de 3,6 %): tiene que dar lo mismo. Cuenta como mejora una combinación con puntaje '
                    'sobre 1,118 (la mejor de ANT, de H019) y 12 compras al año o más; las que no operan quedan como "sin operar". Mirar el '
                    'promedio por forma: si la banda sube sobre la grilla en el promedio y no solo en la mejor, la forma importa con el '
                    'tope suelto; si sigue igual (como en H008), el tope no era la razón. Mirar el valor final, la peor caída, las compras y el máximo '
                    'de OA. Si la ganadora queda en un borde (banda de 3 o de 20 %, Δ de 2 o de 4 días, A de 1,5 o de 2,25, base de 450 o de '
                    '900, 90 niveles) la siguiente lo pasa; factor_B de 1 y N de 250 son topes.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '90 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [90, 250]},
        'a': {'regla': 'A de 1,5, 1,875 o 2,25 USD (1,5 es el piso)', 'inicial': 1.5, 'rango': (1.5, 2.25), 'opciones': [1.5, 1.875, 2.25]},
        'factor_b': {'regla': 'factor_B de 0,5 o 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (0.5, 1.0), 'opciones': [0.5, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima base de 450, 600 o 900 USD; con el precio en el 50 % de arriba del rango visto baja a un octavo '
                                 '(56 a 112,5 USD)',
                        'inicial': 600.0, 'rango': (50.0, 900.0), 'opciones': [450.0, 600.0, 900.0]},
        'delta_h': {'regla': 'Cada 2, 3 o 4 días', 'inicial': 72.0, 'rango': (48.0, 96.0), 'opciones': [48.0, 72.0, 96.0]},
        'd': {'regla': 'Forma de los niveles: "pareja" es la grilla equidistante entre el mínimo y el máximo vistos, "b5" es el 80 % de los niveles '
                       'en el 5 % de abajo del precio y el otro 20 % parejo',
              'azar': False, 'semilla': None, 'opciones': ['pareja', 'b3', 'b5', 'b10', 'b20']},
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
    if p.d == 'pareja':
        return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles, perdida_max=pm)
    ancho = int(p.d[1:]) / 100
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((0.8, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (0.2, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles, perdida_max=pm)
