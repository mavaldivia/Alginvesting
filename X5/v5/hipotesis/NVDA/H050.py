# Zona de 30 % de arriba del rango visto, pérdida de 40 USD en ella y espera de 35 % de la ganadora de H049. Cambian el ancho de la banda
# (w, en milésimas del precio), el peso de los niveles que van en ella (f, en %) y una segunda banda más abajo: s, su peso en milésimas del peso total,
# y m, cuánto llega hacia abajo en % del ancho de la banda principal (la segunda banda va justo bajo la principal). 's0' es sin segunda banda.
PARES = [(65, 92), (65, 90), (70, 90)]
SEGUNDAS = [(0, 100)] + [(10, 100), (15, 80), (20, 100), (25, 80)]
OPCIONES = ['z30_p40_e35_w%d_f%d_s%d_m%d' % (w, f, sw, m) for (w, f) in PARES for (sw, m) in SEGUNDAS]

HIPOTESIS = {
    'id': 'H050',
    'activo': 'NVDA',
    'compara_con': 'H049',
    'cambio': 'Se agrega una segunda banda de niveles justo bajo la banda principal, con 1,0, 1,5, 2,0 o 2,5 % del peso total (el peso sale de la banda principal) y una profundidad de 80 o 100 % del ancho de la banda principal, cruzada con los tres pares de ancho y peso que quedaron arriba en H049 (banda de 6,5 % con 92 % de los niveles, de 6,5 % con 90 % y de 7,0 % con 90 %) y con un control sin segunda banda por par. Ejemplo: con el precio en 150 USD, banda de 6,5 % y 92 % de los niveles en ella, la banda principal va de 140,25 a 150 USD; con 2,0 % del peso en la segunda banda y profundidad de 100 %, 5 de cada 250 niveles pasan a ir entre 130,5 y 140,25 USD y la principal queda con el 90 %, o sea 225 en vez de 230. Son 15 combinaciones con 138 semillas, 2.070 corridas. Lo demás es H049: nivel de riesgo 40, A de 7,5 USD, factor_B de 0,7, pérdida máxima de 65 USD (40 USD en el 30 % de arriba del rango visto), espera de 35 % del rango visto antes de poner niveles y Δ de 2 días.',
    'mecanismo': 'En NVDA H049 dejó el ancho y el peso en una meseta: sus 20 combinaciones dan de 3,90 a 4,16 de puntaje promedio por semilla (control 3,84), con 41.143 a 42.165 USD de valor final en las del 6 a 7 %, y lo demás de la familia ya estaba en su máximo. Antes de formular se midió con la ganadora de H049 (banda de 6,5 %, 92 % de los niveles), nivel 40 y 12 semillas, el valor final promedio en USD, la peor caída y el mínimo entre semillas: nivel de riesgo de 30, 40, 50, 60, 80 y 100: 41.909, 41.997, 42.044, 42.046, 42.049 y 42.049 USD (40 % de caída en todos, o sea que el nivel ya no cambia nada sobre 40); pérdida de 40 USD en la zona alta con 30, 35, 40, 45 y 50 USD: 30.551, 35.445, 41.997, 41.226 y 39.730 USD (el 40 es un pico); zona de 20, 25, 30, 35 y 40 %: 39.901, 40.235, 41.997, 42.009 y 39.767 USD; espera de 25, 30, 40 y 45 %: 34.914 USD en las cuatro, contra 41.997 con 35 % (la espera solo fija la fecha de partida: probando fechas de partida de todo 2022 con la misma política hay solo 5 valores, 42.100 USD con 40,2 % de caída desde el 2022-03-30 si el reloj de Δ cae en esa fase, y 33.500 a 41.700 USD en las otras, así que la partida de 35 % ya está en la fase buena); pérdida máxima base de 55, 60, 70 y 75 USD: 41.856, 42.000, 41.954 y 42.000 USD (plano). La palanca nueva es la segunda banda, la que bajó la caída en AMZN: con 24 semillas, segunda banda de 0 (control), 1, 2 y 3 % del peso con profundidad de 50, 80, 100 y 120 % del ancho: 42.209 USD con 39,4 % de caída el control; 1 % con 80 y 100 %: 42.969 y 38,1 %, y 43.004 y 38,2 %; 2 % con 80 y 100 %: 42.949 y 38,2 %, y 42.814 y 38,1 %; 3 % con 80 y 100 %: 42.683 y 38,4 %, y 42.611 y 38,5 %; con 4, 6 y 9 % el valor baja a 42.337, 41.634 y 41.001 USD. O sea que la segunda banda de 1 a 3 % sube el valor de 1 a 2 % y baja la caída 1 punto, y de 4 % hacia arriba cuesta valor. El error del promedio es de unos 400 USD con 24 semillas, así que cada celda es un indicio y la comparación de H050 con 138 semillas lo mide.',
    'comprobacion': 'El control es w65_f92 sin segunda banda (la ganadora de H049, 4,140 con 98 semillas), con los mismos datos, y los otros dos pares también tienen su control sin segunda banda. Cuenta como mejora una combinación con puntaje sobre 4,140 y 12 compras al año o más. Con 138 semillas el error del promedio es de unos 0,02 de puntaje, así que una diferencia de más de 0,06 sobre su control se toma como real; menos que eso es parte de la meseta. Mirar el promedio por peso de la segunda banda (1,0 a 2,5 %) y por profundidad (80 y 100 %), el valor final, la peor caída (el criterio la paga a la mitad: bajar 1 punto de caída equivale a 0,5 puntos de F2 y 1 % más de valor son unos 0,04 de puntaje), el desvío entre semillas y el mínimo entre semillas contra el control de cada par. Si la ganadora está en el 2,5 % o en profundidad de 100 %, la siguiente pasa ese borde; si queda en 1,0 a 2,0 %, la segunda banda es parte de la meseta y NVDA no tiene más palancas de forma del reparto. Si ninguna combinación pasa de 4,25, se anota que NVDA llegó a su meseta con esta familia.',
    'nivel_riesgo': 40,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 7,5 USD', 'inicial': 7.5, 'rango': (7.5, 7.5)},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD; baja a 40 o 45 USD (la de d) en la zona de 30 % de arriba del rango visto', 'inicial': 65.0, 'rango': (40.0, 65.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': ('Pérdida máxima de la zona, espera, ancho y peso de la banda y segunda banda: "z30_p40_e35_w65_f92_s20_m100" es pérdida máxima de 40 USD con el precio en el 30 % de arriba del rango visto, '
                       'espera de 35 % del rango visto antes de poner niveles y niveles al azar con el 92 % en la banda del 6,5 % bajo el precio, de ahí 2,0 % del peso total en una segunda banda justo bajo ella '
                       'que llega hacia abajo el 100 % del ancho de la principal, y el 8 % parejo (la semilla fija el sorteo)'),
              'azar': True, 'semilla': 0, 'semillas': 138, 'opciones': OPCIONES},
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
    z_txt, m_txt, e_txt, w_txt, f_txt, s_txt, q_txt = p.d.split('_')
    peso2 = int(s_txt[1:]) / 1000
    prof = int(q_txt[1:]) / 100
    ancho = int(w_txt[1:]) / 1000
    peso = int(f_txt[1:]) / 100
    zona = int(z_txt[1:]) / 100
    espera = int(e_txt[1:]) / 100
    pos = _posicion(e)
    pm = float(m_txt[1:]) if (pos is not None and pos >= 1.0 - zona) else p.perdida_max
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < espera):
        return Ajuste(perdida_max=pm)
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
    return Ajuste(niveles=niveles, perdida_max=pm)
