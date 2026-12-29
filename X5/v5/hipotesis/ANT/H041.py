HIPOTESIS = {
    'id': 'H041',
    'activo': 'ANT',
    'compara_con': 'H040',
    'cambio': 'A deja de ser fijo en 1,70 USD y pasa a ser el mayor entre un piso (1,5 o 1,70 USD) y un porcentaje del precio de 1,2, 1,3, 1,4, 1,5, 1,6 o 2,0 %, o sin porcentaje (A fijo en el piso). Se recalcula cada vez que se regeneran los niveles. Ejemplo: con piso de 1,5 USD y 1,4 %, A es 1,5 USD con el precio en 100 (1,4 % da 1,40) y 1,75 USD con el precio en 125. Lo demás es la grilla de H040: 95 % de los niveles en una banda de 2,8, 3,0 o 3,2 % bajo el precio, 235 o 250 niveles, Δ de 2 o 4 días, factor_B en 1, pérdida máxima base de 2.400 USD (1.200 con el precio en el 50 % de arriba del rango visto), partidas del 2026-11-17 al 11-20 y nivel de riesgo 14. Son 672 combinaciones, una corrida cada una (la grilla es pareja, sin azar).',
    'mecanismo': 'El precio de ANT pasó de 97,8 USD el 2026-11-17 a 80,5 el 11-24 y a 155,0 el 12-18 (143,9 en la última vela). Con A fijo en 1,70 USD, eso es 2,1 % del precio en el mínimo y 1,1 % en el máximo. En H040 A de 1,68 USD no ganaba, con 1,69 ganaba a medias y con 1,70 sí, y quedó la duda de si ese piso es un valor en USD o depende del precio. Antes de formular esta hipótesis se corrió una combinación por celda (banda de 3 %, 250 niveles, pérdida máxima de 2.400 USD; valor final en USD, partidas del 11-17, 11-18, 11-19 y 11-20). Con piso de 1,70 USD y Δ de 2 días: porcentaje de 0, 1,0 y 1,2 % da de 4.776 a 4.778 USD en las partidas del 11-17, 11-18 y 11-20 y 3.429 o 3.430 en la del 11-19 (el porcentaje casi no mueve A sobre 1,70); con 1,4 % 4.765 o 4.766 y 3.432; con 1,6 % 4.602 o 4.603 y 3.421; con 2,0 % 4.279 y 3.406, y con 3,0 % 3.034 y 3.076. Con Δ de 4 días y partida del 11-20: 4.792 (0 a 1,2 %), 4.778 (1,4 %), 4.622 (1,6 %), 4.294 (2,0 %) y 3.066 (3,0 %). Subir A con el precio no ayuda: baja el valor final. Con piso de 1,5 USD y Δ de 2 días (las mismas cuatro partidas): 0 y 1,2 % dan 3.074, 3.074, 3.441 y 3.077 y 1,3 % 3.068, 3.068, 3.439 y 3.071, o sea sin ganancia; con 1,4 % 4.788, 4.788, 3.437 y 4.791; con 1,5 % 4.694, 4.694, 3.427 y 4.698; con 1,6 % 4.607, 4.607, 3.421 y 4.613; con 2,0 % 4.279, 4.279, 3.406 y 4.279. Con Δ de 4 días y partida del 11-20: 3.087 (0 %), 3.085 (1,2 %), 3.084 (1,3 %), 4.800 (1,4 %), 4.719 (1,5 %), 4.630 (1,6 %) y 4.294 (2,0 %). O sea que con piso de 1,5 USD el salto está entre 1,3 y 1,4 %. Con 1,4 % A llega a 1,69 USD con el precio en 121; con 1,3 % hace falta que pase de 130 y con 1,2 % de 141. Con cierres diarios, el precio pasó de 121 el 12-03 (122,6) y el 12-04 (125,0), bajó a 111,4 el 12-07 y volvió a pasar de 121 el 12-11 (121,4); pasó de 130 recién el 12-15 (130,7) y de 141 el 12-18 (155,0). Una lectura posible, que no se midió, es que A necesita estar en 1,69 USD o más ya en la subida de comienzos o mediados de diciembre y no recién a fines; no se miró OA por OA, y son cierres diarios, no la hora en que se regeneran los niveles. Si es así, el piso de H040 no sería un valor fijo en USD sino un valor que A tiene que tener en un tramo del camino. Es un solo camino de 32 días: con la partida del 11-19 el valor queda entre 3.064 y 3.441 USD en todas las combinaciones de esta comprobación, como en H039.',
    'comprobacion': 'El control es H040 (1,384; 4.792 USD con A fijo en 1,70 USD, Δ de 4 días y partida del 2026-11-20): la combinación con piso de 1,70 USD, porcentaje 0, banda de 3 %, 250 niveles, Δ de 4 días y partida del 11-20 tiene que dar lo mismo. Cuenta como mejora una combinación con puntaje sobre 1,384 y 12 compras al año o más. Con A de 1,5 USD y 1,4 % la comprobación de una combinación por celda dio 4.800 USD, 8 USD sobre H040, y eso no se distingue de ruido: no espero que suba mucho el puntaje. Mirar el promedio por porcentaje y por piso, la parte de las corridas con valor final sobre 4.000 USD por porcentaje con piso de 1,5 USD, el valor final y la peor caída (pesa la mitad). Si con piso de 1,5 USD esa parte es 0 % con 0, 1,2 y 1,3 % y sube desde 1,4 % en las partidas buenas, el efecto se repite con otros anchos de banda y otros N y el piso de A depende del precio; si 1,3 % también sube en alguna banda o N, el corte entre 1,3 y 1,4 % era de una celda. Si la ganadora queda en un borde (porcentaje de 1,2 o 2,0 %), la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'De 235 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [235, 250]},
        'a': {'regla': 'A es el mayor entre 1,5 o 1,70 USD y un porcentaje del precio (el porcentaje va en d)', 'inicial': 1.7, 'rango': (1.5, 6.0), 'opciones': [1.5, 1.7]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad (900 a 1.200 USD)',
                        'inicial': 2400.0, 'rango': (900.0, 2400.0)},
        'delta_h': {'regla': 'Cada 2 o 4 días', 'inicial': 48.0, 'rango': (48.0, 96.0), 'opciones': [48.0, 96.0]},
        'd': {'regla': 'Ancho de la banda, porcentaje de A sobre el precio y fecha de partida: "b30p14@2026-11-20" es una banda de 3 % bajo el precio, A de 1,4 % del precio (el mayor entre eso y 1,70 USD, recalculado cada vez que se regeneran los niveles) y sin poner niveles hasta el 2026-11-20; "p0" deja A fijo en 1,70 USD. El 95 % de los niveles va en la banda y el resto parejo; los niveles son una grilla pareja, sin azar',
              'azar': False, 'semilla': None, 'opciones': ['b28p0@2026-11-17', 'b28p0@2026-11-18', 'b28p0@2026-11-19', 'b28p0@2026-11-20', 'b28p12@2026-11-17', 'b28p12@2026-11-18', 'b28p12@2026-11-19', 'b28p12@2026-11-20', 'b28p13@2026-11-17', 'b28p13@2026-11-18', 'b28p13@2026-11-19', 'b28p13@2026-11-20', 'b28p14@2026-11-17', 'b28p14@2026-11-18', 'b28p14@2026-11-19', 'b28p14@2026-11-20', 'b28p15@2026-11-17', 'b28p15@2026-11-18', 'b28p15@2026-11-19', 'b28p15@2026-11-20', 'b28p16@2026-11-17', 'b28p16@2026-11-18', 'b28p16@2026-11-19', 'b28p16@2026-11-20', 'b28p20@2026-11-17', 'b28p20@2026-11-18', 'b28p20@2026-11-19', 'b28p20@2026-11-20', 'b30p0@2026-11-17', 'b30p0@2026-11-18', 'b30p0@2026-11-19', 'b30p0@2026-11-20', 'b30p12@2026-11-17', 'b30p12@2026-11-18', 'b30p12@2026-11-19', 'b30p12@2026-11-20', 'b30p13@2026-11-17', 'b30p13@2026-11-18', 'b30p13@2026-11-19', 'b30p13@2026-11-20', 'b30p14@2026-11-17', 'b30p14@2026-11-18', 'b30p14@2026-11-19', 'b30p14@2026-11-20', 'b30p15@2026-11-17', 'b30p15@2026-11-18', 'b30p15@2026-11-19', 'b30p15@2026-11-20', 'b30p16@2026-11-17', 'b30p16@2026-11-18', 'b30p16@2026-11-19', 'b30p16@2026-11-20', 'b30p20@2026-11-17', 'b30p20@2026-11-18', 'b30p20@2026-11-19', 'b30p20@2026-11-20', 'b32p0@2026-11-17', 'b32p0@2026-11-18', 'b32p0@2026-11-19', 'b32p0@2026-11-20', 'b32p12@2026-11-17', 'b32p12@2026-11-18', 'b32p12@2026-11-19', 'b32p12@2026-11-20', 'b32p13@2026-11-17', 'b32p13@2026-11-18', 'b32p13@2026-11-19', 'b32p13@2026-11-20', 'b32p14@2026-11-17', 'b32p14@2026-11-18', 'b32p14@2026-11-19', 'b32p14@2026-11-20', 'b32p15@2026-11-17', 'b32p15@2026-11-18', 'b32p15@2026-11-19', 'b32p15@2026-11-20', 'b32p16@2026-11-17', 'b32p16@2026-11-18', 'b32p16@2026-11-19', 'b32p16@2026-11-20', 'b32p20@2026-11-17', 'b32p20@2026-11-18', 'b32p20@2026-11-19', 'b32p20@2026-11-20']},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = 0.50
PESO = 0.95
RATIO_PM = 2


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    cuerpo, fecha = p.d.split('@')
    ancho_txt, pct_txt = cuerpo[1:].split('p')
    a = max(p.a, int(pct_txt) / 1000 * e.precio)
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en el 50 % de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - UMBRAL:
        pm = p.perdida_max / RATIO_PM
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(a=a, perdida_max=pm)
    ancho = int(ancho_txt) / 1000
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles, a=a, perdida_max=pm)
