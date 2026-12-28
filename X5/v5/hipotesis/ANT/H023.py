HIPOTESIS = {
    'id': 'H023',
    'activo': 'ANT',
    'compara_con': 'H022',
    'cambio': 'Se mueve el tope de OA de la ganadora de H022, que con la banda sí aprieta: la pérdida máxima base (la que vale con el precio en la mitad '
              'de abajo del rango visto) de 900, 1.200, 1.500 o 1.800 USD, y cuánto baja con el precio en la mitad de arriba (a un cuarto, un octavo o '
              'un dieciseisavo). Se cruza con cuatro formas de niveles (grilla pareja, 80 % o 95 % en la banda de 3 %, y 60 % en la de 6 %), Δ de 2 o '
              '3 días, A en 1,5, 1,875 o 2,25 USD y 90 o 250 niveles (576 combinaciones). Lo demás es la ganadora de H022: factor_B en 1, sin espera y '
              'nivel de riesgo 14.',
    'mecanismo': 'En la mejor corrida de H022 las OA están en el tope de OA el 36,9 % de las horas y sobre el 90 % del tope el 42,6 %; en la grilla de '
                 'H019 era el 1,4 %. El tope es floor(0,99 x cuenta / pérdida máxima) y va de 3 a 49 OA. Con el precio en la mitad de abajo del rango '
                 'visto la pérdida máxima es la base (900 USD) y el tope es de 3 OA: el 2026-11-24, con el precio en 83,6 USD (cerca del mínimo '
                 'de 75,6), había 3 OA y el tope era 3. En la mitad de arriba (80,2 % de las horas) la pérdida máxima es 112,5 USD y el tope de unas '
                 '29 OA con la cuenta en 3.290 USD (la mediana). Ejemplo con la cuenta en 3.290 USD: si baja a un cuarto (225 USD) el tope es 14, a un '
                 'octavo 28 y a un dieciseisavo 57. En H021 la base de 450, 600 y 900 USD dio 1,01, 1,06 y 1,15 con la banda de 3 % y Δ de 2 días: menos '
                 'tope en las caídas fue mejor, así que se sigue hacia arriba. En H016 la zona de arriba de un cuarto, un sexto y un octavo daba lo '
                 'mismo, pero con la grilla y con el tope sin apretar. No se sabe si con la banda eso cambia. Son 32 días y un solo camino de precios, y '
                 'las 576 combinaciones corren sin semillas: la mejor sale de elegir entre muchas.',
    'comprobacion': 'La combinación de banda de 3 % con 95 % de los niveles, un octavo, base de 900 USD, Δ de 2 días, A en 1,5 USD y 250 niveles es la ganadora '
                    'de H022 otra vez (1,183; 5.347 USD, peor caída de 8,5 %, 831 compras): tiene que dar lo mismo. Cuenta como mejora una combinación '
                    'con puntaje sobre 1,183 y 12 compras al año o más; las que no operan quedan como "sin operar". Mirar el promedio por base y por '
                    'cuánto baja la zona: si la base de 1.500 y 1.800 sube sobre 900, menos tope en las caídas sigue ayudando; si baja, el óptimo '
                    'quedó entre 900 y 1.500. Mirar las compras, el valor final y la peor caída (pesa la mitad en el puntaje). Si la ganadora queda en un borde '
                    '(base de 900 o de 1.800, un cuarto o un dieciseisavo, Δ de 2 o de 3 días, A de 1,5 o de 2,25, 90 niveles) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '90 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [90, 250]},
        'a': {'regla': 'A de 1,5, 1,875 o 2,25 USD (1,5 es el piso)', 'inicial': 1.5, 'rango': (1.5, 2.25), 'opciones': [1.5, 1.875, 2.25]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 900, 1.200, 1.500 o 1.800 USD; con el precio en el 50 % de arriba del rango visto baja a un cuarto, '
                                 'un octavo o un dieciseisavo (56 a 450 USD)',
                        'inicial': 900.0, 'rango': (50.0, 1800.0), 'opciones': [900.0, 1200.0, 1500.0, 1800.0]},
        'delta_h': {'regla': 'Cada 2 o 3 días', 'inicial': 48.0, 'rango': (48.0, 72.0), 'opciones': [48.0, 72.0]},
        'd': {'regla': 'Forma de los niveles y cuánto baja la pérdida máxima arriba: "b3-95_8" es el 95 % de los niveles en el 3 % de abajo del precio, '
                       'el otro 5 % parejo, y un octavo de la pérdida máxima con el precio en el 50 % de arriba del rango visto; "pareja_8" es la grilla '
                       'equidistante',
              'azar': False, 'semilla': None,
              'opciones': [f'{f}_{r}' for f in ('pareja', 'b3-95', 'b3-80', 'b6-60') for r in (4, 8, 16)]},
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
