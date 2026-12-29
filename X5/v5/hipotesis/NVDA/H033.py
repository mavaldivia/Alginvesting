HIPOTESIS = {
    'id': 'H033',
    'activo': 'NVDA',
    'compara_con': 'H032',
    'cambio': 'Se baja la cantidad de niveles libres de 250 (el máximo permitido) a 200, 160, 120 y 80 con la pérdida máxima de dentro de la zona en 40 o 45 USD (10 combinaciones). '
              'Lo demás es la ganadora de H032: banda de 6 % con el 80 % de los niveles al azar y el resto parejo, A en 6 USD, factor_B en 0,7, pérdida máxima de 65 USD fuera de la zona de 30 % de arriba del rango visto, espera de 35 %, Δ de 2 días y nivel de riesgo 14. '
              'Cada combinación corre 54 semillas (540 corridas).',
    'mecanismo': 'NVDA lleva toda la serie desde H020 en 250 niveles, que es el máximo permitido, y no se puede pasar hacia arriba: solo se puede ver si el puntaje cae hacia abajo, o sea si 250 es un borde. '
                 'La única prueba de la cantidad de niveles es de H006 (antes de la banda, A en 6 USD, factor_B en 1 y pérdida máxima de 50 USD, una corrida por valor): 180 niveles dieron 1,00 y 120, 80, 40 y 20 dieron 0,68, 0,64, 0,51 y 0,47, así que bajar empeoraba; con la banda de 6 % y niveles al azar no se ha vuelto a medir. '
                 'Con el precio mediano de 2026 (197,8 USD) la banda de 6 % mide 11,9 USD, y el 80 % de 250, 200, 160, 120 y 80 niveles son 200, 160, 128, 96 y 64 dentro de ella: unos 0,06, 0,07, 0,09, 0,12 y 0,19 USD entre niveles, contra A de 6 USD. '
                 'No se sabe si los niveles de más solo llenan la misma zona sin comprar más o si cada nivel es una compra posible; en H007 más niveles con la banda angosta quemaba la cuenta (las OA llenan todo). '
                 'Es un camino de precios y la espera de 35 % parte el 2022-01-24.',
    'comprobacion': 'La combinación de 250 niveles y 40 USD dentro de la zona es la ganadora de H032 otra vez (3,324; 35.828 USD, peor caída de 48,6 %; el promedio de sus 60 semillas fue 3,342) y tiene que dar parecido con 54 semillas. Cuenta como mejora una combinación con puntaje sobre 3,324 y 12 compras al año o más. '
                    'Mirar el promedio por cantidad de niveles (80, 120, 160, 200 y 250) y por pérdida máxima de dentro (40 y 45), el valor final, las compras, la peor caída (pesa la mitad en el puntaje), el máximo de OA y las corridas quemadas. '
                    'Si el promedio sube al bajar los niveles, 250 era un borde y el óptimo está más abajo; si baja siempre, 250 es el óptimo y queda como regla.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 80, 120, 160, 200 o 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250), 'opciones': [80, 120, 160, 200, 250]},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD fuera de la zona de 30 % de arriba del rango visto; dentro vale 40 o 45 USD (va en la etiqueta d)',
                        'inicial': 65.0, 'rango': (40.0, 65.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Pérdida máxima de dentro de la zona de 30 % de arriba del rango visto: "p45" son 45 USD. '
                       'Niveles al azar con el 80 % en la banda del 6 % bajo el precio y el 20 % parejo, y espera de 35 % antes de poner niveles (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 54, 'opciones': ['p40', 'p45']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO = 0.8
ANCHO = 0.06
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
    pm_zona = float(p.d[1:])
    pos = _posicion(e)
    pm = pm_zona if (pos is not None and pos >= 1.0 - ZONA) else p.perdida_max
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
