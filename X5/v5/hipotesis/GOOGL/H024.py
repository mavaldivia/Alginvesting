HIPOTESIS = {
    'id': 'H024',
    'activo': 'GOOGL',
    'compara_con': 'H023',
    'cambio': 'A deja de ser un número fijo en dólares y sigue al mercado: A = el mayor entre 3 USD y k veces el ATR de 14 horas (k de 2, 2,5, 3 o 3,5), o el mayor entre 3 USD y '
              'un 2, 2,5 o 3 % del precio de ese momento; los controles son A fijo en 3,5 y 4 USD. Se cruza con tres fechas de partida (2022-05-16, 2022-05-23 y 2022-06-06) '
              '(27 combinaciones). Lo demás es la ganadora de H023: pérdida máxima fija de 70 USD, factor_B en 1, Δ de 7 días, nivel de riesgo 14 y 250 niveles al azar '
              'con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo. Cada combinación corre 20 semillas (540 corridas).',
    'mecanismo': 'El precio de GOOGL en los datos sube de una mediana de 112,1 USD en 2022 a 123,2, 164,7, 193,0 y 332,9 USD en 2023, 2024, 2025 y 2026. Con A fijo en 3,5 USD, A es el 3,1 % del precio en '
                 '2022 y el 1,05 % en 2026. El ATR de 14 horas (la amplitud media de las velas H1) tiene una mediana de 1,12, 0,92, 1,05, 1,64 y 2,55 USD en esos años y va con el precio (correlación de 0,82), '
                 'así que A medido en ATR pasa de 3,1 en 2022 a 1,4 en 2026: con A fijo, el nivel queda cada vez más cerca del precio en términos de lo que se mueve una vela. '
                 'En H009 (antes de la espera, con Δ de 7 días) A de 1,5 y 2 USD dio -0,52 y A de 3, 4,5 y 6 dio 1,43, 1,39 y 1,11, y en H023 A de 3,5, 4 y 4,5 dio 4,08, 4,04 y 3,76; '
                 'por eso el piso de 3 USD. Con la regla del ATR, A vale entre 3,0 y 3,9 USD en 2022 y entre 5,1 y 8,9 USD en 2026 (k de 2 y 3,5 con el ATR de 2,55 USD de ese año); con el 2 y 3 % del precio, '
                 'entre 3,0 y 3,4 USD en 2022 y entre 6,7 y 10,0 USD en 2026. No se sabe si un A mayor con el precio alto ayuda o si lo que funciona es la distancia fija. En H022 A de 3, 3,5 y 4 USD dio 3,72, 3,99 y 3,98 '
                 'y en H023 el fijo de 4,5 USD dio menos (3,76), pero siempre fijo para todo el periodo. '
                 'Se cruza con tres fechas porque en GOOGL la fecha de partida mueve el puntaje más que A.',
    'comprobacion': 'Los controles son A fijo en 3,5 y 4 USD con cada fecha: tienen que dar parecido a las celdas de H023 (en H023 con pérdida máxima de 70 USD el promedio de las seis fechas fue 4,14 con A de 3,5 USD '
                    'y 4,11 con 4 USD). Cuenta como mejora una combinación con puntaje sobre 4,742 (la mejor de GOOGL, de H021) y '
                    '12 compras al año o más. Mirar el promedio por regla de A dentro de cada fecha: si el ATR o el porcentaje queda sobre los fijos en las tres fechas, A tiene que seguir al mercado; si baja, '
                    'la distancia fija era mejor. Mirar el resultado por año (en 2026 A vale más del doble que en 2022), la peor caída (pesa la mitad en el puntaje), el máximo de OA y las corridas quemadas. Si la ganadora queda en un borde '
                    '(k de 2 o de 3,5, 2 o 3 % del precio, fecha del 16 de mayo o del 6 de junio) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A fijo de 3,5 o 4 USD, o el mayor entre 3 USD y k veces el ATR de 14 horas, o el mayor entre 3 USD y un 2, 2,5 o 3 % del precio (va en la etiqueta d)',
              'inicial': 3.5, 'rango': (3.0, 25.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 70 USD', 'inicial': 70.0, 'rango': (70.0, 70.0)},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'Fecha de partida y regla de A: "2022-05-23_k2.5" es no poner niveles hasta el lunes 2022-05-23 y A = el mayor entre 3 USD y 2,5 veces el ATR de 14 horas; "_f3.5" es A fijo '
                       'en 3,5 USD y "_p2.0" es el 2 % del precio. Los niveles son al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 20,
              'opciones': ['2022-05-16_f3.5', '2022-05-16_f4.0', '2022-05-16_k2.0', '2022-05-16_k2.5', '2022-05-16_k3.0', '2022-05-16_k3.5', '2022-05-16_p2.0', '2022-05-16_p2.5', '2022-05-16_p3.0', '2022-05-23_f3.5', '2022-05-23_f4.0', '2022-05-23_k2.0', '2022-05-23_k2.5', '2022-05-23_k3.0', '2022-05-23_k3.5', '2022-05-23_p2.0', '2022-05-23_p2.5', '2022-05-23_p3.0', '2022-06-06_f3.5', '2022-06-06_f4.0', '2022-06-06_k2.0', '2022-06-06_k2.5', '2022-06-06_k3.0', '2022-06-06_k3.5', '2022-06-06_p2.0', '2022-06-06_p2.5', '2022-06-06_p3.0']},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.10
PESO = 0.8
A_PISO = 3.0


def _a_de(regla, e):
    valor = float(regla[1:])
    if regla[0] == 'f':
        return valor
    if regla[0] == 'p':
        return max(A_PISO, valor / 100 * e.precio)
    atr = e.mercado.get('atr_14') if e.mercado is not None else None
    if atr is None or atr != atr:
        return A_PISO
    return max(A_PISO, valor * atr)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    fecha, regla = p.d.split('_')
    inicio = pd.Timestamp(fecha)
    a = _a_de(regla, e)
    pm = p.perdida_max
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < inicio:
        return Ajuste(a=a, perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, a=a, perdida_max=pm)
