import pandas as pd

HIPOTESIS = {
    'id': 'H030',
    'activo': 'GOOGL',
    'compara_con': 'H029',
    'cambio': 'Se prueba la banda según la distancia al máximo visto en seis fechas de partida (los lunes del 2022-05-09 al 2022-06-13), contra la banda de 10 % siempre y contra la de H028 (6 % si el precio está a menos de 10 % del máximo), con 30 semillas por combinación (18 combinaciones, 540 corridas). '
              'Lo demás es la ganadora de H029: 99 % de los niveles en la banda y el resto parejo, 250 niveles al azar, A en 3,5 USD, pérdida máxima fija de 70 USD, Δ de 7 días, factor_B en 1 y nivel de riesgo 14.',
    'mecanismo': 'La mejora de la banda según la distancia (5,30 con 10 % siempre, 5,87 con 10 % de distancia y 6,27 con 15 % en H028 y H029) se midió con una sola partida, la del lunes 2022-05-23 (espera de 40 %). '
                 'En H022 el promedio por fecha de partida de las seis fechas de este mismo conjunto fue 3,01, 3,03, 4,18, 3,58, 2,73 y 3,89 (del 2022-05-09 al 2022-06-13, con la banda y la pérdida máxima de entonces): la del 23 de mayo era la mayor, 1,4 sobre la peor, así que la fecha mueve el puntaje más que las palancas finas y la del 23 de mayo es la mejor de las seis, justo la que se usó para elegir la regla. '
                 'En MSFT (H030) el mejor Δ cambió con la fecha de partida, o sea que parte de lo que parecía mejora era de la fase. No se sabe si la regla de distancia sube sobre la banda fija en las otras cinco fechas; la prueba mide eso, no busca una fecha mejor. '
                 'Es un camino de precios y las seis fechas son del mismo año.',
    'comprobacion': 'Las combinaciones del 2022-05-23 son las de H029 otra vez (10 % siempre 5,30, 10 % de distancia 5,87 y 15 % 6,27 con 60 semillas) y tienen que dar parecido con 30 semillas. '
                    'Mirar, para cada fecha, el promedio de las tres reglas: si la regla de 15 % queda sobre la banda fija de 10 % en 5 o 6 de las seis fechas, la mejora no depende de la fecha; si solo lo hace el 23 de mayo, era de la fecha. '
                    'Mirar también el promedio por fecha (dónde cae cada una respecto de 2022-05-23), la peor caída (pesa la mitad en el puntaje), el máximo de OA y las corridas quemadas. Cuenta como mejora una combinación con puntaje sobre 6,232 y 12 compras al año o más, aunque aquí no es el objetivo.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 3,5 USD', 'inicial': 3.5, 'rango': (3.5, 3.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 70 USD', 'inicial': 70.0, 'rango': (70.0, 70.0)},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'Regla de la banda y fecha de partida: "m15_b06_w10@2022-05-23" es banda de 6 % bajo el precio si el precio está a menos de 15 % de su máximo y de 10 % si está más lejos, sin poner niveles hasta el lunes 2022-05-23; '
                       '"p10@..." es 10 % siempre. El 99 % de los niveles va en la banda y el resto parejo, al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 30, 'opciones': ['p10@2022-05-09', 'p10@2022-05-16', 'p10@2022-05-23', 'p10@2022-05-30', 'p10@2022-06-06', 'p10@2022-06-13', 'm10_b06_w10@2022-05-09', 'm10_b06_w10@2022-05-16', 'm10_b06_w10@2022-05-23', 'm10_b06_w10@2022-05-30', 'm10_b06_w10@2022-06-06', 'm10_b06_w10@2022-06-13', 'm15_b06_w10@2022-05-09', 'm15_b06_w10@2022-05-16', 'm15_b06_w10@2022-05-23', 'm15_b06_w10@2022-05-30', 'm15_b06_w10@2022-06-06', 'm15_b06_w10@2022-06-13']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO = 0.99


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    regla, fecha = p.d.split('@')
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return None
    ancho = 0.10
    if regla != 'p10':
        dist_txt, cerca_txt, lejos_txt = regla.split('_')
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
