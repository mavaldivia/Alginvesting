import pandas as pd

PARTIDAS = ['2022-01-24', '2023-09-01', '2024-01-02', '2024-07-01', '2025-01-02', '2025-07-01']
# b: ancho de la banda (% bajo el precio) con pocas OA; h: ancho con m OA abiertas o más. 'b15_h15_m0' y 'b25_h25_m0' son los
# controles: la banda de H046 sin ensanchar.
REGLAS = ['b%d_h%d_m0' % (b, b) for b in (15, 20, 25)] + ['b%d_h%d_m%d' % (b, h, m) for b in (15, 20, 25) for h in (30, 35, 40) for m in (40, 60, 90, 130)]

HIPOTESIS = {
    'id': 'H047',
    'activo': 'NVDA',
    'compara_con': 'H046',
    'cambio': 'El ancho de la banda de niveles deja de ser fijo (H046): es angosto (15, 20 o 25 % bajo el precio) mientras hay pocas OA abiertas y se ensancha a 30, 35 o 40 % bajo el precio cuando hay 40, 60, 90 o 130 OA abiertas o más, y vuelve a angosto cuando bajan de ese número. Ejemplo: con el precio en 150 USD, una banda de 20 % va de 120 a 150 USD; con 60 OA abiertas y ensanche a 30 % pasa a 105 a 150 USD, y con 30 OA sigue en 120 a 150 USD. Son 36 reglas (3 anchos angostos, 3 anchos de ensanche y 4 mínimos de OA) más 3 controles sin ensanche (bandas fijas de 15, 20 y 25 %, que son las de H046), en las seis partidas de H046 (2022-01-24, 2023-09-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01) y 9 semillas: 234 combinaciones y 2.106 corridas. Lo demás es la ganadora de H046: A en 7,5 USD, Δ de 14 días, 99 % de los niveles en la banda y el resto parejo, 250 niveles al azar, factor_B de 0,7, pérdida máxima de 65 USD (40 USD en el 40 % de arriba del rango visto), espera de 35 % del rango visto y nivel de riesgo 14. Los datos llegan al 2026-12-29, igual que en H046.',
    'mecanismo': 'En NVDA la banda angosta de 15 % da lo mejor de la partida de 2022 pero se hunde en las tardías, y la ancha de 25 % no se hunde pero rinde menos en 2022. En H046 la ganadora (banda de 15 %, A en 7,5 USD, Δ de 14 días, partida del 2022-01-24) dio 2,790 contra 3,324 de H034, con la banda de 15 % cayendo a -0,299 en la partida del 2024-07-01 y a -0,569 en la del 2025-01-02. Antes de formular se midió con 3 semillas por celda (A en 7,5 USD, Δ de 14 días, valor final promedio en USD y peor caída promedio, por partida del 2022-01-24, 2023-09-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01): banda de 15 % fija 30.761 y 47 %, 27.848 y 61 %, 24.384 y 70 %, 5.916 y 75 %, 1.023 y 78 % (cuenta quemada) y 11.239 y 61 %; banda de 20 % fija 28.818 y 35 %, 24.326 y 53 %, 21.707 y 66 %, 13.520 y 69 %, 6.603 y 73 % y 8.212 y 67 %; banda de 25 % fija 26.117 y 33 %, 23.150 y 45 %, 19.760 y 62 %, 14.162 y 66 %, 9.720 y 75 % y 7.863 y 57 %. Con banda de 20 %, ensanche a 30 % y 60 OA: 26.587 y 32 %, 24.133 y 51 %, 22.418 y 66 %, 15.623 y 69 %, 14.079 y 69 % y 11.288 y 47 %; con 90 OA y ensanche a 35 %: 26.863, 20.319, 23.931, 17.572, 6.603 y 12.407 USD; con banda de 15 %, ensanche a 30 % y 90 OA: 28.493, 22.265, 24.778, 6.714, 8.718 y 14.375 USD. O sea que el ensanche con 60 a 90 OA sube las partidas del 2024-07-01 (de 13.520 a 15.600 a 17.600 USD) y del 2025-07-01 (de 8.212 a 11.300 a 12.400) sobre la banda fija de 20 %, sin bajar mucho 2022. Con 5 a 20 OA el ensanche cuesta 2022 (22.400 a 24.600 USD con banda de 20 %) y con 130 OA o más casi no hace nada (queda casi igual a la banda fija, porque rara vez hay tantas OA a la vez). El corrimiento de la banda hacia abajo con el precio arriba, que funcionó en GOOGL, no sirve aquí: con el rango visto desde 11 USD el precio de NVDA está casi siempre en el 85 % de arriba, y con banda de 15 % da 1.019 USD en 2024-07-01 y 1.023 en 2025-01-02 con 95 % y 5 % de corrimiento. Tampoco sirve subir A: con banda de 25 % y A en 16 USD la partida de 2022 llega a 31.269 USD pero las dos de 2025 caen a 891 y 1.414 USD, y con A de 20 o 25 USD la cuenta se quema en las tardías. Con 2025-01-02 hay una semilla que quema la cuenta con casi todas las reglas (los promedios de 6.603 y 1.023 USD salen de ahí). Son tres semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'Los controles son las bandas fijas de 15, 20 y 25 % (m0), que son las de H046 con los datos de hoy; la de 15 % es la ganadora de H046 (2,790). Cuenta como mejora una combinación con puntaje sobre 3,324 (H034) y 12 compras al año o más. Como el criterio premia la mejor combinación y esa es la de la partida de 2022, mirar también por partida: promedio por semilla por mínimo de OA (40, 60, 90 y 130), por ancho angosto (15, 20 y 25 %) y por ensanche (30, 35 y 40 %), las cuentas hundidas (valor final bajo 3.000 USD) y el mínimo entre partidas de cada celda, contra los tres controles. Si el ensanche sube las partidas tardías sin bajar la de 2022 a menos de 25.000 USD, la regla queda; si la ganadora está en un borde (40 o 130 OA, 15 o 25 %, 30 o 40 %) la siguiente lo pasa, y si con 130 OA da lo mismo que el control, el máximo de OA a la vez no llega a ese número y no se ensancha nunca. Si ninguna regla supera el promedio del control de 20 % en las dos partidas de 2025, el problema de las partidas tardías de NVDA no viene de dónde caen los niveles y el siguiente paso mira otra decisión (A según el precio de la partida o el tope de OA).',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 7,5 USD', 'inicial': 7.5, 'rango': (7.5, 7.5)},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD; en el 40 % de arriba del rango visto pasa a 40 USD', 'inicial': 65.0, 'rango': (40.0, 65.0)},
        'delta_h': {'regla': 'Cada 14 días', 'inicial': 336.0, 'rango': (336.0, 336.0)},
        'd': {'regla': 'Ancho de la banda, ensanche y fecha de partida: "b20_h30_m60@2024-07-01" es banda de 20 % bajo el precio con el 99 % de los niveles en ella y el resto parejo, '
                       'que pasa a 30 % bajo el precio cuando hay 60 OA abiertas o más, sin poner niveles hasta el 2024-07-01, además de la espera de 35 % del rango visto. "m0" no ensancha. Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 9,
              'opciones': ['%s@%s' % (r, f) for r in REGLAS for f in PARTIDAS]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO = 0.99
ZONA = 0.40
PM_ZONA = 40.0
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
    pm = PM_ZONA if (pos is not None and pos >= 1.0 - ZONA) else p.perdida_max
    regla, fecha = p.d.split('@')
    ancho_txt, alto_txt, m_txt = regla.split('_')
    # Con m OA abiertas o más la banda se ensancha hacia abajo: los niveles nuevos quedan más lejos del precio.
    ancho = int((alto_txt if e.n_oa >= int(m_txt[1:]) else ancho_txt)[1:]) / 100
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or e.ts < pd.Timestamp(fecha) or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
