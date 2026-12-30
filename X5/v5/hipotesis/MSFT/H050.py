import pandas as pd

PARTIDAS = ['2022-09-20', '2022-12-06', '2023-03-07']
# La ganadora de H049 (banda de 8 % o 70 %, N de 250, Δ de 13 días, nivel de riesgo 38, A de 30 USD bajo el 45 % del rango visto y de 56 USD desde ahí, factor_B de 0,25 bajo el 70 % del rango visto y de 0,70 desde ahí)
# con la forma del reparto dentro de la banda angosta (la de 8 %): g, el hueco bajo el precio sin niveles, en milésimas del precio ('g020' es 2,0 %); n, el % del peso de la banda que va en su tercio de arriba, el más cerca del precio
# ('n03' es 3 %; 'n00' deja ese tercio vacío; 'n99' es reparto parejo, sin forma). 'g000_n99' es el control (H049). La banda ancha (70 %) no cambia.
BASE = 'u65_n8_w70_q76_m6000_h100_l100_t0_k45_a30_b56_p70_c25_v70'
REGLAS_D = [BASE + '_g000_n99'] + [BASE + '_g%03d_n99' % g for g in (10, 15, 20, 25, 30)] + [BASE + '_g000_n%02d' % n for n in (0, 3, 6, 10, 15)] + [BASE + '_g010_n10']
OPCIONES_D = [r + '@' + f for r in REGLAS_D for f in PARTIDAS]

REPARTO = ('250 niveles libres, más las OA abiertas, al azar (la semilla de cada corrida fija el sorteo). El 99 % va en una banda bajo el precio y el 1 % restante va parejo entre el mínimo y el máximo visto. '
           'La banda es de 8 % bajo el precio mientras el precio esté hasta en el 65 % de abajo del rango visto y de 70 % bajo el precio si está más arriba (esta última no cambia). En la de 8 %, g % de arriba queda sin niveles (el hueco) y n % del peso de la banda va en su tercio de arriba, el resto parejo. '
           'Se rehace cada 13 días. Con el precio en el 76 % del rango visto o más, la pérdida máxima sube a 6.000 USD y no abre OA nuevas. '
           'Ejemplo: con el precio en 100 USD y en el 50 % del rango visto, con hueco de 2,0 % y n de 99 (parejo), unos 248 de los 250 niveles quedan entre 92 y 98 USD y unos 2 parejos en el resto del rango; con hueco 0 y n de 3 %, unos 7 de los 248 quedan entre 97,3 y 100 USD (el tercio de arriba) y unos 241 entre 92 y 97,3 USD.')

HIPOTESIS = {
    'id': 'H050',
    'activo': 'MSFT',
    'compara_con': 'H049',
    'cambio': 'En la banda angosta (la de 8 % bajo el precio, que se usa mientras el precio esté hasta en el 65 % de abajo del rango visto) los niveles dejan de ir parejo desde el precio: o se deja un hueco sin niveles de 1,0, 1,5, 2,0, 2,5 o 3,0 % del precio, o el tercio de arriba de la banda (el más cerca del precio) pasa a llevar solo 0, 3, 6, 10 o 15 % del peso de la banda, o las dos cosas a la vez (hueco de 1,0 % y 10 %), con el control parejo de H049 (12 reglas por tres partidas: 2022-09-20, 2022-12-06 y 2023-03-07, 36 combinaciones con 58 semillas, 2.088 corridas). Ejemplo: con el precio en 100 USD, hueco de 2,0 % deja los niveles entre 92 y 98 USD (en H049 estaban entre 92 y 100 USD), y con el tercio de arriba en 3 % solo unos 7 de los 248 niveles quedan entre 97,3 y 100 USD y unos 241 entre 92 y 97,3 USD, en vez de unos 83 en cada tercio. Lo demás es la ganadora de H049: banda ancha de 70 %, 99 % de los niveles en la banda, N de 250, nivel de riesgo 38, A de 30 USD bajo el 45 % del rango y 56 USD desde ahí, factor_B de 0,25 bajo el 70 % del rango y 0,70 desde ahí, pérdida base de 100 USD y Δ de 13 días.',
    'mecanismo': 'En MSFT H049 (26,400; 98.493 USD, caída de 33,8 %) quedó con factor_B en una meseta (con 8 semillas en las tres partidas, factor_B de arriba de 0,50 a 0,70 y de abajo de 0,20 a 0,30 dan de 20,5 a 21,7 contra 21,5 del control) y la forma de los niveles dentro de la banda no se había movido. En AMZN y NVDA, sacar peso de los niveles pegados al precio subió el puntaje de 3 a 5 %, así que se midió en MSFT con 8 semillas en las tres partidas (puntaje de la ficha: 0,82 por valor final sobre 3.000 USD menos 1,43 por la peor caída) la ganadora de H049: el control parejo da 21,52 (92.635 USD y 36 % de caída en la partida del 2022-09-20, 84.992 USD y 39 % en la del 2022-12-06 y 64.072 USD y 48 % en la del 2023-03-07); un hueco de 1 % da 22,89, de 2 % 23,05, de 3 % 23,09, de 0,5 % 22,52, de 4 % 20,66 y de 5 % 17,32; con solo el 3 % del peso en el tercio de arriba da 23,18 (96.972 USD y 36 %, 93.174 USD y 37 %, 69.232 USD y 40 %), con 10 % 22,91, con 18 % 22,62 y con 25 % 22,31. Las dos cosas a la vez no suman: hueco de 1 % con 10 % da 22,99 y con 3 % 22,69, hueco de 2 % con 10 % 21,78 y de 3 % o 4 % con cualquier forma da de 17,9 a 20,6. O sea que sacar los niveles de arriba da de +1,0 a +1,7 (de 5 a 8 %) en las tres partidas y baja la caída en la partida de 2023 (de 48 % a 40 %); el borde está en un hueco de 4 % (con 8 % de banda, o 1,33 veces el tercio de arriba). Con 8 semillas el error del promedio es de unos 0,4, así que +1,5 son de 3 a 4 errores; esta hipótesis lo mide con 58 semillas.',
    'comprobacion': "El control es la ganadora de H049 (hueco 0 y reparto parejo: 26,400 con 25 semillas, confiabilidad de 52 %) y viene dentro de la grilla ('g000_n99') con las 58 semillas nuevas. Cuenta como mejora una combinación con puntaje sobre 26,400 y 12 compras al año o más; la mejora esperada de la medida previa es de +1,0 a +1,7 en el promedio de las tres partidas. Con 58 semillas el error del promedio por combinación es de unos 0,5 (con 25 semillas era de 0,14 a 0,8 según la partida), así que una diferencia de menos de 1,0 sobre el control se toma como parte de la meseta. Mirar el promedio por hueco (0, 1,0, 1,5, 2,0, 2,5 y 3,0 %) y por tercio de arriba (0, 3, 6, 10 y 15 %) en las tres partidas, el valor final y la peor caída contra el control, y la confiabilidad del promedio. Si la ganadora cae en el borde de la grilla (hueco de 3,0 % o tercio de arriba de 0 %) se desafía con valores más allá en la hipótesis siguiente (hueco de 3,5 a 4,0 %); si ninguna combinación pasa 1,0 sobre el control, la forma del reparto se declara en meseta en MSFT.",
    'nivel_riesgo': 38,
    'reglas': {
        'n': {'regla': '250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 30 USD con el precio bajo el 45 % del rango visto y de 56 USD desde ahí (los de d); 40 USD siempre solo en el valor inicial', 'inicial': 40.0, 'rango': (27.0, 62.0)},
        'factor_b': {'regla': 'factor_B de 0,25 con el precio bajo el 70 % del rango visto y de 0,70 desde ahí', 'inicial': 0.45, 'rango': (0.25, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima base de h USD con la cuenta bajo el umbral t y de l USD desde ahí (la de d, 100 fijos en el control); con el precio en el tramo de arriba del rango visto sube a 6.000 USD', 'inicial': 100.0, 'rango': (80.0, 6000.0)},
        'delta_h': {'regla': 'Cada 13 días', 'inicial': 312.0, 'rango': (312.0, 312.0)},
        'd': {'regla': ('Umbral, banda angosta, banda ancha, tramo de arriba con su pérdida máxima, pérdida base por valor de cuenta, A y factor_B según la posición del precio, hueco, forma y fecha de partida: '
                       '"u65_n8_w70_q76_m6000_h110_l90_t4000_k45_a30_b56_p70_c25_v70_g020_n99@2024-07-01" es banda de 8 % bajo el precio mientras el precio esté hasta en el 65 % de abajo del rango visto y de 70 % si está más arriba, '
                       'con pérdida máxima de 6.000 USD cuando el precio está desde el 76 % del rango visto (cupo 0) y, en el resto, de 110 USD mientras la cuenta esté bajo 4.000 USD y de 90 USD desde ahí, '
                       'A de 30 USD con el precio bajo el 45 % del rango visto y de 56 USD desde ahí, factor_B de 0,25 con el precio bajo el 70 % del rango visto y de 0,70 desde ahí, hueco de 2,0 % bajo el precio en la banda de 8 % y reparto parejo (n99), sin poner niveles hasta el 2024-07-01. El 99 % de los niveles va en la banda y el resto parejo; los niveles son al azar (la semilla fija el sorteo)'),
              'azar': True, 'semilla': 0, 'semillas': 58, 'reparto': REPARTO, 'opciones': OPCIONES_D},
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
    umbral_txt, angosta_txt, ancha_txt, q_txt, m_txt, h_txt, l_txt, t_txt, k_txt, a_txt, b_txt, p_txt, c_txt, v_txt, g_txt, n_txt = regla.split('_')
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
    hueco = int(g_txt[1:]) / 1000 if ancho < 0.5 else 0.0
    cerca = int(n_txt[1:]) / 100 if (ancho < 0.5 and n_txt != 'n99') else None
    if cerca is None:
        partes = [(peso, niv.tramo((1.0 - ancho) * e.precio, (1.0 - hueco) * e.precio))]
    else:
        # El tercio de arriba de la banda (el más cerca del precio, o del hueco) lleva `cerca` de su peso y el resto va parejo.
        corte = (1.0 - hueco - (ancho - hueco) / 3.0) * e.precio
        partes = [(peso * cerca, niv.tramo(corte, (1.0 - hueco) * e.precio)), (peso * (1.0 - cerca), niv.tramo((1.0 - ancho) * e.precio, corte))]
    forma = niv.mezcla(*partes, (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm, a=a, factor_b=fb)
