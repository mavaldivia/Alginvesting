import pandas as pd

PARTIDAS = ['2022-05-23', '2023-06-05', '2024-01-02', '2024-07-01', '2025-01-02', '2025-07-01']
# q: desde qué % del rango visto está el precio "arriba"; s: cuánto se corre la banda hacia abajo cuando está arriba (en % del
# precio). 'q90_s0' es el control: la banda de H037 sin correr.
REGLAS = ['q90_s0'] + ['q%d_s%d' % (q, s) for q in (80, 85, 90) for s in (4, 6, 8)]

HIPOTESIS = {
    'id': 'H043',
    'activo': 'GOOGL',
    'compara_con': 'H037',
    'cambio': 'La banda de niveles deja de estar siempre pegada al precio: cuando el precio está desde el 80, 85 o 90 % del rango visto, la banda de 15 % se corre 4, 6 u 8 % del precio hacia abajo, y vuelve a su lugar cuando el precio baja de ese punto. Ejemplo: con el rango visto entre 100 y 310 USD y el precio en 300 (95 % del rango), la banda de 255 a 300 USD pasa con un corrimiento de 6 % a 237 a 282 USD; con el precio en 200 (48 %) queda en 170 a 200 USD. Son 9 combinaciones de tramo y corrimiento más el control sin corrimiento (la banda de H037), en las seis partidas de H037 (2022-05-23, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01) y 34 semillas: 60 combinaciones y 2.040 corridas. Lo demás es H037: 250 niveles al azar con 99 % en la banda, A en 20 USD, factor_B en 1, pérdida máxima de 62 USD, Δ de 3 días y nivel de riesgo 14. Los datos llegan ahora al 2026-12-29 (H037 corrió hasta el 12-22).',
    'mecanismo': 'En GOOGL las partidas tardías pierden entre 62 y 71 % y la del 2025-01-02 se hunde con la banda de H037: con los datos de hoy (3 semillas, A en 20 USD, 62 USD, Δ de 3 días) queda en 1.233 USD promedio con caída de 65 %, contra 34.407 USD y 52 % de la partida del 2022-05-23. El diagnóstico de H042 (H041, OA por OA) decía que esa caída viene de 48 OA compradas en enero de 2025 con el precio en el 92 % del rango visto: se compra abajo de un techo y después el precio sigue bajando con las OA abiertas. H042 intentó frenarlo subiendo la pérdida máxima arriba del rango y no sirvió (cortaba el tope de OA y costaba valor). Esta hipótesis mueve en cambio dónde caen los niveles: con el precio arriba el primer nivel queda más abajo y no se compra cerca del techo. Comprobación antes de formular (A en 20 USD, 62 USD, Δ de 3 días, 3 semillas; valor final promedio en USD y peor caída promedio, por partida del 2022-05-23, 2024-07-01, 2025-01-02 y 2025-07-01): sin corrimiento 34.407 y 52 %, 20.658 y 67 %, 1.233 y 65 %, 15.099 y 45 %; con 6 % desde el 90 % del rango 39.549 y 51 %, 26.713 y 65 %, 18.600 y 67 %, 5.611 y 71 %; con 6 % desde el 80 % 33.945 y 45 %, 22.168 y 57 %, 17.971 y 54 %, 8.791 y 51 %; con 10 % desde el 80 % 27.226 y 45 %, 18.504 y 53 %, 14.252 y 46 %, 6.431 y 49 %. O sea que el corrimiento rescata la partida del 2025-01-02 (de 1.233 a entre 14.000 y 19.000 USD) y con 6 % sube la del 2024-07-01, pero cuesta valor en la del 2025-07-01 (de 15.099 a entre 5.600 y 8.800 USD), donde el precio sube sin pausa y la banda corrida deja de comprar; con 10 % baja también el valor de 2022. Son tres semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es la combinación sin corrimiento (q90_s0), que es la banda de H037 con los datos de hoy: H037 dio 6,868 hasta el 2026-12-22 y esta hipótesis la mide de nuevo hasta el 12-29 en las mismas semillas que el resto. Cuenta como mejora una combinación con puntaje sobre el del control y 12 compras al año o más. Como el criterio premia la mejor combinación y esa suele ser de la partida de 2022, mirar por partida: promedio por semilla por tramo (80, 85 y 90 %) y por corrimiento (4, 6 y 8 %), las cuentas hundidas (valor final bajo 3.000 USD), el mínimo entre partidas de cada celda y la peor caída de las cuatro partidas desde el 2024-01-02, contra el control. Si el corrimiento sube las partidas tardías sin bajar las de 2022 y 2023, se mira el tramo y el corrimiento que dejan mejor el mínimo; si la ganadora queda en un borde (80 o 90 %, 4 u 8 %) la siguiente lo pasa. Si la partida del 2025-07-01 cae como en la comprobación y el promedio no sube, el corrimiento solo cambia una caída por otra y el riesgo de las partidas tardías de GOOGL viene de otra parte.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 20 USD', 'inicial': 20.0, 'rango': (20.0, 20.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 62 USD', 'inicial': 62.0, 'rango': (62.0, 62.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Banda corrida y fecha de partida: "b15_w99_q90_s6@2024-07-01" es banda de 15 % bajo el precio con 99 % de los niveles '
                       'en ella y el resto parejo; cuando el precio está desde el 90 % del rango visto la banda se corre 6 % del precio hacia '
                       'abajo (de 79 a 94 % del precio en vez de 85 a 100 %), sin poner niveles hasta el 2024-07-01. "s0" no corre la banda. '
                       'Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 34,
              'opciones': ['b15_w99_%s@%s' % (r, f) for r in REGLAS for f in PARTIDAS]},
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
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return None
    ancho_txt, peso_txt, q_txt, s_txt = regla.split('_')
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
    return Ajuste(niveles=niveles)
