import pandas as pd

PARTIDAS = ['2022-09-20', '2022-12-06', '2023-03-07']
# La ganadora de H047 (banda de 8 % o 70 %, N de 250, factor_B de 0,45, Δ de 13 días, nivel de riesgo 38) con A según dónde está el precio en el rango visto: k, A de ahí hacia abajo; a, A desde ahí hacia arriba.
# 'k45_a30_b56' es A de 30 USD con el precio bajo el 45 % del rango visto y de 56 USD desde el 45 %. 'k50_a40_b40' es el control (A de 40 USD siempre).
REGLAS_D = ['u65_n8_w70_q76_m6000_h%d_l%d_t0_k%d_a%d_b%d' % (hl, hl, k, a, b) for hl in (100, 110) for k in (45, 50) for a in (27, 30) for b in (48, 52, 56, 62)]
REGLAS_D.append('u65_n8_w70_q76_m6000_h100_l100_t0_k50_a40_b40')
OPCIONES_D = [r + '@' + f for r in REGLAS_D for f in PARTIDAS]

HIPOTESIS = {
    'id': 'H048',
    'activo': 'MSFT',
    'compara_con': 'H047',
    'cambio': 'A, fijo en 36, 38 o 40 USD en H047, pasa a depender de dónde está el precio en el rango visto (la posición entre el mínimo y el máximo visto): 27 o 30 USD con el precio bajo el 45 o 50 % del rango y 48, 52, 56 o 62 USD desde ahí, cruzada con pérdida base de 100 o 110 USD y las tres partidas de H047 (2022-09-20, 2022-12-06 y 2023-03-07), más un control de A de 40 USD siempre. Ejemplo: con el mínimo visto en 250 USD y el máximo en 450 USD, el 45 % es 340 USD; con el precio en 320 USD y A de 30 USD la primera OE queda a 30 USD bajo el precio (9,4 %) y con el precio en 400 USD y A de 56 USD queda a 56 USD bajo el precio (14,0 %), o sea que compra más cerca cuando el precio está bajo y más lejos cuando está arriba. Son 33 combinaciones de regla por 3 partidas con 21 semillas, 2.079 corridas. Lo demás es H047: N de 250, factor_B de 0,45, banda de 8 % bajo el 65 % del rango y de 70 % sobre él, pérdida máxima de 6.000 USD desde el 76 % del rango visto (cupo 0), Δ de 13 días y nivel de riesgo 38.',
    'mecanismo': 'En MSFT la ganadora de H047 (19,491; 73.931 USD, caída de 45,0 %) subió con N de 250, y el resto de sus palancas está en una meseta o en un pico fino: Δ de 11 a 13 días da de 16,2 a 16,9 de puntaje con la ganadora de pérdida base 100 (240 horas da 10,3 y 456 horas da 4,5); el nivel de riesgo de 50, 70 y 100 da 13,5, 6,8 y 6,9 contra 16,9 con 38. Lo que no se había movido es A según la posición del precio. Antes de formular se midió con 8 semillas en cada una de las tres partidas la ganadora de H047 con pérdida base de 100 USD (puntaje de la ficha: 0,82 por valor final sobre 3.000 USD menos 1,43 por la peor caída): A de 40 USD siempre da 16,93 (59.211 USD con 41 % de caída, 71.891 USD con 43 % y 60.724 USD con 43 % por partida); con A de 30 USD bajo el 50 % del rango y 40 USD sobre él da 19,49 (81.549 USD y 34 %, 77.060 USD y 39 %, 60.624 USD y 43 %); con 27 USD bajo el 50 % da 19,44, con 24 USD 19,21 y con 20 USD 15,36 (se pasa del borde); con la posición en 40, 45, 55 y 60 % y A de 30 USD abajo da 19,05, 19,43, 17,87 y 15,04. Con A de 30 USD bajo el 45 % y A sobre ese 45 % de 38, 44, 48, 52, 56 y 62 USD da 17,36, 20,22, 20,84, 21,16, 21,61 y 20,76, o sea que el valor de arriba, que en H047 llegaba hasta 40 USD con el borde en esa cifra, sube hasta 56 USD y de ahí baja. Con la pérdida base de 85, 100 y 110 USD el puntaje es de 16,8, 20,2 y 19,6 (A de 30 y 44 USD, posición de 45 %), y con 85 USD la partida del 2023-03-07 cae a 19.551 USD, que es por qué ya no entra 85. Cada celda son 8 semillas y 3 partidas: sirve para ordenar, no para medir. La combinación 30 USD bajo el 45 % y 56 USD sobre él, con 93.953 USD y 34 % en la partida del 2022-09-20, 89.607 USD y 36 % en la del 2022-12-06 y 58.613 USD y 42 % en la del 2023-03-07, es la mejor de la medida.',
    'comprobacion': 'El control es la ganadora de H047 con A de 40 USD siempre y pérdida base de 100 USD (19,491 con 20 semillas en la partida del 2022-12-06 y pérdida base de 85 USD; con 100 USD y 8 semillas la medida previa da 16,93 de promedio por tres partidas) y viene como combinación propia en la grilla. Cuenta como mejora una combinación con puntaje sobre 19,491 y 12 compras al año o más; la medida previa da de 19,5 a 21,6 de promedio por tres partidas (21 a 25 en las mejores partidas), o sea una mejora de 2 a 6. Con 21 semillas una diferencia de menos de 1,0 de puntaje entre combinaciones vecinas se toma como parte de la meseta. Mirar el puntaje por A de abajo (27 y 30 USD), por A de arriba (48 a 62 USD), por posición (45 y 50 %), por pérdida base y por partida, el valor final, la peor caída y el desvío entre semillas contra el control. Si la ganadora queda en A de arriba de 62 USD o en la posición de 50 %, la siguiente pasa ese borde (la medida previa dice que 62 USD ya baja el puntaje y que 55 % lo baja, así que se miraría solo si el puntaje sube); si queda en 52 a 56 USD con 45 %, A por posición es parte de la meseta y MSFT sigue con factor_B por posición, que en la medida previa dio 18,1 con 0,8 sobre el 85 % del rango y es la única palanca sin cerrar.',
    'nivel_riesgo': 38,
    'reglas': {
        'n': {'regla': '250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 27 o 30 USD con el precio bajo el k % del rango visto y de 48, 52, 56 o 62 USD desde ahí (los de d); 40 USD siempre en el control', 'inicial': 40.0, 'rango': (27.0, 62.0)},
        'factor_b': {'regla': 'factor_B de 0,45', 'inicial': 0.45, 'rango': (0.45, 0.45)},
        'perdida_max': {'regla': 'Pérdida máxima base de h USD con la cuenta bajo el umbral t y de l USD desde ahí (la de d, 100 fijos en el control); con el precio en el tramo de arriba del rango visto sube a 6.000 USD', 'inicial': 100.0, 'rango': (80.0, 6000.0)},
        'delta_h': {'regla': 'Cada 13 días', 'inicial': 312.0, 'rango': (312.0, 312.0)},
        'd': {'regla': ('Umbral, banda angosta, banda ancha, tramo de arriba con su pérdida máxima, pérdida base por valor de cuenta, A según la posición del precio y fecha de partida: '
                       '"u65_n8_w70_q76_m6000_h110_l90_t4000_k45_a30_b56@2024-07-01" es banda de 8 % bajo el precio mientras el precio esté hasta en el 65 % de abajo del rango visto y de 70 % si está más arriba, '
                       'con pérdida máxima de 6.000 USD cuando el precio está desde el 76 % del rango visto (cupo 0) y, en el resto, de 110 USD mientras la cuenta esté bajo 4.000 USD y de 90 USD desde ahí, '
                       'A de 30 USD con el precio bajo el 45 % del rango visto y de 56 USD desde ahí, sin poner niveles hasta el 2024-07-01. El 99 % de los niveles va en la banda y el resto parejo; los niveles son al azar (la semilla fija el sorteo)'),
              'azar': True, 'semilla': 0, 'semillas': 21, 'opciones': OPCIONES_D},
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
    umbral_txt, angosta_txt, ancha_txt, q_txt, m_txt, h_txt, l_txt, t_txt, k_txt, a_txt, b_txt = regla.split('_')
    # La cuenta es el valor del cierre anterior; 't0' (el control) nunca baja del umbral.
    pm_base = float(h_txt[1:]) if e.valor < float(t_txt[1:]) else float(l_txt[1:])
    umbral = int(umbral_txt[1:]) / 100
    pos = _posicion(e)
    # A depende de dónde está el precio en el rango visto: `a` bajo el `k` % y `b` desde ahí.
    a = float(b_txt[1:]) if (pos is not None and pos >= int(k_txt[1:]) / 100) else float(a_txt[1:])
    # Con el precio hasta en el `umbral` de abajo del rango visto la banda es angosta; arriba, ancha.
    ancho = int(angosta_txt[1:]) / 100 if (pos is None or pos <= umbral) else int(ancha_txt[1:]) / 100
    peso = PESO
    # La pérdida máxima sube con el precio desde el `q` % del rango visto y vuelve a 100 USD cuando baja de ahí.
    pm = float(m_txt[1:]) if (pos is not None and pos >= int(q_txt[1:]) / 100) else pm_base
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm, a=a)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm, a=a)
