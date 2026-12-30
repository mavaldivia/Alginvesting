import pandas as pd

PARTIDAS = ['2022-05-23', '2023-06-05', '2024-01-02']
# h: pérdida máxima mientras la cuenta esté bajo el umbral; l: pérdida máxima desde el umbral; u: umbral en USD de cuenta (la regla de H046).
# 'h66_l50_u4000' es la ganadora de H046 y H047; cambian h y l en pares, y A (A viene de la combinación, no de d).
REGLAS = ['h%d_l%d_u4000' % (h, l) for h, l in ((62, 48), (66, 50), (70, 53), (74, 56))]

HIPOTESIS = {
    'id': 'H048',
    'activo': 'GOOGL',
    'compara_con': 'H047',
    'cambio': 'El nivel de riesgo sube de 24 a 75 (el cupo de OA pasa de 1,34 a 3,125 veces la cuenta dividida por la pérdida máxima), cruzado con cuatro pares de pérdida máxima por valor de cuenta (62 y 48, 66 y 50, 70 y 53, 74 y 56 USD, con la cuenta bajo y sobre 4.000 USD), A de 20,5, 21 o 21,5 USD y tres partidas (2022-05-23, 2023-06-05 y 2024-01-02). Ejemplo: con 3.000 USD de cuenta y pérdida máxima de 66 USD, el cupo es floor(1,34 × 3.000 / 66) = 60 OA con nivel 24 y floor(3,125 × 3.000 / 66) = 142 OA con nivel 75; con una cuenta de 10.000 USD y 50 USD de pérdida máxima, 268 y 625 OA. Son 36 combinaciones con 56 semillas, 2.016 corridas. Lo demás es H047: 250 niveles al azar en la banda de 15 % bajo el precio (99 % de ellos, el resto parejo, corrida 6 % con el precio sobre el 85 % del rango visto), factor_B de 1 y Δ de 3 días.',
    'mecanismo': 'En GOOGL H047 (10,222; 50.162 USD, caída de 46,7 %) dejó A, factor_B y Δ en un máximo: A de 20,0, 20,5, 21,0 y 21,5 USD da 10,07, 10,07, 10,21 y 10,10 de puntaje en la partida de 2022, y las 4 reglas de pérdida máxima dan de 10,05 a 10,17. Con 6 semillas, factor_B de 0,85 o 0,7 con el precio abajo de la posición de 30 o 50 % no cambia nada (51.003 USD y 49 %, como el control) y solo con el precio arriba da 33.674 a 37.542 USD; Δ de 48, 96, 120 y 168 horas da 46.358, 45.234, 47.271 y 43.874 USD contra 50.827 con 72; partidas semanales de 2022 dan 51.500 USD con 48,4 % de caída como máximo (16 fechas) contra 50.827 de la del 2022-05-23, así que la partida ya está en su fase. El nivel de riesgo, en cambio, no se había movido desde H046: con pérdida máxima de 66 y 50 USD (la de H047), 10 semillas y partida del 2022-05-23, nivel 24 da 51.346 USD y 48 % de caída (6 semillas), 50 da 52.297 USD y 45 %, 60 da 52.718 y 45 % y 75 da 53.837 y 41 %; con 74 y 56 USD, 75 da 53.219 USD y 42 %, y con 82 y 62 USD, 51.408 y 45 %; en puntaje de la ficha (0,65 por valor final sobre 3.000 USD menos 1,11 por la peor caída) son 10,5 con nivel 24, 10,75 con 50 y 11,13 con 75. El costo está en las partidas tardías: en la del 2023-06-05 con nivel 75 y 66 y 50 USD hay 7 cuentas hundidas de 10 (16.160 USD), con 74 y 56 USD 4 de 10, y la regla de pérdida máxima alta (82 y 62 USD) la salva con nivel 50 (47.803 USD, ninguna hundida); en la del 2024-01-02 da 41.114 USD con 59 % de caída en todos los niveles sin hundidas. Por eso se cruza con pares de pérdida máxima de 62 a 74 USD y se miran las tres partidas. Son 6 a 10 semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es la ganadora de H047 (A de 21 USD, h de 70 y l de 50 USD, partida del 2022-05-23: 10,222) con nivel 24, que no cabe en esta grilla (el nivel es de la hipótesis entera); la comparación es con el puntaje de 10,222 y con la medida previa de nivel 24 de 10,5 a 10,6 con 6 semillas. Cuenta como mejora una combinación con puntaje sobre 10,222 y 12 compras al año o más; la mejora esperada de la medida previa es de 0,3 a 0,9. Mirar el promedio por par de pérdida máxima, por A y por partida, el valor final, la peor caída, las cuentas quemadas y el máximo de OA a la vez; con nivel 75 una combinación con cuentas quemadas en la partida de 2022 no cuenta como mejor, y si la ganadora quema en alguna de sus 56 semillas, la siguiente baja el nivel. Si la ganadora queda en el par de 74 y 56 USD o en 62 y 48 USD, la siguiente pasa ese borde. Con 56 semillas el error del promedio es de unos 0,06 de puntaje, así que una diferencia de menos de 0,15 es parte de la meseta.',
    'nivel_riesgo': 75,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 20,5, 21,0 o 21,5 USD', 'inicial': 21.0, 'rango': (20.5, 21.5), 'opciones': [20.5, 21.0, 21.5]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de h USD con la cuenta bajo el umbral y de l USD desde ahí, según d (62 a 74 USD y 48 a 56 USD)', 'inicial': 62.0, 'rango': (40.0, 80.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': ('Pérdida máxima por valor de cuenta y fecha de partida: "b15_w99_q85_s6_h66_l50_u4000@2024-01-02" es banda de 15 % bajo el precio con 99 % de los niveles '
                       'en ella y el resto parejo; cuando el precio está desde el 85 % del rango visto la banda se corre 6 % del precio hacia abajo; '
                       'la pérdida máxima es de 66 USD mientras la cuenta esté bajo 4.000 USD y de 50 USD desde ahí; no se ponen niveles hasta el 2024-01-02. '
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
