HIPOTESIS = {
    'id': 'H023',
    'activo': 'GOOGL',
    'compara_con': 'H022',
    'cambio': 'Se baja la pérdida máxima bajo 75 USD, que en H022 fue el borde y ganó en las seis fechas de partida: pérdida máxima fija en 68, 70, 72,5 o 75 USD '
              '(sin regla de zona de arriba), con A en 3,5, 4 o 4,5 USD y las mismas seis fechas de partida (del 2022-05-09 al 2022-06-13), Δ de 7 días '
              '(72 combinaciones). Lo demás es la ganadora de H022: factor_B en 1, nivel de riesgo 14 y 250 niveles al azar con el 80 % en la banda '
              'del 10 % bajo el precio y el 20 % parejo. Cada combinación corre 8 semillas (576 corridas).',
    'mecanismo': 'En H022 la pérdida máxima de 75, 80 y 90 USD dio 3,58, 3,42 y 3,22, y 75 ganó en las seis fechas. Con 75 USD en todas partes, en la '
                 'mejor corrida las OA llegan al tope de OA el 26,7 % de las horas (y sobre el 90 % del tope el 31,3 %); el tope va de 35 a 371 OA '
                 'y las OA máximas son 220. La peor caída fue del 2025-01-31 al 2025-04-08: la cuenta bajó de 13.319 a 6.346 USD, las OA pasaron '
                 'de 62 a 146 y el tope era 83 con el precio en 143,3 USD. El tope es floor(0,99 x cuenta / pérdida máxima): con la cuenta en 9.449 '
                 'USD (la mediana de esa corrida) da 124 con 75 USD, 133 con 70 y 137 con 68. Más tope compra más y también deja más OA en las caídas. '
                 'En H013 y H016 la pérdida máxima fija de 65 USD se rompió (0,68 de puntaje) y la de 70 dio 2,96 contra 3,00 de 75, antes de la espera; con la '
                 'espera no se probó. Se deja la pérdida máxima fija porque con 75 USD la regla de zona quedó sin efecto, y con un valor menor '
                 'fuera de la zona que dentro la regla se daría vuelta.',
    'comprobacion': 'La combinación de la fecha 2022-05-23, A en 3,5 USD, pérdida máxima de 75 USD y Δ de 7 días es la de H022 (4,504 de promedio con 5 '
                    'semillas; 23.935 USD, peor caída de 58,7 %): tiene que dar parecido con 8 semillas. Mirar los promedios por pérdida máxima, por A y '
                    'por fecha sobre las seis fechas, y no la mejor combinación, que sale de elegir entre 72 con 8 semillas cada una. Si la pérdida '
                    'máxima sigue subiendo el puntaje al bajar de 75 USD en la mayoría de las fechas, el borde seguía abierto; si baja o se rompe '
                    '(corridas quemadas sobre 0 %), 75 USD era el óptimo. Mirar la peor caída (pesa la mitad en el puntaje), el máximo de OA, las '
                    'corridas quemadas y el resultado por año (2022 en +12 USD en la mejor de H022). Si el mejor promedio queda en un borde (68 o '
                    '75 USD, A de 3,5 o de 4,5) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 3,5, 4 o 4,5 USD', 'inicial': 4.0, 'rango': (3.5, 4.5), 'opciones': [3.5, 4.0, 4.5]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 68, 70, 72,5 o 75 USD',
                        'inicial': 75.0, 'rango': (68.0, 75.0), 'opciones': [68.0, 70.0, 72.5, 75.0]},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'Fecha de partida: "f2022-05-23" es no poner niveles hasta el lunes 2022-05-23. Los niveles son al azar con el 80 % en la '
                       'banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 8,
              'opciones': ['f2022-05-09', 'f2022-05-16', 'f2022-05-23', 'f2022-05-30', 'f2022-06-06', 'f2022-06-13']},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.10
PESO = 0.8


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    inicio = pd.Timestamp(p.d[1:])
    pm = p.perdida_max
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < inicio:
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
