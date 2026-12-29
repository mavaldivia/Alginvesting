HIPOTESIS = {
    'id': 'H029',
    'activo': 'AMZN',
    'compara_con': 'H028',
    'cambio': 'El ancho de la banda pasa a depender de qué tan lejos está el precio de su máximo visto: con el precio a menos de 6 o 10 % del máximo la banda es angosta (4 o 5 % bajo el precio) y más lejos es de 6 u 8 %, contra 6 % siempre (9 combinaciones). '
              'Lo demás es la ganadora de H028: A en 15 USD, 99,5 % de los niveles en la banda y el resto parejo, 250 niveles al azar, pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto y 74 USD dentro, factor_B en 0,1, Δ de 3 días, espera de 100 % antes de poner niveles '
              'y nivel de riesgo 14. Cada combinación corre 60 semillas (540 corridas).',
    'mecanismo': 'En H028 la banda de 6, 7 y 8 % con A fijo dio 9,91, 9,66 y 9,18: la más angosta gana y 6 % es el borde de lo probado. En GOOGL (H028) poner la banda más angosta solo cuando el precio está cerca de su máximo visto subió el puntaje de 5,30 a 5,87, '
                 'y la banda angosta fija en USD ganaba en el año de subida y perdía en el siguiente. En AMZN la distancia del precio a su máximo visto (desde la partida del 2022-12-19) tiene mediana de 4,7, 4,4 y 3,8 % en 2022 a 2024 y de 9,9 y 10,9 % en 2025 y 2026, '
                 'y está a menos de 10 % el 100, 71, 89, 50 y 42 % de las horas de 2022 a 2026 (a menos de 6 %: 79, 58, 68, 27 y 19 %). Con la banda de 4 y 5 % de A en 15 USD, ese ancho es de 4,6 a 12,5 USD con el precio de 2022 a 2026 en 114 a 251 USD (mediana de cada año), o sea de 0,3 a 0,8 veces A. '
                 'No se sabe si una banda más angosta que 6 % sirve en AMZN (no se ha probado ni fija) ni si la distancia al máximo es la señal que importa; los niveles de la banda cerca del precio quedan a menos de A hasta que el precio sube, '
                 'y la banda de 4 % puede dejar casi todos los niveles dentro de A del precio. Es un camino de precios y la espera de 100 % parte el 2022-12-19.',
    'comprobacion': 'La combinación de banda de 6 % siempre (p06) es la ganadora de H028 otra vez (9,829; 47.045 USD, peor caída de 54,2 %; el promedio de sus 45 semillas fue 9,907) y tiene que dar parecido con 60 semillas. Cuenta como mejora una combinación con puntaje sobre 9,829 y 12 compras al año o más. '
                    'Mirar el promedio por distancia (6 y 10 %), por banda de cerca (4 y 5 %) y por banda de lejos (6 y 8 %), el resultado por año (2022 a 2024 con el precio cerca del máximo y 2025 y 2026 lejos), la peor caída (pesa la mitad en el puntaje), el máximo de OA y las corridas quemadas (una banda de 4 % puede romper). '
                    'Si la ganadora queda en un borde (distancia de 6 o 10 %, banda de cerca de 4 %, banda de lejos de 6 u 8 %) la siguiente lo pasa; si gana p06, la banda fija de 6 % queda como regla.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 15 USD', 'inicial': 15.0, 'rango': (15.0, 15.0)},
        'factor_b': {'regla': 'Siempre 0,1', 'inicial': 0.1, 'rango': (0.1, 0.1)},
        'perdida_max': {'regla': 'Pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto; dentro vale 74 USD',
                        'inicial': 85.0, 'rango': (74.0, 85.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Ancho de la banda según la distancia al máximo visto: "m10_b05_w08" es banda de 5 % bajo el precio si el precio está a menos de 10 % de su máximo y de 8 % si está más lejos; "p06" es 6 % siempre. '
                       'El 99,5 % de los niveles va en la banda y el resto parejo; espera de 100 % antes de poner niveles (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 60, 'opciones': ['p06', 'm06_b04_w06', 'm06_b05_w06', 'm10_b04_w06', 'm10_b05_w06', 'm06_b04_w08', 'm06_b05_w08', 'm10_b04_w08', 'm10_b05_w08']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.50
ESPERA = 1.0
PM_ZONA = 74.0
PESO = 0.995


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
    if p.d == 'p06':
        ancho = 0.06
    else:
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
    return Ajuste(niveles=niveles, perdida_max=pm)
