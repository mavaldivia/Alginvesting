import pandas as pd

PARTIDAS = ['2022-05-23', '2024-01-02']
# La ganadora de H049 (banda de 15 % bajo el precio con 99 % de los niveles, A de 21,0 USD, pérdida máxima de 62 USD con la cuenta bajo 4.000 USD y 48 USD desde ahí, nivel de riesgo 75, Δ de 3 días)
# con un hueco bajo el precio: la banda ya no parte en el precio sino g décimas de % más abajo (en 'g50' son 5,0 % del precio) y llega a b % bajo el precio. 'b15' con 'g00' es el control (H049).
REGLAS = ['b%d_w99_q85_s6_h62_l48_u4000_k50_a210_c210_g%d' % (b, g) for b in (10, 11, 12, 13) for g in (45, 50, 55)]
REGLAS.append('b15_w99_q85_s6_h62_l48_u4000_k50_a210_c210_g00')

REPARTO = ('250 niveles libres, más las OA abiertas, al azar (la semilla de cada corrida fija el sorteo). El 99 % va en una banda bajo el precio que ya no parte en el precio sino g % más abajo (el hueco, de 4,5 a 5,5 %) y llega hasta b % bajo el precio (de 10 a 13 %); el 1 % restante va parejo entre el mínimo y el máximo visto. '
           'Con el precio desde el 85 % del rango visto la banda se corre 6 % del precio hacia abajo. Se rehace cada 3 días, sin poner niveles hasta la fecha de partida. '
           'Ejemplo: con el precio en 100 USD, hueco de 5,0 % y banda hasta 10 %, y el precio bajo el 85 % del rango visto, unos 248 de los 250 niveles quedan entre 90 y 95 USD (uno cada 0,02 USD) y unos 2 parejos en el resto del rango; con el precio desde el 85 % del rango esos 248 quedan entre 84 y 89 USD.')

HIPOTESIS = {
    'id': 'H050',
    'activo': 'GOOGL',
    'compara_con': 'H049',
    'cambio': 'La banda de niveles, que en H049 parte justo en el precio y llega a 15 % bajo el precio, pasa a partir g más abajo: hueco de 4,5, 5,0 o 5,5 % del precio sin niveles, y banda que llega a 10, 11, 12 o 13 % bajo el precio (12 reglas más el control de H049, hueco 0 y banda de 15 %, en las partidas 2022-05-23 y 2024-01-02, 26 combinaciones con 79 semillas, 2.054 corridas). Ejemplo: con el precio en 100 USD, hueco de 5,0 % y banda hasta 10 %, los niveles quedan entre 90 y 95 USD (en H049 estaban entre 85 y 100 USD), y con el precio desde el 85 % del rango visto la banda se corre 6 USD más abajo, entre 84 y 89 USD. Lo demás es H049: 250 niveles al azar con 99 % en la banda, A de 21,0 USD, factor_B de 1, pérdida máxima de 62 USD con la cuenta bajo 4.000 USD y de 48 USD desde ahí, nivel de riesgo 75 y Δ de 3 días.',
    'mecanismo': 'En GOOGL H049 (10,896; 52.964 USD, caída de 39,4 %) quedó con A, la pérdida máxima, el nivel de riesgo y el reloj en una meseta de la partida de 2022, y sin una forma de reparto nueva desde H043 (banda corrida con el precio arriba). Antes de formular se midió con 8 semillas en las tres partidas (2022-05-23, 2023-06-05 y 2024-01-02; puntaje de la ficha: 0,65 por valor final sobre 3.000 USD menos 1,11 por la peor caída) la ganadora de H049 con un hueco bajo el precio donde no hay niveles: el control (banda de 15 % pegada al precio) da 6,78 de promedio por partida (53.809 USD y 41 % de caída, 7.862 USD y 61 %, 41.218 USD y 59 %); con hueco de 2 % y banda de 15 % da 9,28 (51.861 USD y 38 %, 47.023 USD y 61 %, 38.372 USD y 53 %); con hueco de 5 % y banda de 10 % da 11,70 (64.274 USD y 61 %, 64.274 USD y 61 %, 43.860 USD y 59 %), y con hueco de 5 % da 9,90 con banda de 11 %, 9,41 con 9 % y 8,72 con 13 %. El paisaje tiene precipicios: con hueco de 6 a 7 % y banda de 9 a 11 % da de 2,0 a 2,2 (de 2.500 a 3.000 USD) y con hueco de 4 % y banda de 9 a 11 % de −0,1 a 5,1. O sea que el pico está en el hueco de 5 % con banda de 10 a 13 % (48.000 a 64.000 USD) pero a un paso de un precipicio; y la banda de 10 % con hueco de 5 % tiene 61 % de caída, más que el control (41 %), así que lo que sube es el valor final y no la peor caída. Con 8 semillas parte de la mejora puede ser suerte de la grilla; esta hipótesis la mide con 79 semillas en una grilla más fina alrededor del pico.',
    'comprobacion': 'El control es la ganadora de H049 (banda de 15 % pegada al precio, A de 21,0 USD, partida del 2022-05-23: 10,896 con 36 semillas) y viene dentro de la grilla con las 79 semillas nuevas. Cuenta como mejora una combinación con puntaje sobre 10,896 y 12 compras al año o más; la medida previa da 13,2 para la banda de 10 % con hueco de 5 % en la partida de 2022 contra 11,1 del control (+2,0). Con 79 semillas el error del promedio por combinación es de unos 0,3, así que una diferencia de menos de 0,6 sobre el control se toma como parte de la meseta. Mirar el promedio por hueco (4,5, 5,0 y 5,5 %) y por ancho (10, 11, 12 y 13 %) en las dos partidas, el valor final y la peor caída contra el control (la caída de la medida previa es de 61 % contra 41 %, y el criterio solo la pesa en 1,11 por punto) y la confiabilidad del promedio. Si la ganadora cae en el borde de la grilla (hueco de 4,5 o 5,5 %, o banda de 10 o 13 %) se desafía con valores más allá; si la caída es de 60 % o más en todas las que superan al control, la mejora se anota como riesgo de la ficha de GOOGL; si ninguna combinación pasa 0,6 sobre el control, el hueco se declara meseta.',
    'nivel_riesgo': 75,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 21,0 USD siempre', 'inicial': 21.0, 'rango': (21.0, 21.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de h USD con la cuenta bajo el umbral y de l USD desde ahí, según d (62 a 74 USD y 48 a 56 USD)', 'inicial': 62.0, 'rango': (40.0, 80.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': ('Ancho de la banda, pérdida máxima por valor de cuenta, A, hueco y fecha de partida: "b10_w99_q85_s6_h62_l48_u4000_k50_a210_c210_g50@2024-01-02" es banda que llega a 10 % bajo el precio, sin niveles en el 5,0 % de arriba (hueco), con 99 % de los niveles '
                       'en ella y el resto parejo; cuando el precio está desde el 85 % del rango visto la banda se corre 6 % del precio hacia abajo; '
                       'la pérdida máxima es de 62 USD mientras la cuenta esté bajo 4.000 USD y de 48 USD desde ahí; A es de 21,0 USD siempre; no se ponen niveles hasta el 2024-01-02. '
                       'Los niveles son al azar (la semilla fija el sorteo)'),
              'azar': True, 'semilla': 0, 'semillas': 79,
              'reparto': REPARTO,
              'opciones': ['%s@%s' % (r, f) for r in REGLAS for f in PARTIDAS]},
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
    ancho_txt, peso_txt, q_txt, s_txt, h_txt, l_txt, u_txt, k_txt, a_txt, c_txt, g_txt = regla.split('_')
    # La cuenta es el valor del cierre anterior; 'u0' (el control) nunca baja del umbral.
    pm = float(h_txt[1:]) if e.valor < float(u_txt[1:]) else float(l_txt[1:])
    # A depende de dónde está el precio en el rango visto: `a` bajo el `k` % y `c` desde ahí.
    pos = _posicion(e)
    a = int(c_txt[1:]) / 10 if (pos is not None and pos >= int(k_txt[1:]) / 100) else int(a_txt[1:]) / 10
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm, a=a)
    ancho = int(ancho_txt[1:]) / 100
    peso = int(peso_txt[1:]) / 10 ** (len(peso_txt) - 1)
    q = int(q_txt[1:]) / 100
    hueco = int(g_txt[1:]) / 1000
    # Con el precio arriba en el rango visto la banda baja: no se compra cerca del techo y se espera una caída más profunda.
    corrimiento = int(s_txt[1:]) / 100 if (pos is not None and pos >= q) else 0.0
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho - corrimiento) * e.precio, (1.0 - hueco - corrimiento) * e.precio)),
                       (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm, a=a)
