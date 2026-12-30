import pandas as pd

PARTIDAS = ['2022-05-23', '2023-06-05', '2024-01-02']
# La ganadora de H048 (banda de 15 %, h de 62 y l de 48 USD con umbral de 4.000 USD, nivel de riesgo 75, Δ de 3 días) con A según dónde está el precio en el rango visto:
# k: posición (en %) desde la que A cambia; a: A bajo k y c: A desde k, en décimas de USD ('a215_c195' es 21,5 USD abajo y 19,5 USD arriba). 'k50_a210_c210' es el control de H048 (A de 21,0 USD siempre).
REGLAS = ['h62_l48_u4000_k%d_a%d_c%d' % (k, a, c) for k in (50, 60, 70) for a in (210, 215) for c in (190, 195, 200)]
REGLAS.append('h62_l48_u4000_k50_a210_c210')

REPARTO = ('250 niveles libres, más las OA abiertas, al azar (la semilla de cada corrida fija el sorteo). El 99 % va en una banda de 15 % bajo el precio (entre el 85 % del precio y el precio) y el 1 % restante va parejo entre el mínimo y el máximo visto; '
           'con el precio desde el 85 % del rango visto la banda se corre 6 % del precio hacia abajo (entre el 79 % y el 94 % del precio). Se rehace cada 3 días, sin poner niveles hasta la fecha de partida. '
           'Ejemplo: con el precio en 100 USD y por debajo del 85 % del rango visto, unos 248 de los 250 niveles quedan entre 85 y 100 USD y unos 2 parejos en el resto del rango; con el precio desde el 85 % del rango, esos 248 quedan entre 79 y 94 USD.')

HIPOTESIS = {
    'id': 'H049',
    'activo': 'GOOGL',
    'compara_con': 'H048',
    'cambio': 'A, que en H048 es de 20,5, 21,0 o 21,5 USD en todo el rango, pasa a depender de dónde está el precio en el rango visto: 21,0 o 21,5 USD mientras el precio esté bajo el 50, 60 o 70 % del rango y 19,0, 19,5 o 20,0 USD desde ahí, más un control de 21,0 USD siempre, en las tres partidas de H048 (2022-05-23, 2023-06-05 y 2024-01-02). Ejemplo: con el mínimo visto en 200 USD y el máximo en 300 USD, el 60 % es 260 USD; con el precio en 240 USD la primera OE queda a 21,5 USD bajo el precio (9,0 %), y con el precio en 280 USD a 19,5 USD bajo el precio (7,0 %), o sea que compra un poco más cerca cuando el precio está en lo alto del rango. Son 19 reglas por 3 partidas con 36 semillas, 2.052 corridas. Lo demás es H048: nivel de riesgo 75, 250 niveles al azar en una banda de 15 % bajo el precio con 99 % de ellos, corrida 6 % más abajo desde el 85 % del rango, factor_B de 1, pérdida máxima de 62 USD con la cuenta bajo 4.000 USD y de 48 USD desde ahí, y Δ de 3 días.',
    'mecanismo': 'En GOOGL H048 (10,890; 52.954 USD, caída de 40,1 %) subió con el nivel de riesgo 75 y la pérdida máxima por valor de cuenta, y quedó con A entre 20,5 y 21,5 USD en una meseta de la partida de 2022. Lo que no se había movido es A según la posición del precio. Antes de formular se midió con 8 semillas en las tres partidas la ganadora de H048 (puntaje de la ficha: 0,65 por valor final sobre 3.000 USD menos 1,11 por la peor caída, promedio de las tres partidas): A de 21,0 USD siempre da 6,78 (53.809 USD con 41 % de caída en la partida de 2022, 7.862 USD con 61 % en la de 2023 y 41.218 USD con 59 % en la de 2024); con 21,5 USD bajo el 60 % del rango y 19,5 USD desde ahí da 10,32 (53.350 USD y 44 %, 50.825 USD y 54 %, 47.611 USD y 56 %), con 21,0 y 19,5 USD 9,99, con 21,5 y 20,0 USD 9,85, con 21,5 y 20,5 USD 9,76, con 20,5 y 19,5 USD 9,49, y con el corte en 50, 70 y 40 % y 21,5 y 19,5 USD da 9,98, 9,82 y 9,54; con A más grande arriba (25 USD) baja a 6,95. O sea que A de 19,5 a 20,0 USD con el precio arriba rescata las partidas de 2023 y 2024 (de 7.862 a 50.825 USD en la primera) y deja la de 2022 casi igual (53.350 USD contra 53.809 USD, con 3 puntos más de caída), así que el puntaje de la mejor combinación (la de la partida de 2022) no tiene por qué subir y lo que sube es el promedio entre partidas, de 6,8 a 10,3. La pérdida máxima según la posición (40 a 100 USD abajo o arriba del 40, 60 y 80 % del rango) da de 8,93 a 9,83 sobre esa A y no la mejora. Son 8 semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es la ganadora de H048 (A de 21,0 USD, partida del 2022-05-23: 10,890 con 56 semillas, confiabilidad de 90 %) y viene como regla propia en la grilla, con las mismas partidas. Cuenta como mejora una combinación con puntaje sobre 10,890 y 12 compras al año o más; la medida previa no espera que la partida de 2022 suba (53.350 USD contra 53.809 USD), así que lo que se mira es el promedio por partida: que las de 2023-06-05 y 2024-01-02 pasen de los 7.862 y 41.218 USD del control a unos 50.000 y 47.000 USD. Con 36 semillas el error del promedio es de unos 0,1 de puntaje, así que una diferencia de menos de 0,25 se toma como parte de la meseta. Mirar el puntaje y el valor final por A de abajo (21,0 y 21,5 USD), A de arriba (19,0, 19,5 y 20,0 USD), corte (50, 60 y 70 %) y partida, la peor caída y las cuentas quemadas contra el control. Si las partidas de 2023 y 2024 suben y la de 2022 no, A por posición es una mejora de robustez y no de máximo, y la hipótesis siguiente la deja fija y busca el máximo de la partida de 2022 con otra palanca; si ninguna partida sube, A por posición es parte de la meseta de GOOGL y se cierra esa palanca.',
    'nivel_riesgo': 75,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 21,0 o 21,5 USD bajo la posición k del rango visto y de 19,0, 19,5 o 20,0 USD desde ahí (los de d); 21,0 USD siempre en el control', 'inicial': 21.0, 'rango': (19.0, 21.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de h USD con la cuenta bajo el umbral y de l USD desde ahí, según d (62 a 74 USD y 48 a 56 USD)', 'inicial': 62.0, 'rango': (40.0, 80.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': ('Pérdida máxima por valor de cuenta, A según la posición del precio y fecha de partida: "b15_w99_q85_s6_h62_l48_u4000_k60_a215_c195@2024-01-02" es banda de 15 % bajo el precio con 99 % de los niveles '
                       'en ella y el resto parejo; cuando el precio está desde el 85 % del rango visto la banda se corre 6 % del precio hacia abajo; '
                       'la pérdida máxima es de 62 USD mientras la cuenta esté bajo 4.000 USD y de 48 USD desde ahí; A es de 21,5 USD con el precio bajo el 60 % del rango visto y de 19,5 USD desde ahí; no se ponen niveles hasta el 2024-01-02. '
                       'Los niveles son al azar (la semilla fija el sorteo)'),
              'azar': True, 'semilla': 0, 'semillas': 36,
              'reparto': REPARTO,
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
    ancho_txt, peso_txt, q_txt, s_txt, h_txt, l_txt, u_txt, k_txt, a_txt, c_txt = regla.split('_')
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
    # Con el precio arriba en el rango visto la banda baja: no se compra cerca del techo y se espera una caída más profunda.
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
    return Ajuste(niveles=niveles, perdida_max=pm, a=a)
