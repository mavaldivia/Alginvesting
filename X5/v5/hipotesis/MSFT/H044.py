import pandas as pd

PARTIDAS = ['2022-09-20', '2023-06-05', '2024-01-02', '2024-07-01', '2025-01-02', '2025-07-01']
# Las dos reglas de H043 que importan: la ganadora del criterio (umbral de 65 %, no comprar desde el 76 % del rango) y la que no
# quema la partida del 2025-07-01 (umbral de 62 %, desde el 75 %). Con 3.000 USD o más el tope de OA de ese tramo es 0.
REGLAS_D = ['u65_n8_w70_q76_m6000', 'u62_n8_w70_q75_m6000']
OPCIONES_D = [r + '@' + f for r in REGLAS_D for f in PARTIDAS]

HIPOTESIS = {
    'id': 'H044',
    'activo': 'MSFT',
    'compara_con': 'H043',
    'cambio': 'A y Δ, que se fijaron en H032 (A de 38 USD) y H029 (Δ de 13 días) con otra regla de pérdida máxima, se vuelven a abrir con la regla de hoy (no comprar arriba del 75 o 76 % del rango visto): A de 38, 41, 44 o 47 USD y Δ de 10, 12, 13, 14 o 16 días, con las dos reglas que quedaron de H043 (la ganadora, umbral de 65 % de la banda y tramo desde el 76 % del rango, y la que no quema la partida del 2025-07-01, umbral de 62 % y tramo desde el 75 %), en las seis partidas de H043 (2022-09-20, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01) y 9 semillas: 12 reglas de d, 4 A y 5 Δ dan 240 combinaciones y 2.160 corridas. Ejemplo: con el rango visto entre 300 y 500 USD el 76 % es 452 USD; con el precio en 480 el tope de OA es 0 y no se abren OA nuevas, y con el precio en 400 la pérdida máxima es de 100 USD. La ganadora de H043 (A de 38 USD, Δ de 13 días) está dentro de la grilla como control. Lo demás es H043: 150 niveles al azar con el 99 % en la banda de 8 % (hasta el 65 o 62 % del rango) o de 70 % (sobre eso), factor_B de 0,5, pérdida máxima de 100 USD y nivel de riesgo 14. Los datos llegan al 2026-12-29, igual que en H043.',
    'mecanismo': 'En MSFT H043 dejó el tramo de arriba como una regla de no comprar (con 3.000 USD o más el tope de OA ahí es 0, y 4.500, 6.000 y 9.000 dan lo mismo), con 10,762 la ganadora (65 % y 76 %) y las seis partidas positivas con la de 62 %. A de 38 USD y Δ de 13 días vienen de H032 y H029, cuando la pérdida máxima era fija y la banda también: no se miraron con la regla nueva y el Δ ya había mostrado que su óptimo depende de la fecha de partida (H030). Comprobación antes de formular (2 semillas; valor final y peor caída, en miles de USD y %): con la regla de 65 % y 76 %, partida del 2022-09-20 y A de 38 USD, Δ de 10, 13 y 16 días da 31,3 y 37 %, 39,0 a 41,5 y 28 a 29 %, y 28,9 y 45 %; con A de 44 USD, 27,6 y 44 %, 36,8 y 29 % y 35,0 y 39 %; con A de 32 USD y Δ de 13 días 29,2 y 34 %. En la partida del 2025-07-01 con esa regla Δ de 13 días queda en 1,7 a 1,9 mil USD con caída de 62 a 66 % con cualquier A de 32 a 44 USD, y Δ de 10 y de 16 días la sube a 10,5 a 11,6 mil (58 a 62 %) y a 7,8 a 10,0 mil (48 a 53 %); con la regla de 62 % y 75 % esa partida da 8,1 a 9,5 mil con Δ de 13 días y 6,9 a 9,6 mil con 10 y 16. O sea que el hundimiento de la partida del 2025-07-01 con 65 % viene de la fase del reloj con Δ de 13 días (el mismo hallazgo de H030 en otra regla) y no de la regla, y que A de 44 USD con Δ de 16 días le sigue de cerca a la ganadora en 2022. Son dos semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es la ganadora de H043 dentro de la grilla (65 % y 76 %, A de 38 USD, Δ de 13 días, partida del 2022-09-20: 10,762 con 10 semillas y los datos hasta el 2026-12-29). Cuenta como mejora una combinación con puntaje sobre 10,762 y 12 compras al año o más. Como el criterio premia la mejor combinación y esa es de la partida de 2022, mirar por partida: promedio por semilla por A (38, 41, 44 y 47 USD) y por Δ (10, 12, 13, 14 y 16 días), el mínimo entre partidas de cada celda, las cuentas hundidas (valor final bajo 3.000 USD) y la peor caída de las seis partidas, contra el control. Si un Δ distinto de 13 días saca la partida del 2025-07-01 de las cuentas hundidas con la regla de 65 % sin bajar la de 2022, la regla de 65 % deja de necesitar la de 62 %; si la ganadora queda en un borde de A (38 o 47 USD) o de Δ (10 o 16 días) la siguiente lo pasa. Un solo camino de precios: la mejora en la partida de 2022 con A de 44 y Δ de 16 días no se distingue de la de 13 días sin más semillas.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 150 niveles libres, más las OA abiertas', 'inicial': 150, 'rango': (2, 250)},
        'a': {'regla': 'A de 38, 41, 44 o 47 USD', 'inicial': 38.0, 'rango': (38.0, 47.0), 'opciones': [38.0, 41.0, 44.0, 47.0]},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 100 USD (el piso de la ficha); con el precio en el tramo de arriba del rango visto sube a 6.000 USD (el tramo va en d)', 'inicial': 100.0, 'rango': (100.0, 6000.0)},
        'delta_h': {'regla': 'Cada 10, 12, 13, 14 o 16 días', 'inicial': 312.0, 'rango': (240.0, 384.0), 'opciones': [240.0, 288.0, 312.0, 336.0, 384.0]},
        'd': {'regla': 'Umbral, banda angosta, banda ancha, tramo de arriba con su pérdida máxima y fecha de partida: "u62_n8_w70_q75_m6000@2024-07-01" es banda de 8 % bajo el precio mientras el precio esté hasta en el 62 % de abajo del rango visto y de 70 % si está más arriba, con pérdida máxima de 6.000 USD cuando el precio está desde el 75 % del rango visto (100 USD en el resto; "m100" es 100 USD siempre), sin poner niveles hasta el 2024-07-01. El 99 % de los niveles va en la banda y el resto parejo; los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 9, 'opciones': OPCIONES_D},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


PESO = 0.99
PM_BASE = 100.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    regla, fecha = p.d.split('@')
    umbral_txt, angosta_txt, ancha_txt, q_txt, m_txt = regla.split('_')
    umbral = int(umbral_txt[1:]) / 100
    pos = _posicion(e)
    # Con el precio hasta en el `umbral` de abajo del rango visto la banda es angosta; arriba, ancha.
    ancho = int(angosta_txt[1:]) / 100 if (pos is None or pos <= umbral) else int(ancha_txt[1:]) / 100
    peso = PESO
    # La pérdida máxima sube con el precio desde el `q` % del rango visto y vuelve a 100 USD cuando baja de ahí.
    pm = float(m_txt[1:]) if (pos is not None and pos >= int(q_txt[1:]) / 100) else PM_BASE
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles, perdida_max=pm)
