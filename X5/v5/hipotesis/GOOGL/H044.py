import pandas as pd

PARTIDAS = ['2022-05-23', '2023-06-05', '2024-01-02', '2024-07-01', '2025-01-02', '2025-07-01']
# q: desde qué % del rango visto está el precio "arriba"; s: cuánto se corre la banda hacia abajo cuando está arriba (en % del
# precio); m: con cuántas OA abiertas o más se corre (m0 la corre siempre). 'q85_s6_m0' es el control: la ganadora de H043.
REGLAS = ['q85_s6_m0'] + ['q%d_s%d_m%d' % (q, s, m) for q in (83, 85, 87) for s in (5, 6, 7, 8) for m in (5, 7, 10)]

HIPOTESIS = {
    'id': 'H044',
    'activo': 'GOOGL',
    'compara_con': 'H043',
    'cambio': 'La banda de niveles que se corre hacia abajo con el precio arriba en el rango visto (H043) se corre solo si hay OA abiertas: con 5, 7 o 10 OA o más. Con menos OA la banda queda pegada al precio como en H037. Ejemplo: con el rango visto entre 100 y 310 USD y el precio en 300 (95 % del rango), una banda de 15 % va de 255 a 300 USD; con corrimiento de 6 % pasa a 237 a 282 USD, pero solo si ya hay 7 OA abiertas, y con 3 OA sigue en 255 a 300 USD. Son 36 reglas (tramo de 83, 85 y 87 % del rango visto, corrimiento de 5, 6, 7 y 8 % del precio y 5, 7 o 10 OA) más el control con la ganadora de H043 (85 %, 6 % y sin mínimo de OA), en las seis partidas de H043 (2022-05-23, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01) y 10 semillas: 222 combinaciones y 2.220 corridas. Lo demás es H043: 250 niveles al azar con 99 % en la banda de 15 %, A en 20 USD, factor_B en 1, pérdida máxima de 62 USD, Δ de 3 días y nivel de riesgo 14.',
    'mecanismo': 'En H043 el corrimiento de la banda con el precio arriba subió las partidas tardías pero la del 2025-07-01 quedó en 6.118 USD (promedio de 34 semillas con 85 % y 6 %, contra 15.103 sin corrimiento), con peor caída de 68 %: el precio sube sin pausa y la banda corrida no compra. Las demás partidas con 85 % y 6 %: 41.556 (2022-05-23), 35.939 (2023-06-05), 29.495 (2024-01-02), 28.705 (2024-07-01) y 19.645 USD (2025-01-02). Con 90 % y 4 % la del 2025-07-01 quemó la cuenta en 91 % de las semillas y con 80 % y 4 %, en 24 %. El corrimiento hace falta cuando ya hay OA abiertas compradas arriba (48 OA en enero de 2025, H042); sin OA lo que conviene es comprar pegado al precio y seguir la subida. Comprobación antes de formular (3 semillas por celda, A en 20 USD, 62 USD, Δ de 3 días, 85 % del rango): con 6 % y mínimo de 5 o 7 OA el valor final promedio en USD y la peor caída por partida es 40.000 a 43.600 y 46 a 49 % (2022-05-23), 23.900 a 26.200 y 61 a 68 % (2024-07-01), 16.800 a 17.800 y 58 a 62 % (2025-01-02) y 15.100 a 17.000 y 41 a 42 % (2025-07-01), contra 41.400 a 44.800 y 46 a 49 %, 27.900 a 29.600 y 59 a 64 %, 20.000 a 20.400 y 55 a 60 % y 6.200 a 6.600 y 66 a 70 % sin mínimo de OA. O sea que la partida del 2025-07-01 sube de 6.000 a 16.000 USD y su caída baja de 68 a 41 %, y a cambio las de 2024-07-01 y 2025-01-02 pierden 3.000 a 4.000 USD. Con 8 % y 4 a 8 OA: 42.574, 27.394, 16.754 y 14.899 USD. El mínimo de OA entre 4 y 8 da lo mismo (la grilla de 27 reglas con 4, 6 y 8 OA da el mismo promedio por partida en casi todas); con 3 OA una semilla de la partida del 2025-07-01 cae a 4.799 y 1.979 USD, y desde 10 OA suben las caídas de la del 2025-01-02 (73 % en una semilla), desde 20 OA una semilla de esa partida queda en 928 USD (quemada) y con 40 OA lo hacen las tres. Con 80 % y 90 % las partidas quedan peor (80 %: 28.500 a 32.500, 15.300 a 16.800, 12.200 a 14.100 y 11.000 a 12.900 USD; 90 %: 38.000 a 38.900, 23.900 a 24.900, 16.500 a 17.200 y 14.500 a 15.400). Son tres semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es q85_s6_m0, la ganadora de H043 (8,337 con 34 semillas), con los mismos datos y las mismas semillas del resto. Cuenta como mejora una combinación con puntaje sobre 8,337 y 12 compras al año o más. Como el criterio premia la mejor combinación y esa es la de la partida de 2022, mirar también por partida: promedio por semilla por mínimo de OA (5, 7 y 10), por tramo (83, 85 y 87 %) y por corrimiento (5, 6, 7 y 8 %), las cuentas hundidas (valor final bajo 3.000 USD) y el mínimo entre partidas de cada celda, contra el control. Si el mínimo de OA sube la partida del 2025-07-01 sin bajar el puntaje de 2022, la regla queda; si la ganadora está en un borde (83 o 87 %, 5 u 8 %, 5 o 10 OA) la siguiente lo pasa, y si con 10 OA vuelven las cuentas hundidas del 2025-01-02, el borde de arriba está en 10 o antes. Si el puntaje baja de 8,337 pero el mínimo entre partidas sube, el siguiente paso mide qué se pierde de 2022 con cada mínimo de OA y no se toma esa regla como mejor.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 20 USD', 'inicial': 20.0, 'rango': (20.0, 20.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 62 USD', 'inicial': 62.0, 'rango': (62.0, 62.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Banda corrida y fecha de partida: "b15_w99_q85_s6_m10@2024-07-01" es banda de 15 % bajo el precio con 99 % de los niveles '
                       'en ella y el resto parejo; cuando el precio está desde el 85 % del rango visto y hay 10 OA o más la banda se corre 6 % del precio hacia '
                       'abajo (de 79 a 94 % del precio en vez de 85 a 100 %), sin poner niveles hasta el 2024-07-01. "m0" la corre aunque no haya OA. '
                       'Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10,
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
    ancho_txt, peso_txt, q_txt, s_txt, m_txt = regla.split('_')
    ancho = int(ancho_txt[1:]) / 100
    peso = int(peso_txt[1:]) / 10 ** (len(peso_txt) - 1)
    q = int(q_txt[1:]) / 100
    # Con el precio arriba en el rango visto la banda baja: no se compra cerca del techo y se espera una caída más profunda.
    pos = _posicion(e)
    corrimiento = int(s_txt[1:]) / 100 if (pos is not None and pos >= q and e.n_oa >= int(m_txt[1:])) else 0.0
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
