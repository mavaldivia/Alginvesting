import pandas as pd

# p: ancho de la banda bajo el precio en milésimas del precio ('p060' es 6,0 %). u: parte del peso que va en una segunda banda más abajo,
# en milésimas del total ('u045' es 4,5 %). q: hasta dónde llega la segunda banda bajo el precio, en milésimas ('q120' es 12 %).
SEGUNDAS = [(0, 100)] + [(u, q) for u in (30, 45, 60, 75, 95) for q in (100, 110, 120, 150)]

HIPOTESIS = {
    'id': 'H046',
    'activo': 'AMZN',
    'compara_con': 'H045',
    'cambio': 'Se agrega una segunda banda de niveles más abajo de la de 6 %: de los niveles que H045 pone en la banda (99,5 %), entre 3,0 y 9,5 % van en una banda que llega hasta 10, 11, 12 o 15 % bajo el precio, y el resto sigue en la de 6 % (el 0,5 % parejo igual). Ejemplo: con el precio en 150 USD y 250 niveles, H045 pone unos 249 niveles entre 141 y 150 USD; con 4,5 % en una segunda banda de 12 % pone unos 11 entre 132 y 141 USD, unos 237 entre 141 y 150 USD y 1 parejo. Son 21 combinaciones (una sin segunda banda, que es el control, y 5 pesos por 4 anchos) con 96 semillas, 2.016 corridas, partiendo el 2022-12-20 como en H045. Lo demás es H045: nivel de riesgo 100, 250 niveles al azar, A en 15 USD, factor_B de 0,1, pérdida máxima base de 85 USD (74/85 de eso en la mitad de arriba del rango visto) y Δ de 3 días.',
    'mecanismo': 'En AMZN la ganadora de H045 (banda de 6 %, 11,434; 52.837 USD, peor caída de 44,6 %) ya no tiene palancas de valor: lo medido con nivel 100 y la partida del 2022-12-20 (valor final promedio) da la misma meseta. La pérdida máxima dentro de la mitad de arriba, entre 87 y 100 % de la de fuera, da 53.306 a 53.367 USD y bajo 81 % pierde (49.900 a 50.700); factor_B, A y Δ de 3 a 4 días ya estaban planos (H041, H045); Δ de 24 horas o menos quema las cuentas; el peso de 99,8 a 99,99 % en la banda da 53.100 a 53.400 USD contra 52.441 con 99,5 % (16 semillas, una diferencia de 1 a 2 %); y la fecha de partida solo cambia la fase del reloj: de 8 fechas del 2022-11-15 al 2023-03-06 salen 3 valores distintos (45.700, 53.400 y 16.800 USD, con 2 cuentas hundidas de 8 en la peor fase), y la del 2022-12-20 es la mejor de las tres. Lo que sí se movió es la caída: con una segunda banda más abajo, en la partida del 2022-12-20 (16 semillas) el valor final promedio y la peor caída promedio son, sin segunda banda 52.441 y 45,8 %; con 4,5, 7,5, 9,5 y 12,5 % del peso hasta 12 % bajo el precio, 53.141 y 43,2 %, 52.581 y 42,9 %, 52.057 y 42,6 % y 51.146 y 42,4 %; con 9,5 % hasta 10, 11, 15, 20 y 30 %, 52.209 y 43,3 %, 52.786 y 43,2 %, 51.398 y 42,7 %, 50.579 y 43,3 % y 50.239 y 43,4 %. Con más peso (8 semillas) la caída llega a 41,1 % con 34,5 % hasta 12 % y a 39,2 % con 49,5 %, pero el valor baja a 45.714 y 41.723 USD. O sea que con 4,5 a 7,5 % del peso la caída baja unos 3 puntos sin costo de valor y de ahí en adelante el valor baja más rápido que la caída. Con 16 semillas el error del promedio es de unos 600 USD y 0,5 puntos de caída: es un indicio y no una medida; la hipótesis lo mide con 96 por combinación.',
    'comprobacion': 'El control es la combinación sin segunda banda (u000_q100), que repite la ganadora de H045 (11,434 con 72 semillas) con los mismos datos y la misma partida. Cuenta como mejora una combinación con puntaje sobre 11,434 y 12 compras al año o más; con el criterio actual 3 puntos de caída valen la mitad de 3 puntos de porcentaje del valor, o sea unos 0,1 de puntaje. Mirar el promedio por peso de la segunda banda (0 a 9,5 %) y por ancho (10 a 15 %), el valor final, la peor caída y las cuentas hundidas (valor final bajo 3.000 USD) contra el control, y la confiabilidad. Si la ganadora está en el peso más alto (9,5 %) o en el ancho más bajo o más alto, la siguiente pasa ese borde; si queda en 0 o 3,0 %, la segunda banda no aporta y se anota como lo medido. Con 96 semillas por combinación y 21 combinaciones, una diferencia de menos de 0,2 de puntaje entre pesos de 3,0 a 7,5 % es ruido y se toma la de menos caída.',
    'nivel_riesgo': 100,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 15 USD', 'inicial': 15.0, 'rango': (15.0, 15.0)},
        'factor_b': {'regla': 'Siempre 0,1', 'inicial': 0.1, 'rango': (0.1, 0.1)},
        'perdida_max': {'regla': 'Pérdida máxima base de 85 USD fuera de la mitad de arriba del rango visto; dentro vale 74/85 de ese valor, nunca bajo 60 USD',
                        'inicial': 85.0, 'rango': (60.0, 100.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Banda, segunda banda y fecha de partida: "p060_u045_q120@2022-12-20" es la banda de 6,0 % bajo el precio, con 4,5 % del peso en una segunda banda que va de 6 a 12 % bajo el precio, '
                       'sin poner niveles hasta el 2022-12-20 ("u000" no tiene segunda banda). El 99,5 % de los niveles va en las bandas y el resto parejo, al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 96, 'opciones': [f'p060_u{u:03d}_q{q:03d}@2022-12-20' for u, q in SEGUNDAS]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.50
PM_ZONA_REL = 74.0 / 85.0
PM_MIN = 60.0
PESO = 0.995


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    cuerpo, fecha = p.d.split('@')
    ancho_txt, u_txt, q_txt = cuerpo.split('_')
    ancho = int(ancho_txt[1:]) / 1000
    peso2 = int(u_txt[1:]) / 1000
    ancho2 = int(q_txt[1:]) / 1000
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = max(PM_MIN, pm * PM_ZONA_REL)
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    partes = [(PESO - peso2, niv.tramo((1.0 - ancho) * e.precio, e.precio))]
    if peso2 > 0:
        partes.append((peso2, niv.tramo((1.0 - ancho2) * e.precio, (1.0 - ancho) * e.precio)))
    forma = niv.mezcla(*partes, (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
