import pandas as pd

PARTIDAS = ['2022-05-23', '2023-06-05', '2024-01-02', '2024-07-01', '2025-01-02', '2025-07-01']
# h: pérdida máxima mientras la cuenta esté bajo el umbral; l: pérdida máxima desde el umbral; u: umbral en USD de cuenta.
# 'h60_l60_u0' es el control: 60 USD fijos, la ganadora de H045. La banda es la de H045 (15 % bajo el precio, 99 %, corrida 6 % desde el 85 % del rango).
REGLAS = ['h60_l60_u0'] + ['h%d_l%d_u%d' % (h, l, u) for h in (66, 70, 74) for l in (46, 50, 54) for u in (4000, 5000, 6000)]

HIPOTESIS = {
    'id': 'H046',
    'activo': 'GOOGL',
    'compara_con': 'H045',
    'cambio': 'La pérdida máxima deja de ser fija: vale h (66, 70 o 74 USD) mientras la cuenta esté bajo un umbral (4.000, 5.000 o 6.000 USD) y l (46, 50 o 54 USD) desde ahí, con la cuenta medida en el cierre de la vela anterior. Ejemplo: con h de 70, l de 50 y umbral de 5.000 USD, con 3.000 USD de cuenta el cupo de OA es floor(1,34 × 3.000 / 70) = 57 y con 8.000 USD es floor(1,34 × 8.000 / 50) = 214. Hay 28 reglas (27 combinaciones y el control de 60 USD fijos, la ganadora de H045) por 6 partidas (del 2022-05-23 al 2025-07-01) y 12 semillas, 2.016 corridas. Lo demás es H045: nivel de riesgo 24, 250 niveles al azar en una banda de 15 % bajo el precio con el 99 % de ellos y el resto parejo, la banda corrida 6 % hacia abajo desde el 85 % del rango visto, A de 20 USD, factor_B de 1 y Δ de 3 días.',
    'mecanismo': 'En GOOGL la ganadora de H045 (P de 60 USD, 9,787; 48.425 USD, caída de 51,3 %) está en el borde de abajo de la pérdida máxima probada (de 60 a 80 USD) y rinde más cuanto más baja es: promedio por partida del 2022-05-23 con 60, 64, 68, 72, 76 y 80 USD de 9,86, 9,53, 8,93, 8,62, 8,60 y 8,38; pero las partidas tardías se queman con la pérdida baja (la del 2025-01-02 con 60 USD: 100 % de corridas quemadas; con 80 USD, ninguna). Antes de formular se midió con 3 semillas por partida (valor final promedio en USD y peor caída, partidas del 2022-05-23, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01; entre paréntesis las cuentas hundidas de 3, o sea con valor final bajo 3.000 USD): 60 USD fijos 49.948, 44.826, 35.279, 22.870 (1), 946 (3) y 9.452; 50 USD fijos 51.146, 49.619, 40.206, 13.142 (2), 1.159 (3) y 8.259 (1). Con 56, 52, 48, 44 y 40 USD fijos la del 2022 da 50.458, 51.049, 51.410, 49.084 y 46.897 y la del 2023, 48.439, 49.557, 49.494, 47.246 y 44.990, o sea que sube hasta unos 50 USD y de ahí baja; la del 2025-01-02 queda hundida con todas (de 1.057 a 1.367 USD). Con la pérdida por valor de cuenta (h, l y umbral): 70, 50 y 5.000 da 50.540, 48.498, 34.554, 30.131, 21.542 y 9.553 USD sin ninguna cuenta hundida de las 18 y caídas de 51 a 66 %; con h de 64 y 66 la del 2025-01-02 se hunde (942 con 3 de 3 y 14.824 con 1 de 3), con 74 y 76 queda en 21.275 y 21.230; con l de 46, 48 y 52 las seis partidas cambian menos de 1.500 USD; con umbral de 3.500 se hunde una de la del 2024-07-01, con 4.000 da 31.333 y con 6.000 da 33.691 en la del 2024-01-02. Las partidas tardías se queman cuando h da un cupo de 60 OA o más con 3.000 USD de cuenta (62 con 64 USD, 60 con 66 y 57 con 70). Una lectura posible, no medida OA por OA, es que el cupo grande de partida llena la caída de enero de 2025 con OA compradas arriba, y que con la cuenta más grande el mismo cupo ya no quema. Son 3 semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es h60_l60_u0, 60 USD fijos con las seis partidas, que repite la ganadora de H045 (9,787 con 56 semillas) con los mismos datos. Cuenta como mejora una combinación con puntaje sobre 9,787 y 12 compras al año o más. Mirar el promedio por h (66, 70 y 74), por l (46, 50 y 54) y por umbral (4.000, 5.000 y 6.000), por partida, el valor final, la peor caída, las cuentas hundidas y las corridas quemadas contra el control, y la confiabilidad. Como el criterio premia la mejor combinación, la ganadora seguirá siendo de la partida del 2022-05-23; lo que muestra si la regla sirve en general es el promedio de las seis partidas y que no queden hundidas las del 2024-07-01 y 2025-01-02 (con 60 USD fijos, 1 de 3 y 3 de 3). Si la ganadora está en h de 66 o 74, en l de 46 o 54 o en un umbral de 4.000 o 6.000, la siguiente pasa ese borde. Con 12 semillas por combinación, una diferencia de menos de 0,3 de puntaje entre combinaciones es de ruido (el desvío entre semillas de la ganadora de H045 es de 0,54).',
    'nivel_riesgo': 24,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 20 USD', 'inicial': 20.0, 'rango': (20.0, 20.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de h USD con la cuenta bajo el umbral y de l USD desde ahí, según d (60 USD fijos en el control)', 'inicial': 62.0, 'rango': (40.0, 80.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': ('Pérdida máxima por valor de cuenta y fecha de partida: "b15_w99_q85_s6_h70_l50_u5000@2024-07-01" es banda de 15 % bajo el precio con 99 % de los niveles '
                       'en ella y el resto parejo; cuando el precio está desde el 85 % del rango visto la banda se corre 6 % del precio hacia abajo; '
                       'la pérdida máxima es de 70 USD mientras la cuenta esté bajo 5.000 USD y de 50 USD desde ahí; no se ponen niveles hasta el 2024-07-01. '
                       'Los niveles son al azar (la semilla fija el sorteo)'),
              'azar': True, 'semilla': 0, 'semillas': 12,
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
