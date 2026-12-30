import pandas as pd

PARTIDAS = ['2022-09-20', '2022-12-06', '2023-03-07']
# La ganadora de H045 (umbral de 65 %, no comprar desde el 76 % del rango, pérdida base de 100 USD) con 85 o 100 USD de pérdida base; cambian N, A y factor_B.
REGLAS_D = ['u65_n8_w70_q76_m6000_h%d_l%d_t0' % (hl, hl) for hl in (85, 100)]
OPCIONES_D = [r + '@' + f for r in REGLAS_D for f in PARTIDAS]

HIPOTESIS = {
    'id': 'H047',
    'activo': 'MSFT',
    'compara_con': 'H045',
    'cambio': 'La cantidad de niveles libres, fija en 150 desde H037, pasa a 220, 235 o 250 (el tope de N de la ficha), cruzada con A de 36, 38 o 40 USD, factor_B de 0,45 o 0,5, pérdida base de 85 o 100 USD y tres partidas (2022-09-20, 2022-12-06 y 2023-03-07, las tres de mejor puntaje con N de 250). Ejemplo: con el precio en 400 USD y la banda angosta de 8 %, la banda va de 368 a 400 USD; con 150 niveles libres quedan 148 en la banda de 32 USD (un nivel cada 0,22 USD), con 250 quedan 247 (uno cada 0,13 USD). Son 108 combinaciones con 20 semillas, 2.160 corridas. Lo demás es H045: nivel de riesgo 38, Δ de 13 días, umbral de 65 %, banda ancha de 70 %, pérdida máxima de 6.000 USD desde el 76 % del rango visto (cupo 0), 99 % de los niveles en la banda y niveles al azar.',
    'mecanismo': 'En MSFT la ganadora de H045 (11,526; 43.622 USD, caída de 27,4 %) y H046 (11,517) quedaron en una meseta en todo menos en N, que no se movía desde H037 (150, con la regla de entonces). Antes de formular se midió con 8 semillas la ganadora de H045 en la partida del 2022-09-20 (valor final promedio en USD y peor caída): N de 100, 120, 150, 180, 220 y 250: 30.218 y 26 %, 36.271 y 26 %, 43.988 y 28 %, 51.722 y 29 %, 62.109 y 31 % y 69.342 y 32 %; con la parte en la banda de 99,5 %: N de 150, 190, 220 y 250: 44.439 y 28 %, 54.517 y 30 %, 62.381 y 31 % y 69.547 y 32 %. En el puntaje de la ficha (0,82 por valor final sobre 3.000 USD menos 1,43 por la peor caída) son unos 11,6 con N de 150 y 18,6 con 250. El costo está en las partidas tardías: con N de 190, 220 y 250 la del 2023-06-05 da 13.998, 3.313 y 2.876 USD con 5 a 6 cuentas hundidas de 8, y la del 2024-01-02 31.307, 21.671 y 7.423 USD (con 150 niveles, 30.750 y 27.805 USD sin cuentas hundidas); por eso se miran solo las tres partidas de 2022 y 2023-03, donde 250 niveles dan 69.5, 64.6 y 60.0 mil USD con 33, 42 y 44 % de caída y ninguna cuenta hundida (partidas semanales de 2022-02 a 2023-04, 4 semillas, N de 250). Con N de 250 el resto sigue en su máximo: A de 30, 34, 42, 46 y 54 USD da 51.501, 66.424, 58.835, 67.702 y 3.562 USD contra 69.547 con 38; factor_B de 0,35, 0,45, 0,6 y 0,7 da 60.209, 69.206, 64.580 y 57.585 USD; Δ de 10, 12, 14 y 16 días da 53.717, 59.273, 60.541 y 49.715 USD contra 69.547 con 13 días; nivel de riesgo de 25, 32, 45 y 55 da 65.601, 68.994, 70.158 y 70.458 USD (plano sobre 38); pérdida base de 85, 115, 130 y 150 USD da 70.398, 68.239, 65.519 y 60.084 USD; umbral de 58, 62 y 70 % da 47.840, 51.015 y 62.867 USD; no comprar desde el 70, 73, 79 y 82 % del rango da 54.661, 68.402, 68.884 y 66.092 USD. Una segunda banda de niveles más abajo (el truco que bajó la caída en AMZN y NVDA) no sirve: con N de 150 da 42.505 a 43.670 USD contra 43.988. Son 4 a 8 semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es la ganadora de H045 (150 niveles, A de 38 USD, factor_B de 0,5, pérdida base de 100 USD, partida del 2022-09-20: 11,526), que con 150 niveles queda fuera de la grilla y se compara con los valores de N de 220 a 250, el tope de la ficha. Cuenta como mejora una combinación con puntaje sobre 11,526 y 12 compras al año o más; con N de 250 el puntaje medido es de unos 18, pero el error entre semillas pesa en el criterio y sube con el valor final. Mirar el promedio por N (220, 235 y 250), por A, por factor_B y por partida, el valor final, la peor caída, las cuentas quemadas y el máximo de OA a la vez contra el control. Como N de 250 es el máximo de N que permite la ficha (el borde no se puede pasar), la siguiente hipótesis fija N en 250 y mueve otra cosa. Si la ganadora no está en 250, se mira el máximo de OA a la vez y las cuentas quemadas de las combinaciones con 250. Una diferencia de menos de 0,3 de puntaje entre combinaciones vecinas es parte de la meseta.',
    'nivel_riesgo': 38,
    'reglas': {
        'n': {'regla': 'De 220, 235 o 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más cercanos al precio', 'inicial': 250, 'rango': (2, 250), 'opciones': [220, 235, 250]},
        'a': {'regla': 'A de 36, 38 o 40 USD', 'inicial': 38.0, 'rango': (36.0, 40.0), 'opciones': [36.0, 38.0, 40.0]},
        'factor_b': {'regla': 'factor_B de 0,45 o 0,5', 'inicial': 0.5, 'rango': (0.45, 0.5), 'opciones': [0.45, 0.5]},
        'perdida_max': {'regla': 'Pérdida máxima base de h USD con la cuenta bajo el umbral t y de l USD desde ahí (la de d, 100 fijos en el control); con el precio en el tramo de arriba del rango visto sube a 6.000 USD', 'inicial': 100.0, 'rango': (80.0, 6000.0)},
        'delta_h': {'regla': 'Cada 13 días', 'inicial': 312.0, 'rango': (312.0, 312.0)},
        'd': {'regla': ('Umbral, banda angosta, banda ancha, tramo de arriba con su pérdida máxima, pérdida base por valor de cuenta y fecha de partida: '
                       '"u65_n8_w70_q76_m6000_h110_l90_t4000@2024-07-01" es banda de 8 % bajo el precio mientras el precio esté hasta en el 65 % de abajo del rango visto y de 70 % si está más arriba, '
                       'con pérdida máxima de 6.000 USD cuando el precio está desde el 76 % del rango visto (cupo 0) y, en el resto, de 110 USD mientras la cuenta esté bajo 4.000 USD y de 90 USD desde ahí, '
                       'sin poner niveles hasta el 2024-07-01. El 99 % de los niveles va en la banda y el resto parejo; los niveles son al azar (la semilla fija el sorteo)'),
              'azar': True, 'semilla': 0, 'semillas': 20, 'opciones': OPCIONES_D},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


PESO = 0.99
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
    umbral_txt, angosta_txt, ancha_txt, q_txt, m_txt, h_txt, l_txt, t_txt = regla.split('_')
    # La cuenta es el valor del cierre anterior; 't0' (el control) nunca baja del umbral.
    pm_base = float(h_txt[1:]) if e.valor < float(t_txt[1:]) else float(l_txt[1:])
    umbral = int(umbral_txt[1:]) / 100
    pos = _posicion(e)
    # Con el precio hasta en el `umbral` de abajo del rango visto la banda es angosta; arriba, ancha.
    ancho = int(angosta_txt[1:]) / 100 if (pos is None or pos <= umbral) else int(ancha_txt[1:]) / 100
    peso = PESO
    # La pérdida máxima sube con el precio desde el `q` % del rango visto y vuelve a 100 USD cuando baja de ahí.
    pm = float(m_txt[1:]) if (pos is not None and pos >= int(q_txt[1:]) / 100) else pm_base
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
