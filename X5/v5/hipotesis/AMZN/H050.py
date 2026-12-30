import pandas as pd

# La ganadora de H049 (banda de 6,0 % con 3,0 % del peso en una segunda banda hasta 11 %, 99,8 % de los niveles en las bandas, factor_B de 0,030 con el precio bajo el 95 % del rango visto y de 0,200 desde ahí,
# pérdida máxima de 110 USD con el precio bajo el 95 % de su media de 200 velas) con un hueco bajo el precio: la banda principal ya no parte en el precio sino g milésimas más abajo.
# p: ancho de la banda principal (en milésimas del precio); q: hasta dónde llega la segunda banda; g: el hueco ('g020' deja sin niveles el 2,0 % de arriba; 'g000' es el control, la banda parte en el precio).
REGLAS_D = [f'p{p}_u030_q{q}_w998_l30_h200_z95_r95_g{g:03d}@2022-12-20' for p, q in ((50, 100), (55, 105), (60, 110)) for g in (0, 10, 15, 20, 25, 30)]

HIPOTESIS = {
    'id': 'H050',
    'activo': 'AMZN',
    'compara_con': 'H049',
    'cambio': 'La banda principal de niveles, que en H049 parte justo en el precio y llega a 6,0 % bajo el precio, pasa a partir g más abajo: hueco de 0, 1,0, 1,5, 2,0, 2,5 o 3,0 % del precio sin niveles, y ancho de la banda de 5,0, 5,5 o 6,0 % bajo el precio (la segunda banda, con 3,0 % del peso, va justo bajo la principal y llega 5 puntos más abajo que ella). Ejemplo: con el precio en 100 USD, el hueco de 2,0 % y la banda de 5,0 % dejan los niveles entre 95 y 98 USD (en H049 estaban entre 94 y 100 USD) y la segunda banda entre 90 y 95 USD. Son 18 reglas (la de hueco 0 y ancho 6,0 % es el control, la ganadora de H049) con 114 semillas, 2.052 corridas, en la partida del 2022-12-20. Lo demás es H049: A de 15,25 USD, factor_B de 0,03 con el precio bajo el 95 % del rango visto y de 0,20 desde ahí, nivel de riesgo 100, Δ de 3 días, pérdida máxima base de 85 USD (74 USD en la mitad de arriba del rango) y 110 USD con el precio bajo el 95 % de su media de 200 velas.',
    'mecanismo': 'En AMZN H049 (12,345; 56.434 USD, caída de 42,3 %) quedó en una meseta: A, la pérdida máxima por zona, factor_B por posición, el reloj y el régimen de media de 200 velas dan todos dentro del error (de 12,2 a 12,4). Antes de formular se midió con 12 a 16 semillas (partida del 2022-12-20, puntaje de la ficha: 0,71 por valor final sobre 3.000 USD menos 2,13 por la peor caída) la ganadora de H049 con tres familias nuevas. Disparadores por indicadores técnicos (rsi_14 bajo 30 o 40 o sobre 70, drawdown_50 bajo −10 o −20 %, bb_pos bajo 0,1 o sobre 0,9 y roc_20 bajo −10 %) que cambian A, la pérdida máxima o factor_B: todos dan de 12,30 a 12,44 contra 12,30 del control, o sea nada. Cómo se reparten los niveles dentro de la banda de 6 %: con solo el 5 % del peso en el tercio de arriba de la banda (el que está más cerca del precio) da 12,93 (58.608 USD, 40,3 % de caída), con el 20 % en la mitad de arriba 12,84, con el 35 % 12,70, y cargando hacia el precio cae hasta 10,42, contra 12,30 de la forma pareja. Un hueco bajo el precio donde no hay niveles da lo mismo y es más simple de describir: con la banda de 6,0 % y el hueco de 1,0 % 12,68, de 2,0 % 12,86, de 3,0 % 12,41 y de 4,0 % 9,63 (12 semillas), y con la banda de 5,0 % y el hueco de 2,0 % 13,02 (59.047 USD, 40,7 %); con 16 semillas y huecos de 1,5 a 3,0 % da de 12,4 a 13,0 con bandas de 5,0 y 6,0 %, mientras que con la banda de 7,0 % da de 11,4 a 12,3. O sea que dejar libre el 1 a 3 % de arriba da unos 0,4 a 0,7 puntos de puntaje (+3 a +5 %) y menos caída (de 42,6 % a 40,2 %), con un borde claro en 4 % de hueco.',
    'comprobacion': 'El control es la ganadora de H049 (hueco de 0 % y banda de 6,0 %: 12,345 con 84 semillas, confiabilidad de 100 %) y viene dentro de la grilla con las 114 semillas nuevas. Cuenta como mejora una combinación con puntaje sobre 12,345 y 12 compras al año o más; la medida previa da de 12,7 a 13,0 contra 12,3 del control (+0,4 a +0,7). Con 114 semillas el error del promedio por combinación es de unos 0,12, así que una diferencia de menos de 0,25 sobre el control se toma como parte de la meseta. Mirar el promedio por hueco (0, 1,0, 1,5, 2,0, 2,5 y 3,0 %) y por ancho (5,0, 5,5 y 6,0 %), el valor final y la peor caída contra el control. Si la ganadora cae en el borde de la grilla (hueco de 3,0 % o ancho de 5,0 %) se desafía con valores más allá en la hipótesis siguiente (hueco de 3,5 % y ancho de 4,0 a 4,5 %); si ninguna combinación pasa 0,25 sobre el control, el hueco queda como meseta y AMZN se declara afinado en la forma de los niveles.',
    'nivel_riesgo': 100,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 15,25 USD', 'inicial': 15.25, 'rango': (15.25, 15.25)},
        'factor_b': {'regla': 'factor_B de 0,030 mientras el precio está bajo el 95 % del rango visto y de 0,200 desde ahí (la de d)', 'inicial': 0.05, 'rango': (0.03, 0.2)},
        'perdida_max': {'regla': 'Pérdida máxima base de 85 USD fuera de la mitad de arriba del rango visto; dentro vale 74/85 de ese valor, nunca bajo 60 USD; con el precio bajo el 95 % de su media de 200 velas (si la regla r de d lo pide) vale 110 USD',
                        'inicial': 85.0, 'rango': (60.0, 110.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': ('Banda, segunda banda, peso total, factor_B por posición, hueco y fecha de partida: "p060_u030_q110_w998_l30_h200_z95_r95_g020@2022-12-20" es la banda de 6,0 % bajo el precio sin niveles en el 2,0 % de arriba (hueco), con 3,0 % del peso en una segunda banda que va hasta 11 % bajo el precio, '
                       'el 99,8 % de los niveles en las bandas y el resto parejo, factor_B de 0,030 con el precio bajo el 95 % del rango visto y de 0,200 desde ahí, pérdida máxima de 110 USD con el precio bajo el 95 % de su media de 200 velas, sin poner niveles hasta el 2022-12-20. Al azar (la semilla fija el sorteo)'),
              'reparto': ('250 niveles libres, más las OA abiertas, al azar (la semilla de cada corrida fija el sorteo). El 99,8 % va en dos bandas bajo el precio: el 96,8 % en la banda principal y el 3,0 % en una segunda banda justo más abajo (5 puntos de ancho); '
                       'la banda principal ya no parte en el precio sino g % más abajo (el hueco) y llega hasta 5,0, 5,5 o 6,0 % bajo el precio; el 0,2 % restante va parejo entre el mínimo y el máximo visto. Se rehace cada 3 días, sin poner niveles hasta el 2022-12-20. '
                       'Ejemplo: con el precio en 100 USD, hueco de 2,0 % y banda de 5,0 %, unos 242 de los 250 niveles quedan entre 95 y 98 USD (uno cada 0,012 USD), unos 8 entre 90 y 95 USD y casi ninguno parejo en el resto del rango visto.'),
              'azar': True, 'semilla': 0, 'semillas': 114, 'opciones': REGLAS_D},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.50
PM_ZONA_REL = 74.0 / 85.0
PM_MIN = 60.0
PM_REGIMEN = 110.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def _media_200(e):
    m = e.mercado.get('sma_200') if e.mercado else None
    if m is None or m != m:
        return None
    return float(m)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    cuerpo, fecha = p.d.split('@')
    ancho_txt, u_txt, q_txt, w_txt, l_txt, h_txt, z_txt, r_txt, g_txt = cuerpo.split('_')
    regimen = int(r_txt[1:]) / 100
    fb_abajo = int(l_txt[1:]) / 1000
    fb_arriba = int(h_txt[1:]) / 1000
    peso = int(w_txt[1:]) / 1000
    ancho = int(ancho_txt[1:]) / 1000
    peso2 = int(u_txt[1:]) / 1000
    hueco = int(g_txt[1:]) / 1000
    ancho2 = int(q_txt[1:]) / 1000
    pos = _posicion(e)
    pm = p.perdida_max
    fb = fb_arriba if (pos is not None and pos >= int(z_txt[1:]) / 100) else fb_abajo
    # El precio está en la mitad de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = max(PM_MIN, pm * PM_ZONA_REL)
    # Con el precio bajo `regimen` veces su media de 200 velas (si la regla lo pide) la pérdida máxima sube a PM_REGIMEN.
    media = _media_200(e)
    if regimen > 0 and media is not None and e.precio < regimen * media:
        pm = PM_REGIMEN
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm, factor_b=fb)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    partes = [(peso - peso2, niv.tramo((1.0 - ancho) * e.precio, (1.0 - hueco) * e.precio))]
    if peso2 > 0:
        partes.append((peso2, niv.tramo((1.0 - ancho2) * e.precio, (1.0 - ancho) * e.precio)))
    forma = niv.mezcla(*partes, (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm, factor_b=fb)
