HIPOTESIS = {
    'id': 'H032',
    'activo': 'NVDA',
    'compara_con': 'H031',
    'cambio': 'El ancho de la banda pasa a depender de qué tan lejos está el precio de su máximo visto: con el precio a menos de 10 % del máximo la banda es de 5, 6 u 8 % bajo el precio y más lejos también de 5, 6 u 8 % (9 combinaciones, una de ellas la de 6 % siempre). '
              'Lo demás es la ganadora de H031: 80 % de los niveles en la banda y el resto parejo, A en 6 USD, factor_B en 0,7, pérdida máxima de 65 USD fuera de la zona de 30 % de arriba del rango visto y 40 USD dentro, espera de 35 %, Δ de 2 días, 250 niveles y nivel de riesgo 14. Cada combinación corre 60 semillas (540 corridas).',
    'mecanismo': 'En NVDA el ancho de la banda ha sido siempre fijo: con 80 % en la banda, 6, 8 y 10 % dieron 3,25, 2,94 y 2,67 en H029 y 4 y 5 % bajaron en H026, así que 6 % queda como promedio de lo probado. En GOOGL (H028) poner la banda angosta solo con el precio cerca del máximo subió el puntaje de 5,30 a 5,87, y en AMZN (H029) no sirvió. '
                 'Por año, en H029 (promedio de las 24 combinaciones con 80 % en la banda) los 6 % le ganan a 8 y 10 % en 2024 (+13.385, +12.543 y +11.609 USD), 2025 (+10.099, +9.661 y +8.945) y sobre todo 2026 (+6.609, +5.119 y +3.923), y pierden en 2023 (+1.810, +2.036 y +2.060). '
                 'La distancia del precio a su máximo visto (desde 2022-01-03) tiene mediana de 10,0, 7,8, 9,7 y 12,0 % en 2023 a 2026, y el precio está a menos de 10 % del máximo el 50, 64, 51 y 35 % de las horas de esos años. '
                 'Con el precio mediano de cada año (41,7, 114,9, 158,2 y 197,8 USD en 2023 a 2026) la banda de 6 % mide 2,5, 6,9, 9,5 y 11,9 USD contra A de 6 USD: en 2023 queda dentro de A. '
                 'No se sabe si el ancho que sirve cambia con la distancia al máximo ni si lo que importa es el ancho contra A; es un camino de precios y la espera de 35 % parte el 2022-01-24.',
    'comprobacion': 'La combinación de banda de 6 % siempre (c06_l06) es la ganadora de H031 otra vez (3,311; 35.461 USD, peor caída de 46,4 %; el promedio de sus 45 semillas fue 3,331) y tiene que dar parecido con 60 semillas. Cuenta como mejora una combinación con puntaje sobre 3,311 y 12 compras al año o más. '
                    'Mirar el promedio por banda de cerca (5, 6 y 8 %) y por banda de lejos (5, 6 y 8 %), el resultado por año (2023 a 2026), la peor caída (pesa la mitad en el puntaje), el máximo de OA y las corridas quemadas. '
                    'Si la ganadora queda en un borde (5 u 8 % en cerca o en lejos) la siguiente lo pasa; si gana c06_l06, la banda fija de 6 % queda como regla.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD fuera de la zona de 30 % de arriba del rango visto; dentro vale 40 USD',
                        'inicial': 65.0, 'rango': (40.0, 65.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Ancho de la banda según la distancia al máximo visto: "c05_l08" es banda de 5 % bajo el precio si el precio está a menos de 10 % de su máximo y de 8 % si está más lejos. '
                       'El 80 % de los niveles va en la banda y el resto parejo, al azar (la semilla fija el sorteo); espera de 35 % antes de poner niveles',
              'azar': True, 'semilla': 0, 'semillas': 60, 'opciones': ['c05_l05', 'c05_l06', 'c05_l08', 'c06_l05', 'c06_l06', 'c06_l08', 'c08_l05', 'c08_l06', 'c08_l08']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO = 0.8
DISTANCIA = 0.10
ZONA = 0.30
PM_ZONA = 40.0
ESPERA = 0.35


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    pm = PM_ZONA if (pos is not None and pos >= 1.0 - ZONA) else p.perdida_max
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    cerca_txt, lejos_txt = p.d.split('_')
    cerca = int(cerca_txt[1:]) / 100
    lejos = int(lejos_txt[1:]) / 100
    # Qué tan abajo está el precio del máximo visto (0 = en el máximo).
    ancho = cerca if (e.maximo - e.precio) / e.maximo <= DISTANCIA else lejos
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
