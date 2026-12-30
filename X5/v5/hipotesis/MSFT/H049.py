import pandas as pd

PARTIDAS = ['2022-09-20', '2022-12-06', '2023-03-07']
# La ganadora de H048 (banda de 8 % o 70 %, N de 250, Δ de 13 días, nivel de riesgo 38, A de 30 USD bajo el 45 % del rango visto y de 56 USD desde ahí) con factor_B según dónde está el precio en el rango visto:
# p, el corte en % del rango; c, factor_B bajo el corte; v, factor_B desde el corte (en centésimas: 'p70_c25_v80' es 0,25 bajo el 70 % del rango y 0,80 desde el 70 %). 'p70_c45_v45' es el control (0,45 siempre, como H048).
BASE = 'u65_n8_w70_q76_m6000_h100_l100_t0_k45_a30_b56'
REGLAS_D = [BASE + '_p%d_c%d_v%d' % (q, lo, hi) for q in (65, 70, 75) for lo in (20, 25, 30) for hi in (70, 80, 90)] + [BASE + '_p70_c45_v45']
OPCIONES_D = [r + '@' + f for r in REGLAS_D for f in PARTIDAS]

REPARTO = ('250 niveles libres, más las OA abiertas, al azar (la semilla de cada corrida fija el sorteo). El 99 % va en una banda bajo el precio y el 1 % restante va parejo entre el mínimo y el máximo visto. '
           'La banda es de 8 % bajo el precio mientras el precio esté hasta en el 65 % de abajo del rango visto y de 70 % bajo el precio si está más arriba. Se rehace cada 13 días. Con el precio en el 76 % del rango visto o más, la pérdida máxima sube a 6.000 USD y no abre OA nuevas. '
           'Ejemplo: con el precio en 100 USD y en el 50 % del rango visto, unos 248 de los 250 niveles quedan entre 92 y 100 USD y unos 2 parejos en el resto del rango; con el precio en 100 USD y en el 80 % del rango, unos 248 quedan entre 30 y 100 USD.')

HIPOTESIS = {
    'id': 'H049',
    'activo': 'MSFT',
    'compara_con': 'H048',
    'cambio': 'factor_B, fijo en 0,45 desde H043, pasa a depender de dónde está el precio en el rango visto (la posición entre el mínimo y el máximo visto): 0,20, 0,25 o 0,30 con el precio bajo el 65, 70 o 75 % del rango y 0,70, 0,80 o 0,90 desde ahí, con un control de 0,45 siempre (28 combinaciones de factor_B por tres fechas de partida: 2022-09-20, 2022-12-06 y 2023-03-07, 84 combinaciones con 25 semillas, 2.100 corridas). Ejemplo: con el mínimo visto en 100 USD y el máximo en 200 USD, el 70 % del rango es 170 USD; con el precio en 150 USD y A de 56 USD (el precio está sobre el 45 % del rango) el trailing stop de una OA sube en pasos de 14 USD (0,25 × 56 USD) en vez de 25,2 USD (0,45 × 56 USD), y con el precio en 180 USD sube en pasos de 44,8 USD (0,80 × 56 USD). Lo demás es la ganadora de H048: banda de 8 % o 70 % bajo el precio, 99 % de los niveles en ella, N de 250, nivel de riesgo 38, pérdida base de 100 USD, A de 30 USD bajo el 45 % del rango y 56 USD desde ahí, y Δ de 13 días.',
    'mecanismo': 'En MSFT la ganadora de H048 (25,210; 93.967 USD, caída de 34,8 %) subió con A según la posición del precio, y sus combinaciones de A van de 24,0 a 25,3 de puntaje en la partida del 2022-09-20 (mediana por combinación de 17,5 a 21,9 entre las tres partidas), con el factor_B de 0,45 que no se ha movido desde H043. Antes de formular se midió con 8 semillas en las tres partidas la ganadora de H048 cambiando factor_B según la posición del precio (puntaje de la ficha: 0,82 por valor final sobre 3.000 USD menos 1,43 por la peor caída; control de 0,45 siempre: 21,61 de promedio, con 93.953 USD y 34 % de caída en la partida del 2022-09-20, 89.607 USD y 36 % en la del 2022-12-06 y 58.613 USD y 42 % en la del 2023-03-07). Con 0,25 bajo el 70 % del rango y 0,80 desde ahí da 23,66 (96.342 USD y 32 %, 92.798 USD y 36 %, 75.380 USD y 43 %), con 0,30 y 0,80 23,44, con 0,30 y 0,70 desde el 75 % 23,32 y con 0,25 y 0,70 desde el 70 % 23,28; el corte en 80 % baja a 21,9 y factor_B de 0,30 arriba y abajo da 21,74. La mejora viene casi toda de la partida del 2023-03-07 (de 58.613 a 75.380 USD, +29 %) y las otras dos suben de 93.953 a 96.342 USD (+2,5 %) y de 89.607 a 92.798 USD (+3,6 %). Es la misma palanca que dio +13 % en TSLA, y en MSFT la medida previa da +9,5 % de puntaje promedio; como son 8 semillas por partida y la grilla de la medida previa tiene 100 celdas, parte de esa mejora es el máximo de muchas celdas, y esta hipótesis la mide con 25 semillas por partida en una grilla más corta.',
    'comprobacion': "El control es la ganadora de H048 con factor_B de 0,45 siempre (25,210 con 21 semillas en la partida del 2022-09-20; en las tres partidas su puntaje promedio es de 21,61 en la medida previa) y viene dentro de la grilla ('p70_c45_v45'). Cuenta como mejora una combinación con puntaje sobre 25,210 en la partida del 2022-09-20 y 12 compras al año o más, y la mejora esperada de la medida previa es de unos 2 puntos de puntaje promedio (de 21,61 a 23,66). Con 25 semillas el error del promedio por combinación es de unos 0,8 puntos, así que una diferencia de menos de 1,6 se toma como parte de la meseta. Mirar el promedio de cada celda de factor_B de abajo (0,20, 0,25 y 0,30), de arriba (0,70, 0,80 y 0,90) y del corte (65, 70 y 75 % del rango) en las tres partidas, el valor final y la peor caída contra el control, y la confiabilidad del promedio de las semillas. Si la ganadora cae en el borde de la grilla (0,20 o 0,90 o el corte de 65 o 75 %) se desafía con valores más allá en la hipótesis siguiente; si ninguna combinación pasa 1,6 sobre el control, factor_B se declara en meseta en MSFT.",
    'nivel_riesgo': 38,
    'reglas': {
        'n': {'regla': '250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 30 USD con el precio bajo el 45 % del rango visto y de 56 USD desde ahí (los de d); 40 USD siempre solo en el valor inicial', 'inicial': 40.0, 'rango': (27.0, 62.0)},
        'factor_b': {'regla': 'factor_B de 0,20, 0,25 o 0,30 con el precio bajo el p % del rango visto y de 0,70, 0,80 o 0,90 desde ahí (los de d); 0,45 siempre en el control', 'inicial': 0.45, 'rango': (0.2, 0.9)},
        'perdida_max': {'regla': 'Pérdida máxima base de h USD con la cuenta bajo el umbral t y de l USD desde ahí (la de d, 100 fijos en el control); con el precio en el tramo de arriba del rango visto sube a 6.000 USD', 'inicial': 100.0, 'rango': (80.0, 6000.0)},
        'delta_h': {'regla': 'Cada 13 días', 'inicial': 312.0, 'rango': (312.0, 312.0)},
        'd': {'regla': ('Umbral, banda angosta, banda ancha, tramo de arriba con su pérdida máxima, pérdida base por valor de cuenta, A y factor_B según la posición del precio y fecha de partida: '
                       '"u65_n8_w70_q76_m6000_h110_l90_t4000_k45_a30_b56_p70_c25_v80@2024-07-01" es banda de 8 % bajo el precio mientras el precio esté hasta en el 65 % de abajo del rango visto y de 70 % si está más arriba, '
                       'con pérdida máxima de 6.000 USD cuando el precio está desde el 76 % del rango visto (cupo 0) y, en el resto, de 110 USD mientras la cuenta esté bajo 4.000 USD y de 90 USD desde ahí, '
                       'A de 30 USD con el precio bajo el 45 % del rango visto y de 56 USD desde ahí, factor_B de 0,25 con el precio bajo el 70 % del rango visto y de 0,80 desde ahí, sin poner niveles hasta el 2024-07-01. El 99 % de los niveles va en la banda y el resto parejo; los niveles son al azar (la semilla fija el sorteo)'),
              'azar': True, 'semilla': 0, 'semillas': 25, 'reparto': REPARTO, 'opciones': OPCIONES_D},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


PESO = 0.99
TOPE_N = 250


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    regla, fecha = p.d.split('@')
    umbral_txt, angosta_txt, ancha_txt, q_txt, m_txt, h_txt, l_txt, t_txt, k_txt, a_txt, b_txt, p_txt, c_txt, v_txt = regla.split('_')
    # La cuenta es el valor del cierre anterior; 't0' (el control) nunca baja del umbral.
    pm_base = float(h_txt[1:]) if e.valor < float(t_txt[1:]) else float(l_txt[1:])
    umbral = int(umbral_txt[1:]) / 100
    pos = _posicion(e)
    # A depende de dónde está el precio en el rango visto: `a` bajo el `k` % y `b` desde ahí.
    a = float(b_txt[1:]) if (pos is not None and pos >= int(k_txt[1:]) / 100) else float(a_txt[1:])
    # factor_B: `c` bajo el `p` % del rango visto y `v` desde ahí.
    fb = int(v_txt[1:]) / 100 if (pos is not None and pos >= int(p_txt[1:]) / 100) else int(c_txt[1:]) / 100
    # Con el precio hasta en el `umbral` de abajo del rango visto la banda es angosta; arriba, ancha.
    ancho = int(angosta_txt[1:]) / 100 if (pos is None or pos <= umbral) else int(ancha_txt[1:]) / 100
    peso = PESO
    # La pérdida máxima sube con el precio desde el `q` % del rango visto y vuelve a 100 USD cuando baja de ahí.
    pm = float(m_txt[1:]) if (pos is not None and pos >= int(q_txt[1:]) / 100) else pm_base
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm, a=a, factor_b=fb)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm, a=a, factor_b=fb)
