import pandas as pd

PARTIDAS = ['2022-05-23', '2023-06-05', '2025-01-02']
# h: pérdida máxima mientras la cuenta esté bajo el umbral; l: pérdida máxima desde el umbral; u: umbral en USD de cuenta (la regla de H046).
# 'h66_l50_u4000' es la ganadora de H046; cambian h, l y A (A viene de la combinación, no de d).
REGLAS = ['h%d_l%d_u4000' % (h, l) for h in (66, 70) for l in (50, 54)]

HIPOTESIS = {
    'id': 'H047',
    'activo': 'GOOGL',
    'compara_con': 'H046',
    'cambio': 'A, que está fijo en 20 USD desde H037, pasa a 20,0, 20,5, 21,0 o 21,5 USD, cruzado con la regla de pérdida máxima por valor de cuenta de H046 (h de 66 o 70 USD con la cuenta bajo 4.000 USD y l de 50 o 54 USD desde ahí) y con 3 partidas (2022-05-23, 2023-06-05 y 2025-01-02). Ejemplo: con A de 21 USD y el precio en 280 USD, la OE más cercana queda a 21 USD bajo el precio (7,5 %), contra 20 USD (7,1 %) con A de 20. Son 48 combinaciones (4 de A por 4 reglas por 3 partidas) con 42 semillas, 2.016 corridas. Lo demás es H046: nivel de riesgo 24, 250 niveles al azar en una banda de 15 % bajo el precio con el 99 % de ellos y el resto parejo, la banda corrida 6 % desde el 85 % del rango visto, factor_B de 1 y Δ de 3 días.',
    'mecanismo': 'En GOOGL H046 queda en una meseta: sus 28 reglas de pérdida máxima dan de 9,87 a 10,13 de promedio en la partida del 2022-05-23 (h de 66 a 74, l de 46 a 54 y umbral de 4.000 a 6.000 USD, 12 semillas) y el control de 60 USD fijos da 9,87. Antes de formular se midió con la ganadora de H046 (h de 66, l de 50 y umbral de 4.000 USD) y 6 semillas, partidas del 2022-05-23, 2023-06-05 y 2025-01-02 (valor final promedio en USD y peor caída; entre paréntesis las cuentas hundidas de 6): A de 20 USD 50.827 y 52 %, 49.282 y 56 %, 14.711 y 67 % (2); A de 16, 17,5, 18,5 y 19 USD en la de 2022, 32.962 y 71 %, 31.658 y 70 %, 29.432 y 61 % y 31.611 y 61 %; A de 21, 22 y 23,5 USD, 51.346 y 48 %, 48.770 y 51 % y 47.142 y 51 % (en la del 2023-06-05, 44.975, 44.526 y 46.769 USD con 60, 62 y 53 % de caída). O sea que A de 20 a 21 USD es una meseta con precipicio hacia abajo (de 20 a 19 USD se pierde un tercio del valor) y de 22 hacia arriba baja de a poco. Lo demás de H046 está plano o es un máximo: factor_B de 0,5, 0,7 y 0,85 da 28.649, 36.989 y 34.227 USD contra 50.827 con 1,0; Δ de 48, 96, 120 y 168 horas da 46.358, 45.234, 47.271 y 43.874 USD contra 50.827 con 72; una segunda banda más abajo (el truco que bajó la caída en AMZN) con 2, 5, 10 y 20 % del peso da 47.710, 47.606, 45.968 y 41.063 USD y 56, 56, 55 y 53 % de caída en la de 2022, o sea que aquí cuesta valor sin bajar la caída. La pérdida máxima por valor de cuenta ya dio su ganancia en H046. Son 6 semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es A de 20,0 USD con h de 66, l de 50 y umbral de 4.000 USD, la ganadora de H046 (10,065 con 12 semillas), con los mismos datos; con 42 semillas por combinación el error del promedio es de unos 0,07 de puntaje. Cuenta como mejora una combinación con puntaje sobre 10,065 y 12 compras al año o más. Mirar el promedio por A (20,0 a 21,5 USD), por h y por l, por partida, el valor final, la peor caída (A de 21 USD bajó 4 puntos en la medida de 2022), las cuentas hundidas y las corridas quemadas contra el control. Si la ganadora está en A de 21,5 USD, la siguiente pasa ese borde (22 USD ya baja el valor); si queda en 20 o 20,5 USD, A está en su máximo y GOOGL no tiene más palancas de este tipo. Una diferencia de menos de 0,15 de puntaje entre combinaciones vecinas es de ruido.',
    'nivel_riesgo': 24,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 20,0, 20,5, 21,0 o 21,5 USD', 'inicial': 20.0, 'rango': (20.0, 21.5), 'opciones': [20.0, 20.5, 21.0, 21.5]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de h USD con la cuenta bajo el umbral y de l USD desde ahí, según d (60 USD fijos en el control)', 'inicial': 62.0, 'rango': (40.0, 80.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': ('Pérdida máxima por valor de cuenta y fecha de partida: "b15_w99_q85_s6_h70_l50_u5000@2024-07-01" es banda de 15 % bajo el precio con 99 % de los niveles '
                       'en ella y el resto parejo; cuando el precio está desde el 85 % del rango visto la banda se corre 6 % del precio hacia abajo; '
                       'la pérdida máxima es de 70 USD mientras la cuenta esté bajo 5.000 USD y de 50 USD desde ahí; no se ponen niveles hasta el 2024-07-01. '
                       'Los niveles son al azar (la semilla fija el sorteo)'),
              'azar': True, 'semilla': 0, 'semillas': 42,
              'opciones': ['b15_w99_q85_s6_%s@%s' % (r, f) for r in REGLAS for f in PARTIDAS]},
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
    regla, fecha = p.d.split('@')
    ancho_txt, peso_txt, q_txt, s_txt, h_txt, l_txt, u_txt = regla.split('_')
    # La cuenta es el valor del cierre anterior; 'u0' (el control) nunca baja del umbral.
    pm = float(h_txt[1:]) if e.valor < float(u_txt[1:]) else float(l_txt[1:])
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm)
    ancho = int(ancho_txt[1:]) / 100
    peso = int(peso_txt[1:]) / 10 ** (len(peso_txt) - 1)
    q = int(q_txt[1:]) / 100
    # Con el precio arriba en el rango visto la banda baja: no se compra cerca del techo y se espera una caída más profunda.
    pos = _posicion(e)
    corrimiento = int(s_txt[1:]) / 100 if (pos is not None and pos >= q) else 0.0
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho - corrimiento) * e.precio, (1.0 - corrimiento) * e.precio)),
                       (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
