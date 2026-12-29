import pandas as pd

HIPOTESIS = {
    'id': 'H045',
    'activo': 'NVDA',
    'compara_con': 'H044',
    'cambio': 'La pérdida máxima de 40 USD (el piso de la ficha), que en H042 a H044 vale solo con el precio en el 30 % de arriba del rango visto, pasa a valer en el 30, 40, 50, 60, 80 o 100 % de arriba; fuera de la zona sigue en 65 USD. Ejemplo: con el rango visto entre 100 y 200 USD y la zona en 50 %, la pérdida máxima es de 40 USD con el precio desde 150 USD y de 65 USD bajo eso; con 100 % es de 40 USD siempre. El control es 65 USD siempre. Son 7 combinaciones de zona, con A de 7,5 o 9 USD, en las seis partidas de H044 (2022-01-24, 2023-09-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01) y 10 semillas: 840 corridas. Lo demás es H044: 250 niveles al azar con el 99 % en la banda de 100 % bajo el precio, Δ de 14 días, factor_B de 0,7 y nivel de riesgo 14.',
    'mecanismo': 'En NVDA la pérdida máxima de 40 USD arriba ya era parte de la regla de H042 a H044 y no se sabía si sube o baja con el precio arriba; se miró la partida del 2025-01-02 OA por OA (A de 9 USD, Δ de 14 días, 65 USD, semilla 0): 671 compras, 36 cierres por pérdida máxima (-1.612 USD) y 605 por trailing stop (+6.582 USD), valor final de 7.028 USD y peor caída de 50 %. Con el mínimo y el máximo de las velas H1 hasta cada hora (10,8 y 152,7 USD al partir, con el precio en 137,5), 350 compras son de entre el 80 y el 90 % del rango (15 cortes, +2.590 USD de resultado) y 121 de sobre el 90 % (15 cortes, +577 USD). La cuenta pasa de 2.959 USD en enero a 3.626 en febrero, 2.938 en marzo y 2.932 en abril, con 49, 50, 62 y 53 OA abiertas y el tope de OA en 71, 68, 41 y 30; el precio de cierre del mes va de 119 USD en enero a 108 en marzo y abril. Con 40 USD arriba el tope de OA es más alto con el precio arriba (con la cuenta en 3.000 USD, de 74 OA contra 45 con 65 USD, 29 con 100 y 14 con 200). Comprobación de dos semillas antes de formular (zona de 30 % de arriba, A de 9 USD; valor final promedio en USD de las partidas del 2022-01-24, 2025-01-02 y 2025-07-01, y peor caída de las dos últimas): con 40 USD arriba 11.501, 7.288 y 5.085 (34 y 36 %); con 65 USD 10.792, 6.609 y 4.276 (35 y 46 %); con 100 USD 10.718, 6.361 y 4.455 (36 y 45 %); con 200 USD 8.967, 5.838 y 4.818 (39 y 39 %); con 400 USD 7.915, 5.620 y 4.398 (30 y 24 %). O sea que subir la pérdida máxima de arriba baja el valor final en las tres partidas y solo con 400 USD baja la caída de la partida del 2025-07-01, y que 40 USD, el piso de la ficha, queda como el mejor. Con dos semillas es un indicio y no una medida. Una lectura posible, no medida, es que en NVDA más OA arriba rinden porque los trailing stops de las compras sobre el 80 % del rango ganan más de lo que cortan las pérdidas. Como 40 USD es el piso, la dirección que queda por probar es ensanchar la zona: en la misma comprobación la zona de 50, 60 y 80 % da 5.460, 5.443 y 5.443 USD con la partida del 2025-07-01 (contra 5.085 con 30 %) y entre 11.220 y 11.449 con la partida de 2022; 50 a 80 % es casi lo mismo y 100 % cambia solo la partida de 2022.',
    'comprobacion': 'El control es H044 (0,818; su regla es una de las combinaciones de esta hipótesis, zona de 30 % con 40 USD) y la mejor, H034 (3,324). Cuenta como mejora una combinación con puntaje sobre 0,818 y 12 compras al año o más. Mirar por zona y por A el promedio por semilla y la peor caída por partida (hoy de 15 a 36 % en las tardías), y las cuentas quemadas. Si la zona de 50 a 100 % da lo mismo que la de 30 %, la zona no importa y 40 USD vale lo mismo en todo el rango visto; si baja, 40 USD sirve solo con el precio arriba. Con 65 USD siempre se mide lo que aporta el piso de 40 USD.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 7,5 o 9 USD', 'inicial': 9.0, 'rango': (7.5, 9.0), 'opciones': [7.5, 9.0]},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD; en la zona de arriba del rango visto pasa a 40 USD (la zona va en d)', 'inicial': 65.0, 'rango': (40.0, 65.0)},
        'delta_h': {'regla': 'Siempre cada 14 días', 'inicial': 336.0, 'rango': (336.0, 336.0)},
        'd': {'regla': 'Zona de arriba con su pérdida máxima y fecha de partida: "z50_m40@2024-07-01" es pérdida máxima de 40 USD mientras el precio esté en el 50 % de arriba del rango visto (65 USD en el resto; "z30_m40" es la regla de H044 y "z30_m65" es 65 USD siempre; "z100_m40" es 40 USD siempre), sin poner niveles hasta el 2024-07-01, además de la espera de 35 % del rango visto. Los niveles son al azar, con el 99 % en la banda de 100 % bajo el precio y el 1 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['z30_m65@2022-01-24', 'z30_m65@2023-09-01', 'z30_m65@2024-01-02', 'z30_m65@2024-07-01', 'z30_m65@2025-01-02', 'z30_m65@2025-07-01', 'z30_m40@2022-01-24', 'z30_m40@2023-09-01', 'z30_m40@2024-01-02', 'z30_m40@2024-07-01', 'z30_m40@2025-01-02', 'z30_m40@2025-07-01', 'z40_m40@2022-01-24', 'z40_m40@2023-09-01', 'z40_m40@2024-01-02', 'z40_m40@2024-07-01', 'z40_m40@2025-01-02', 'z40_m40@2025-07-01', 'z50_m40@2022-01-24', 'z50_m40@2023-09-01', 'z50_m40@2024-01-02', 'z50_m40@2024-07-01', 'z50_m40@2025-01-02', 'z50_m40@2025-07-01', 'z60_m40@2022-01-24', 'z60_m40@2023-09-01', 'z60_m40@2024-01-02', 'z60_m40@2024-07-01', 'z60_m40@2025-01-02', 'z60_m40@2025-07-01', 'z80_m40@2022-01-24', 'z80_m40@2023-09-01', 'z80_m40@2024-01-02', 'z80_m40@2024-07-01', 'z80_m40@2025-01-02', 'z80_m40@2025-07-01', 'z100_m40@2022-01-24', 'z100_m40@2023-09-01', 'z100_m40@2024-01-02', 'z100_m40@2024-07-01', 'z100_m40@2025-01-02', 'z100_m40@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO = 0.99
ANCHO = 1.0
ESPERA = 0.35


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    regla, fecha = p.d.split('@')
    zona_txt, m_txt = regla.split('_')
    zona = int(zona_txt[1:]) / 100
    pm = float(m_txt[1:]) if (pos is not None and pos >= 1.0 - zona) else p.perdida_max
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or e.ts < pd.Timestamp(fecha) or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
