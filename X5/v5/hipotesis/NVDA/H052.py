# La ganadora de H051 (banda de 6,5 % con 92 % de los niveles, segunda banda de 1,0 % del peso, zona de 30 % de arriba con pérdida máxima de 40 USD, espera de 35 %, A de 6,5 USD bajo el 85 % del rango visto y 7,5 USD desde ahí)
# afinada: a, A bajo el k % del rango visto (en décimas de USD, 'a625' es 6,25 USD); k, el corte en %; g, factor_B bajo el 90 % del rango visto en % ('g65' es 0,65; arriba vale 0,70 siempre). 'g70' es sin cambio.
BASE = 'z30_p40_e35_w65_f92_s10_m100'
OPCIONES = [BASE + '_a%s_k%d_g%d' % (a, k, g) for a in ('600', '625', '650', '675') for k in (80, 85, 90) for g in (65, 70)] + [BASE + '_a750_k50_g70']

REPARTO = ('250 niveles libres, más las OA abiertas, al azar (la semilla de cada corrida fija el sorteo). El 92 % va en la banda de 6,5 % bajo el precio, con 1,0 % del peso total sacado de ahí y puesto en una segunda banda justo bajo la principal '
           '(del 6,5 % al 13 % bajo el precio) y el 8 % restante va parejo entre el mínimo y el máximo visto. Se rehace cada 48 horas, una vez que el rango visto llega al 35 % del precio. '
           'Ejemplo: con el precio en 100 USD, unos 227 de los 250 niveles quedan entre 93,5 y 100 USD, unos 3 entre 87 y 93,5 USD y unos 20 parejos en el resto del rango visto.')

HIPOTESIS = {
    'id': 'H052',
    'activo': 'NVDA',
    'compara_con': 'H051',
    'cambio': 'A, que en H051 es de 6,0, 6,5 o 7,0 USD bajo el 70 a 90 % del rango visto y 7,5 USD desde ahí, se afina a 6,00, 6,25, 6,50 o 6,75 USD bajo el 80, 85 o 90 % del rango y 7,5 USD desde ahí, cruzada con factor_B de 0,65 o 0,70 mientras el precio esté bajo el 90 % del rango (desde ahí vale 0,70 siempre), más un control de A de 7,5 USD siempre. Ejemplo: con el mínimo visto en 100 USD y el máximo en 200 USD, el 85 % es 185 USD; con el precio en 150 USD y A de 6,25 USD la primera OE queda a 6,25 USD bajo el precio (4,2 %) y el trailing stop de una OA sube en pasos de 4,06 USD (factor_B de 0,65 × 6,25 USD) en vez de 4,38 USD (0,70 × 6,25 USD). Son 25 combinaciones con 82 semillas, 2.050 corridas. Lo demás es H051: banda de 6,5 % con 92 % de los niveles, segunda banda de 1,0 % del peso hasta el 100 % del ancho de la principal, nivel de riesgo 40, pérdida máxima de 65 USD (40 USD en el 30 % de arriba del rango visto), espera de 35 % del rango visto y Δ de 2 días.',
    'mecanismo': 'En NVDA H051 (4,513; 45.261 USD, caída de 38,8 %) subió con A por posición del precio, y sus 15 combinaciones de A y corte dan de 4,32 (el control) a 4,53: A de 6,0 y 6,5 USD con corte de 75 a 85 % están todas entre 4,50 y 4,53, con A de 7,0 USD en 4,38 a 4,43. Antes de formular se midió con 16 semillas la ganadora de H051 (A de 6,5 USD bajo el 85 % y 7,5 USD desde ahí; puntaje de la ficha: 0,33 por valor final sobre 3.000 USD menos 1,35 por la peor caída) cambiando una palanca por vez: control 4,475 (44.686 USD con 37,8 % de caída); factor_B de 0,65 bajo el 90 % del rango y 0,70 desde ahí da 4,512 (45.121 USD y 38,7 %), con corte de 80 % 4,498, con 0,65 y 0,60 desde el 95 % 4,390 y con 0,8 abajo y 0,7 arriba de 4,43 a 4,45; la pérdida máxima según la posición (40 a 90 USD con el precio sobre el 50, 70 u 85 % del rango) da 4,475 igual que el control, y escalada con el valor de la cuenta (el cociente cuenta / 3.000 USD elevado a 0,25, 0,5 o 1) da de 4,466 a 4,476, mientras que al revés (exponente de -0,25 o -0,5) baja a 3,74 y 3,89 y escalar la de la zona de arriba da 3,87 a 3,96. O sea que solo queda en NVDA el afinado de A, que con 16 semillas no se separa del error (de 0,03 a 0,05 por celda) y factor_B por posición, que da +0,04. Cada número es un indicio y no una medida; esta hipótesis sirve para fijar el borde con 82 semillas.',
    'comprobacion': 'El control es la ganadora de H051 (A de 6,5 USD bajo el 85 % del rango visto y 7,5 USD desde ahí, factor_B de 0,70: 4,513 con 126 semillas, confiabilidad de 100 %) y viene dentro de la grilla (A de 6,50 con corte de 85 % y factor_B de 0,70), con el control de A fija de 7,5 USD. Cuenta como mejora una combinación con puntaje sobre 4,513 y 12 compras al año o más; la mejora esperada de la medida previa es de 0,04, menos que el error. Con 82 semillas el error del promedio es de unos 0,03 de puntaje, así que una diferencia de menos de 0,08 se toma como parte de la meseta. Mirar el promedio por A de abajo (6,00, 6,25, 6,50 y 6,75 USD), por corte (80, 85 y 90 %) y por factor_B de abajo (0,65 y 0,70), el valor final y la peor caída contra el control. Si ninguna combinación pasa 0,08 sobre el control, NVDA queda declarado en meseta (A, factor_B, pérdida máxima, banda, segunda banda, nivel de riesgo y Δ ya medidos) y los ciclos siguientes lo dejan para el final; si alguna pasa, la ganadora marca el borde nuevo.',
    'nivel_riesgo': 40,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 6,00, 6,25, 6,50 o 6,75 USD (el de d) bajo el k % del rango visto y 7,5 USD desde ahí; 7,5 USD siempre en el control', 'inicial': 7.5, 'rango': (6.0, 7.5)},
        'factor_b': {'regla': 'factor_B de 0,70 siempre, o de 0,65 mientras el precio esté bajo el 90 % del rango visto (el g de d)', 'inicial': 0.7, 'rango': (0.65, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD; baja a 40 o 45 USD (la de d) en la zona de 30 % de arriba del rango visto', 'inicial': 65.0, 'rango': (40.0, 65.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': ('Pérdida máxima de la zona, espera, ancho y peso de la banda, segunda banda, A por posición y factor_B: "z30_p40_e35_w65_f92_s10_m100_a625_k85_g65" es pérdida máxima de 40 USD con el precio en el 30 % de arriba del rango visto, '
                       'espera de 35 % del rango visto antes de poner niveles y niveles al azar con el 92 % en la banda del 6,5 % bajo el precio, de ahí 1,0 % del peso total en una segunda banda justo bajo ella '
                       'que llega hacia abajo el 100 % del ancho de la principal, y A de 6,25 USD mientras el precio esté bajo el 85 % del rango visto (7,5 USD desde ahí) con factor_B de 0,65 mientras el precio esté bajo el 90 % del rango visto (0,70 desde ahí)'),
              'azar': True, 'semilla': 0, 'semillas': 82, 'reparto': REPARTO, 'opciones': OPCIONES},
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
    z_txt, m_txt, e_txt, w_txt, f_txt, s_txt, q_txt, a_txt, k_txt, g_txt = p.d.split('_')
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
    partes = [(peso - peso2, niv.tramo((1.0 - ancho) * e.precio, e.precio))]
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
