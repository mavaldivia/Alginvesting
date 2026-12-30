import pandas as pd

# La ganadora de H048 (banda de 6,0 %, 3,0 % del peso en la segunda banda hasta 11 %, 99,8 % de los niveles en las bandas, factor_B de 0,05 con el precio bajo el 95 % del rango visto y de 0,20 desde ahí) con sus bordes:
# l y h: factor_B abajo y arriba en milésimas ('l50' es 0,050); z: desde qué % del rango visto cuenta como arriba; r: 'r95' sube la pérdida máxima a 110 USD con el precio bajo el 95 % de su media de 200 velas, 'r0' no lo hace.
REGLAS_D = [f'p060_u030_q110_w998_l{lo}_h{hi}_z{z}_r{r}@2022-12-20' for lo in (30, 50, 70) for hi in (200, 400) for z in (95, 97) for r in (0, 95)]

HIPOTESIS = {
    'id': 'H049',
    'activo': 'AMZN',
    'compara_con': 'H048',
    'cambio': 'Se miran los bordes de la ganadora de H048 (factor_B de 0,05 con el precio bajo el 95 % del rango visto y de 0,20 desde ahí): factor_B de abajo de 0,03, 0,05 o 0,07, factor_B de arriba de 0,20 o 0,40, corte de posición en 95 o 97 % del rango visto, y una regla nueva de régimen: con el precio bajo el 95 % de su media de 200 velas la pérdida máxima sube a 110 USD (en vez de los 85 USD base o 74 USD en la mitad de arriba del rango), o no sube (control). Ejemplo: con la media de 200 velas en 200 USD, bajo 190 USD la pérdida máxima vale 110 USD y el cupo de OA con nivel 100 y 3.000 USD de cuenta pasa de floor(4,0 × 3.000 / 85) = 141 a floor(4,0 × 3.000 / 110) = 109, o sea que admite menos OA justo cuando el precio cae bajo su tendencia. Son 24 combinaciones con 84 semillas, 2.016 corridas. Lo demás es H048: nivel de riesgo 100, 250 niveles al azar en una banda de 6,0 % con el 99,8 % de ellos en las bandas, una segunda banda de 3,0 % del peso hasta 11 % bajo el precio, A de 15,25 USD, pérdida máxima base de 85 USD (74 USD en la mitad de arriba del rango visto), Δ de 3 días y partida del 2022-12-20.',
    'mecanismo': 'En AMZN H048 (12,245; 56.028 USD, caída de 41,1 %) subió con factor_B por posición, y el resto de sus palancas está en una meseta. Antes de formular se midió con 10 a 16 semillas, partida del 2022-12-20, la ganadora de H048 cambiando una palanca por vez (puntaje de la ficha: 0,71 por valor final sobre 3.000 USD menos 2,13 por la peor caída): factor_B de 0,05 abajo y 0,20 arriba desde el 95 % da 12,21 (55.769 USD y 42,7 %); con 0,03 y 0,07 abajo da 12,21 y 12,20 (55.767 USD y 42,7 %, 55.621 USD y 41,7 %); con 0,40 arriba 12,19; con corte de 90, 93 y 98 % da 12,13, 12,18 y 12,15; con el precio bajo el 95 % de la media de 200 velas y pérdida máxima de 110 o 150 USD da 12,25 (55.939 USD y 42,6 %), y con factor_B de 0,03, 0,2 o 0,4 en ese régimen da de 12,19 a 12,24; A distinto según la posición del precio (14, 14,5, 16 y 17 USD abajo o arriba del 30, 50, 70 y 90 %) da de 11,95 a 12,10 contra 12,13 del control, y la pérdida máxima por zona de la mitad de arriba (60 a 130 % de 85 USD, con zona de 20 a 70 %) da 12,18 en todas las combinaciones, o sea que no mueve nada; el reloj es un pico: con Δ de 72 horas da 12,24, 10,98 y 9,85 según la fase de partida, con 84 y 96 horas un máximo de 12,04, con 108 y 120 horas 11,31 y con 24, 36 y 48 horas de 7,38 a 10,89. O sea que ninguna palanca sube de 12,25 y la única con signo es la pérdida máxima en régimen bajo la media, con +0,04 sobre el control. Con esta medida AMZN queda en meseta: la hipótesis sirve para medirla con 84 semillas y dejar el valor del borde registrado.',
    'comprobacion': 'El control es la ganadora de H048 (factor_B de 0,05 abajo y 0,20 arriba desde el 95 % del rango visto, sin regla de régimen: 12,245 con 54 semillas, confiabilidad de 93 %), que viene como combinación propia en la grilla con las 84 semillas nuevas. Cuenta como mejora una combinación con puntaje sobre 12,245 y 12 compras al año o más; la mejora esperada de la medida previa es de 0,04, menos que el error del promedio. Con 84 semillas el error del promedio es de unos 0,04 de puntaje, así que una diferencia de menos de 0,10 sobre el control se toma como parte de la meseta. Mirar el promedio por factor_B de abajo y de arriba, por corte de posición y por régimen (r0 y r95), el valor final y la peor caída contra el control. Si ninguna combinación pasa 0,10 sobre el control, AMZN queda declarado en meseta y los ciclos siguientes lo dejan para el final (sin palancas de factor_B, A, pérdida máxima, reloj, régimen ni forma de los niveles sin medir); si alguna pasa, la ganadora marca el nuevo borde y la siguiente lo cruza con la partida.',
    'nivel_riesgo': 100,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 15,25 USD', 'inicial': 15.25, 'rango': (15.25, 15.25)},
        'factor_b': {'regla': 'factor_B de 0,03, 0,05 o 0,07 mientras el precio está bajo el z % del rango visto, y de 0,20 o 0,40 desde ahí (la de d)', 'inicial': 0.05, 'rango': (0.03, 0.4)},
        'perdida_max': {'regla': 'Pérdida máxima base de 85 USD fuera de la mitad de arriba del rango visto; dentro vale 74/85 de ese valor, nunca bajo 60 USD; con el precio bajo el 95 % de su media de 200 velas (si la regla r de d lo pide) vale 110 USD',
                        'inicial': 85.0, 'rango': (60.0, 110.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': ('Banda, segunda banda, peso total, factor_B por posición y fecha de partida: "p060_u030_q110_w998_l50_h200_z95_r95@2022-12-20" es la banda de 6,0 % bajo el precio, con 3,0 % del peso en una segunda banda que va hasta 11 % bajo el precio, '
                       'el 99,8 % de los niveles en las bandas y el resto parejo, factor_B de 0,050 con el precio bajo el 95 % del rango visto y de 0,200 desde ahí, pérdida máxima de 110 USD con el precio bajo el 95 % de su media de 200 velas, sin poner niveles hasta el 2022-12-20. Al azar (la semilla fija el sorteo)'),
              'reparto': ('250 niveles libres, más las OA abiertas, al azar (la semilla de cada corrida fija el sorteo). El 99,8 % va en dos bandas bajo el precio: el 96,8 % en la banda de 6,0 % (entre el 94 % del precio y el precio) '
                       'y el 3,0 % en una segunda banda más abajo (entre el 89 % y el 94 % del precio); el 0,2 % restante va parejo entre el mínimo y el máximo visto. Se rehace cada 3 días, sin poner niveles hasta el 2022-12-20. '
                       'Ejemplo: con el precio en 100 USD, de los 250 niveles unos 242 quedan entre 94 y 100 USD, unos 8 entre 89 y 94 USD y casi ninguno parejo en el resto del rango visto.'),
              'azar': True, 'semilla': 0, 'semillas': 84, 'opciones': REGLAS_D},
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
    ancho_txt, u_txt, q_txt, w_txt, l_txt, h_txt, z_txt, r_txt = cuerpo.split('_')
    regimen = int(r_txt[1:]) / 100
    fb_abajo = int(l_txt[1:]) / 1000
    fb_arriba = int(h_txt[1:]) / 1000
    peso = int(w_txt[1:]) / 1000
    ancho = int(ancho_txt[1:]) / 1000
    peso2 = int(u_txt[1:]) / 1000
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
    partes = [(peso - peso2, niv.tramo((1.0 - ancho) * e.precio, e.precio))]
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
