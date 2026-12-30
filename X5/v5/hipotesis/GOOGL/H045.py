import pandas as pd

PERDIDAS = (60, 64, 68, 72, 76, 80)
PARTIDAS = ['2022-05-23', '2023-06-05', '2024-01-02', '2024-07-01', '2025-01-02', '2025-07-01']
# La banda se corre 6 % hacia abajo desde el 85 % del rango visto (la ganadora de H044); p: pérdida máxima en USD de la combinación.
REGLAS = ['p%d' % m for m in PERDIDAS]

HIPOTESIS = {
    'id': 'H045',
    'activo': 'GOOGL',
    'compara_con': 'H044',
    'cambio': 'El nivel de riesgo sube de 14 a 24 (el cupo de OA pasa de 0,99 a 1,34 veces la cuenta dividida por la pérdida máxima) y la pérdida máxima deja de ser fija en 62 USD: vale 60, 64, 68, 72, 76 u 80 USD, un valor por combinación. Ejemplo: con 3.000 USD de cuenta y 68 USD de pérdida máxima el cupo es de floor(1,34 × 3.000 / 68) = 59 OA, contra floor(0,99 × 3.000 / 62) = 47 en H044; con 60 USD sube a 67 OA y con 80 USD baja a 50. Son 6 pérdidas máximas en las seis partidas de H044 (2022-05-23, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01) y 56 semillas: 36 combinaciones y 2.016 corridas. Lo demás es la ganadora de H044: 250 niveles al azar con 99 % en la banda de 15 %, banda corrida 6 % hacia abajo desde el 85 % del rango visto (sin mínimo de OA), A en 20 USD, factor_B en 1 y Δ de 3 días.',
    'mecanismo': 'En GOOGL el nivel de riesgo nunca pasó de 14 (se probó 8, 10 y 14 con A de 3 USD y de 14 a 0 en H042) y quedó como lo que falta mover. Comprobación antes de formular (3 semillas por celda, regla q85_s6 de H044, A en 20 USD; valor final promedio en USD, peor caída y cuentas hundidas, o sea con valor final bajo 3.000 USD, por partida 2022-05-23, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01): con nivel 14 y 62 USD (cupo de 47 OA) 43.065 (47 %), 35.600 (53 %), 30.092 (58 %), 28.762 (61 %), 20.182 (57 %) y 6.342 (68 %), sin hundidas; con nivel 20 y 62 USD (cupo de 58) 44.512 (50 %), 42.089, 33.371, 31.260, 21.291 y 8.547, sin hundidas y con la caída entre 50 y 67 %; con nivel 25 y 62 USD (cupo de 66) 49.695 (49 %), 44.401, 34.464, 23.008 (1 hundida), 949 (las 3 hundidas) y 9.659; con nivel 30 y 62 USD (cupo de 75) 49.716 (49 %), 48.422, 36.971, 24.300, 1.061 (las 3 hundidas) y 10.353. O sea que subir el cupo mejora todas las partidas que no se hunden (la del 2023-06-05 de 35.600 a 48.422 USD) y a cambio la del 2025-01-02 queda quemada. Lo que manda es el cupo con la cuenta de partida y no el nivel ni la pérdida máxima por separado: nivel 30 con 80 USD (cupo de 58) da 43.945, 41.451, 33.757, 30.553, 21.677 y 8.663, igual que nivel 20 con 62 (cupo de 58), y nivel 30 con 70 USD (cupo de 66) hunde como nivel 25. Entre los niveles 21 y 24 con 62 USD (cupos de 59 a 64) la primera hundida aparece en el nivel 22 (cupo de 61: 1 semilla de 2024-07-01 y 1 de 2025-01-02) y las tres del 2025-01-02 en el 23. Con nivel 24 y 60, 64, 68, 72, 76 y 80 USD (cupos de 67, 62, 59, 55, 52 y 50): 49.948, 47.498, 44.754, 44.506, 44.203 y 42.841 USD en la partida de 2022 (caída de 48 a 50 %); desde 64 USD hacia abajo la partida del 2025-01-02 queda hundida en las 3 semillas (942 y 946 USD) y la del 2024-07-01 pierde 1 de 3 y desde 68 USD hacia arriba ninguna (2025-01-02: 21.730, 21.776, 21.471 y 20.831; 2025-07-01: 8.966, 8.612, 7.434 y 6.704). Dos formas de frenar la hundida con nivel 30 no la arreglaron: subir la pérdida máxima a 100, 130 o 200 USD con el precio desde el 80, 85 o 90 % del rango (2025-01-02 sigue en 1.061 en las 8 celdas) y dejar solo 40, 60, 80 o 120 niveles libres con el precio arriba (2022 baja de 49.716 a 46.638 y 48.371 USD, y 2025-01-02 sigue hundida). Son tres semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'No hay control con el mismo nivel de riesgo, porque el nivel es uno por hipótesis; se compara con la ganadora de H044 (q85_s6_m0, nivel 14 y 62 USD, 8,406 con 10 semillas, 42.493 USD y caída de 48,5 %). Cuenta como mejora una combinación con puntaje sobre 8,406 y 12 compras al año o más. Como el criterio premia la mejor combinación y esa es la de la partida de 2022, mirar también por partida: promedio por semilla por pérdida máxima (60 a 80 USD), las cuentas hundidas (valor final bajo 3.000 USD) y la peor caída, y el mínimo entre partidas de cada pérdida máxima. Si gana 60 o 64 USD (cupo de 67 o 62 OA) el puntaje sube por la partida de 2022 y se espera que 2024-07-01 y 2025-01-02 queden hundidas: se anota como mejor pero no como robusta, y la siguiente mide el cupo entre 59 y 62 OA. Si gana 68 USD o más, sin hundidas, el cupo de 59 OA o menos es el borde seguro y la siguiente prueba el cupo con otra regla de cuenta (por ejemplo cupo mayor solo con la cuenta sobre 6.000 USD). Si gana 80 USD (borde de arriba) la siguiente lo pasa. Si el puntaje no pasa de 8,406 con ninguna pérdida máxima, el nivel de riesgo queda en 14 y no se vuelve a subir sin otra regla.',
    'nivel_riesgo': 24,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 20 USD', 'inicial': 20.0, 'rango': (20.0, 20.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 60, 64, 68, 72, 76 u 80 USD, la que diga d', 'inicial': 62.0, 'rango': (60.0, 80.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': ('Pérdida máxima y fecha de partida: "b15_w99_q85_s6_p68@2024-07-01" es banda de 15 % bajo el precio con 99 % de los niveles '
                       'en ella y el resto parejo; cuando el precio está desde el 85 % del rango visto la banda se corre 6 % del precio hacia abajo '
                       '(de 79 a 94 % del precio en vez de 85 a 100 %); la pérdida máxima es de 68 USD y no se ponen niveles hasta el 2024-07-01. '
                       'Los niveles son al azar (la semilla fija el sorteo)'),
              'azar': True, 'semilla': 0, 'semillas': 56,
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
    ancho_txt, peso_txt, q_txt, s_txt, m_txt = regla.split('_')
    pm = float(m_txt[1:])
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
