# La ganadora de H052 (banda de 6,5 % con 92 % de los niveles, segunda banda de 1,0 % del peso, zona de 30 % de arriba con pérdida máxima de 40 USD, espera de 35 %, A de 6,25 USD bajo el 85 % del rango visto y 7,5 USD desde ahí,
# factor_B de 0,65 bajo el 90 % del rango visto y 0,70 desde ahí) con la forma del reparto dentro de la banda principal: n, el % del peso de la banda que va en su tercio de arriba (el más cerca del precio, 'n18' es 18 %; 'n00' es reparto parejo, el control);
# h, el hueco bajo el precio donde no hay niveles, en décimas de % ('h10' es 1,0 %; 'h00' sin hueco).
BASE = 'z30_p40_e35_w65_f92_s10_m100_a625_k85_g65'
OPCIONES = [BASE + '_n%02d_h%02d' % (n, hu) for n in (0, 3, 10, 18, 25) for hu in (0, 10)]

REPARTO = ('250 niveles libres, más las OA abiertas, al azar (la semilla de cada corrida fija el sorteo). El 92 % va en la banda de 6,5 % bajo el precio, con 1,0 % del peso total sacado de ahí y puesto en una segunda banda justo bajo la principal '
           '(del 6,5 % al 13 % bajo el precio) y el 8 % restante va parejo entre el mínimo y el máximo visto. Dentro de la banda principal, n % de su peso va en el tercio de arriba (el más cerca del precio, o de abajo del hueco si lo hay) y el resto parejo en los otros dos tercios. '
           'Se rehace cada 48 horas, una vez que el rango visto llega al 35 % del precio. '
           'Ejemplo: con el precio en 100 USD, n de 18 % y sin hueco, unos 41 de los 227 niveles de la banda quedan entre 97,8 y 100 USD (el tercio de arriba) y unos 186 entre 93,5 y 97,8 USD; con n de 0 % los 227 van parejo entre 93,5 y 100 USD (unos 76 por tercio).')

HIPOTESIS = {
    'id': 'H053',
    'activo': 'NVDA',
    'compara_con': 'H052',
    'cambio': 'Dentro de la banda principal de 6,5 % bajo el precio, que en H052 reparte sus niveles parejo, el tercio de arriba (el más cerca del precio) pasa a llevar solo el 3, 10, 18 o 25 % del peso de la banda (con 0 % el reparto es parejo, el control), cruzado con un hueco de 0 o 1,0 % del precio bajo el precio sin niveles. Ejemplo: con el precio en 100 USD y n de 18 %, de los 227 niveles de la banda unos 41 quedan entre 97,8 y 100 USD y unos 186 entre 93,5 y 97,8 USD, en vez de unos 76 en cada tercio. Son 10 reglas con 205 semillas, 2.050 corridas. Lo demás es H052: A de 6,25 USD bajo el 85 % del rango visto y 7,5 USD desde ahí, factor_B de 0,65 bajo el 90 % del rango visto y 0,70 desde ahí, 250 niveles, segunda banda de 1,0 % del peso, pérdida máxima de 65 USD (40 USD en el 30 % de arriba del rango), espera de 35 %, nivel de riesgo 40 y Δ de 2 días.',
    'mecanismo': 'En NVDA H052 (4,549; 46.029 USD, caída de 41,9 %) quedó en una meseta de A, factor_B y pérdida máxima (A de 6,00 a 6,75 USD y factor_B de 0,65 o 0,70 dan de 4,47 a 4,57 en 24 de las 25 combinaciones, mediana de 4,50, y solo el control de A fija en 7,5 USD baja a 3,78), y la forma de los niveles dentro de la banda no se había movido. En AMZN, con el mismo tipo de banda, sacar peso de los niveles pegados al precio subió el puntaje 5 % (de 12,30 a 12,93 con 5 % del peso en el tercio de arriba), así que se midió lo mismo en NVDA con 16 semillas en la ganadora de H052 (puntaje de la ficha: 0,33 por valor final sobre 3.000 USD menos 1,35 por la peor caída): el control parejo da 4,504 (45.063 USD y 38,8 % de caída) y con el 18 % del peso en el tercio de arriba da 4,660 (46.639 USD y 40,3 %), con 10 % 4,643, con 25 % 4,638 y con 3 % 4,614, o sea +0,11 a +0,16 (+2,5 a +3,5 %). Un hueco bajo el precio sin niveles da menos: de 4,547 a 4,588 con hueco de 0,5 a 2 % contra 4,489 del control (otra medida), de 4,347 con 3 %, y juntarlo con la forma no suma (de 4,20 a 4,61 con hueco de 1 o 2 %). Una banda más ancha baja el puntaje (8 %: 3,82; 10 %: 3,27). Con 16 semillas el error del promedio es de unos 0,07, así que +0,15 es de 2 errores y puede ser parte de la meseta; esta hipótesis lo mide con 205 semillas.',
    'comprobacion': "El control es la ganadora de H052 (reparto parejo y sin hueco: 4,549, 82 semillas, confiabilidad de 100 %) y viene dentro de la grilla ('n00_h00') con las 205 semillas nuevas. Cuenta como mejora una combinación con puntaje sobre 4,549 y 12 compras al año o más; la mejora esperada de la medida previa es de +0,15. Con 205 semillas el error del promedio por combinación es de unos 0,02, así que una diferencia de menos de 0,06 sobre el control se toma como parte de la meseta. Mirar el promedio por n (0, 3, 10, 18 y 25 %) y por hueco (0 y 1,0 %), el valor final y la peor caída contra el control (la caída sube 1,5 puntos en la medida previa). Si la ganadora cae en el borde (n de 3 o 25 %, o hueco de 1,0 %) se desafía con valores más allá en la hipótesis siguiente; si ninguna combinación pasa 0,06 sobre el control, NVDA queda declarado en meseta en la forma del reparto y los ciclos siguientes lo dejan para el final.",
    'nivel_riesgo': 40,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 6,25 USD bajo el 85 % del rango visto y 7,5 USD desde ahí', 'inicial': 7.5, 'rango': (6.25, 7.5)},
        'factor_b': {'regla': 'factor_B de 0,65 mientras el precio esté bajo el 90 % del rango visto y de 0,70 desde ahí', 'inicial': 0.7, 'rango': (0.65, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD; baja a 40 USD en la zona de 30 % de arriba del rango visto', 'inicial': 65.0, 'rango': (40.0, 65.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': ('Pérdida máxima de la zona, espera, ancho y peso de la banda, segunda banda, A por posición, factor_B, forma y hueco: "z30_p40_e35_w65_f92_s10_m100_a625_k85_g65_n18_h10" es pérdida máxima de 40 USD con el precio en el 30 % de arriba del rango visto, '
                       'espera de 35 % del rango visto antes de poner niveles y niveles al azar con el 92 % en la banda del 6,5 % bajo el precio, de ahí 1,0 % del peso total en una segunda banda justo bajo ella '
                       'que llega hacia abajo el 100 % del ancho de la principal, y A de 6,25 USD mientras el precio esté bajo el 85 % del rango visto (7,5 USD desde ahí) con factor_B de 0,65 mientras el precio esté bajo el 90 % del rango visto (0,70 desde ahí)), con el 18 % del peso de la banda en su tercio de arriba y un hueco de 1,0 % bajo el precio sin niveles'),
              'azar': True, 'semilla': 0, 'semillas': 205, 'reparto': REPARTO, 'opciones': OPCIONES},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    z_txt, m_txt, e_txt, w_txt, f_txt, s_txt, q_txt, a_txt, k_txt, g_txt, n_txt, h_txt = p.d.split('_')
    a_abajo = int(a_txt[1:]) / 100
    k = int(k_txt[1:]) / 100
    peso2 = int(s_txt[1:]) / 1000
    prof = int(q_txt[1:]) / 100
    ancho = int(w_txt[1:]) / 1000
    peso = int(f_txt[1:]) / 100
    zona = int(z_txt[1:]) / 100
    espera = int(e_txt[1:]) / 100
    pos = _posicion(e)
    pm = float(m_txt[1:]) if (pos is not None and pos >= 1.0 - zona) else p.perdida_max
    a = a_abajo if (pos is not None and pos < k) else p.a
    # factor_B: el de d con el precio bajo el 90 % del rango visto; desde ahí el de siempre (0,70).
    fb = int(g_txt[1:]) / 100 if (pos is not None and pos < 0.90) else p.factor_b
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < espera):
        return Ajuste(perdida_max=pm, a=a, factor_b=fb)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    hueco = int(h_txt[1:]) / 1000
    cerca = int(n_txt[1:]) / 100
    if cerca > 0:
        # El tercio de arriba de la banda (el más cerca del precio, o del hueco) lleva `cerca` de su peso y el resto va parejo.
        corte = (1.0 - hueco - (ancho - hueco) / 3.0) * e.precio
        partes = [((peso - peso2) * cerca, niv.tramo(corte, (1.0 - hueco) * e.precio)), ((peso - peso2) * (1.0 - cerca), niv.tramo((1.0 - ancho) * e.precio, corte))]
    else:
        partes = [(peso - peso2, niv.tramo((1.0 - ancho) * e.precio, (1.0 - hueco) * e.precio))]
    if peso2 > 0:
        partes.append((peso2, niv.tramo((1.0 - ancho * (1.0 + prof)) * e.precio, (1.0 - ancho) * e.precio)))
    forma = niv.mezcla(*partes, (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm, a=a, factor_b=fb)
