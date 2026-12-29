import pandas as pd

HIPOTESIS = {
    'id': 'H043',
    'activo': 'NVDA',
    'compara_con': 'H042',
    'cambio': 'Con la banda de 100 % bajo el precio de H041 (99 % de los niveles en ella y el resto parejo), 250 niveles y factor_B de 0,7, se cruza el reloj de los niveles (Δ de 2, 4, 7 o 14 días) con A de 6, 7,5 o 9 USD, en las seis partidas de H041 (2022-01-24, 2023-09-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 72 combinaciones con 10 semillas (720 corridas). Lo demás es lo de H041: espera de 35 % del rango visto, pérdida máxima de 65 USD (40 USD en la zona de 30 % de arriba del rango visto) y nivel de riesgo 14.',
    'mecanismo': 'En H041 y H040 la banda de 100 % sacó las partidas tardías de negativo a 0,1 o 0,3 con Δ de 2 días y A de 6 a 12 USD, y en H039 Δ de 7 días con 50 niveles dejó el valor final más alto en dos partidas y más bajo en una, sin efecto parejo. Todavía no se probó el Δ largo con 250 niveles y esta banda. Antes de formular esta hipótesis se miró con dos semillas (valor final en USD y peor caída, primero la semilla 0 y después la 3) en las partidas del 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01 con A de 9 USD. Con Δ de 2 días: 6.766 y 23 % (5.078 y 15 %), 5.338 y 24 % (3.976 y 15 %), 5.166 y 36 % (4.215 y 20 %) y 4.535 y 22 % (3.968 y 13 %). Con Δ de 7 días: 7.259 y 22 % (5.221 y 17 %), 6.044 y 25 % (4.647 y 19 %), 5.802 y 27 % (4.527 y 17 %) y 4.407 y 34 % (3.627 y 24 %). Con Δ de 14 días: 7.153 y 22 % (5.356 y 16 %), 5.988 y 29 % (4.946 y 18 %), 6.041 y 34 % (4.651 y 21 %) y 4.286 y 35 % (3.670 y 22 %). Con Δ de 28 días: 6.787 y 25 % (5.936 y 18 %), 5.324 y 32 % (4.224 y 23 %), 5.502 y 33 % (4.775 y 23 %) y 3.616 y 43 % (3.220 y 29 %). Con A de 7,5 USD y Δ de 14 días: 7.489 y 21 % (5.270 y 16 %), 6.546 y 27 % (5.055 y 16 %), 6.368 y 25 % (5.217 y 19 %) y 4.619 y 32 % (3.632 y 22 %); con A de 6 USD y Δ de 14 días: 6.957 y 23 % (4.924 y 18 %), 6.455 y 23 % (5.004 y 16 %), 6.204 y 24 % (5.128 y 13 %) y 4.443 y 34 % (3.490 y 25 %). No ayudó cambiar factor_B (con 1 y con 0,3 el valor final queda igual o más bajo que con 0,7), subir A a 14 o 20 USD (baja el valor final y sube la caída hasta 48 %) ni bajar el nivel de riesgo a 7 o 3 (da casi los mismos números que con 14). Con dos semillas cada número es un indicio y no una medida. Lo que se ve es que con Δ de 7 y 14 días el valor final de las partidas tardías sube de 5 a 20 % sobre Δ de 2 días con A de 9 USD, la caída casi no cambia hasta 14 días y con 28 días sube a 43 %; y que A de 7,5 USD con Δ de 14 días queda arriba de 6 y de 9 USD. Todos son valores finales sobre los 3.000 USD de capital y con caída de 13 a 43 %, o sea que el puntaje, que castiga la caída, seguirá bajo el de H034 de 2022. No se miró OA por OA.',
    'comprobacion': 'El control es H041 (0,740 con 250 niveles, A de 9 USD y Δ de 2 días; por partida 0,61, 0,53, 0,44, 0,31, 0,05 y 0,14 en promedio de niveles y A) y la mejor de NVDA, H034 (3,324, vale con la partida del 2022-01-24 y precio de 22,9 USD). Cuenta como mejora una combinación con puntaje sobre 3,324 y 12 compras al año o más; lo más probable es que ninguna pase, así que lo que se mira es el promedio de las tres partidas desde el 2024-07-01 (0,16 en H041, 0,22 en H040). Mirar el promedio por Δ (2, 4, 7 y 14 días), por A (6, 7,5 y 9 USD) y por partida, el mínimo entre partidas de cada combinación, las corridas quemadas, el valor final y la peor caída (pesa la mitad). Si el promedio de las tres partidas tardías sube sobre 0,3 con Δ de 7 o 14 días, el reloj largo sirve para NVDA aunque no pase a H034; si queda igual, el reloj no es lo que limita las partidas tardías. Si la ganadora queda en un borde (Δ de 2 o 14 días, A de 6 o 9 USD), la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 6, 7,5 o 9 USD', 'inicial': 9.0, 'rango': (6.0, 9.0), 'opciones': [6.0, 7.5, 9.0]},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD; baja a 40 USD en la zona de 30 % de arriba del rango visto',
                        'inicial': 65.0, 'rango': (40.0, 65.0)},
        'delta_h': {'regla': 'Cada 2, 4, 7 o 14 días', 'inicial': 48.0, 'rango': (48.0, 336.0), 'opciones': [48.0, 96.0, 168.0, 336.0]},
        'd': {'regla': 'Fecha de partida: "sin@2024-07-01" es sin poner niveles hasta el 2024-07-01, además de la espera de 35 % del rango visto. '
                       'Los niveles son al azar, con el 99 % en la banda de 100 % bajo el precio y el 1 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['sin@2022-01-24', 'sin@2023-09-01', 'sin@2024-01-02', 'sin@2024-07-01', 'sin@2025-01-02', 'sin@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO = 0.99
ANCHO = 1.0
ZONA = 0.30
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
    fecha = p.d.split('@')[1]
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
