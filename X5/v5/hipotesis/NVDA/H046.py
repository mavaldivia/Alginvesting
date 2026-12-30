import pandas as pd

PARTIDAS = ['2022-01-24', '2023-09-01', '2024-01-02', '2024-07-01', '2025-01-02', '2025-07-01']
ANCHOS = [15, 20, 25, 30, 40]

HIPOTESIS = {
    'id': 'H046',
    'activo': 'NVDA',
    'compara_con': 'H045',
    'cambio': 'El ancho de la banda de niveles pasa de 100 % bajo el precio (H045) a una banda intermedia de 15, 20, 25, 30 o 40 % bajo el precio, con el 99 % de los niveles en ella, cruzada con Δ de 7, 14 o 21 días y A de 6 o 7,5 USD, en las seis partidas de H045 (2022-01-24, 2023-09-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Ejemplo: con el precio en 120 USD, la banda de 30 % va de 84 a 120 USD y la de 100 % de 0 a 120 USD (en la práctica, desde el mínimo visto). Son 180 combinaciones con 12 semillas: 2.160 corridas. Lo demás es H045: 250 niveles al azar, factor_B de 0,7, pérdida máxima de 65 USD (40 USD en el 40 % de arriba del rango visto), espera de 35 % del rango visto y nivel de riesgo 14. Los datos llegan al 2026-12-29, igual que en H045.',
    'mecanismo': 'En NVDA la banda de 6 % de H034 (35.828 USD, caída de 48,6 %) se hunde en las partidas tardías, y la banda de 100 % de H045 las deja a salvo pero con poco valor (0,850; 10.739 USD, caída de 23,2 %). Entre 6 y 50 % no se ha probado nada con la forma de hoy: H038 dejó la banda de 50 % como el borde angosto de lo probado y su ganadora quedó ahí. Antes de formular se descartaron dos palancas con 3 semillas, A en 6 USD, Δ de 2 días y la banda de 6 % con 80 % de los niveles en las partidas del 2022-01-24, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01: bajar el nivel de riesgo de 14 a 8, 4 y 0 no saca las partidas tardías (de 2024-01-02 en adelante, caídas de 60 a 89 % y valores de 550 a 29.000 USD), y abrir la banda a 100 % cuando la cuenta cae 10, 20 o 30 % bajo su máximo no cambia nada (mismos valores que sin el cambio: 624 y 1.004 USD en 2024-07-01 y 2025-01-02). La comprobación de bandas intermedias (A de 7,5 USD, 3 semillas; valor final promedio en USD y peor caída promedio por partida del 2022-01-24, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01, con Δ de 14 días): banda de 100 % (H045) 11.393 y 24 %, 9.260 y 26 %, 7.918 y 31 %, 7.622 y 34 %, 5.676 y 34 %; banda de 30 % 23.147 y 30 %, 18.278 y 56 %, 14.404 y 62 %, 12.725 y 70 %, 7.796 y 52 %; banda de 20 % 28.818 y 35 %, 21.707 y 65 %, 13.520 y 69 %, 6.603 y 73 %, 8.213 y 67 %; banda de 10 % 32.469 y 58 %, 27.321 y 68 %, 1.129 y 63 %, 2.267 y 46 %, 14.943 y 55 %. Con Δ de 3 días la banda de 30 % baja a 17.092 USD en 2022. O sea que entre 20 y 30 % las seis partidas quedan positivas con el doble o el triple del valor de H045 y una caída de 30 a 70 %, y con 10 % ya se hunden dos partidas tardías; la banda de 100 % se queda corta en valor. Son tres semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'La referencia es H045 (0,850; 10.739 USD; caída de 23,2 %), corrida con los mismos datos hasta el 2026-12-29, y H034 (3,324) para ser la mejor, aunque H034 corrió con datos hasta el 12-22. Cuenta como mejora una combinación con puntaje sobre 0,850 y 12 compras al año o más; para pasar a ser la mejor, sobre 3,324. Como el criterio premia la mejor combinación y esa suele ser de la partida de 2022, mirar por partida: promedio por semilla por ancho de banda (15, 20, 25, 30 y 40 %), por Δ (7, 14 y 21 días) y por A (6 y 7,5 USD), el mínimo entre partidas de cada celda, las cuentas hundidas (valor final bajo 3.000 USD), la peor caída de las cuatro partidas desde el 2024-01-02 y el promedio de las tres desde el 2024-07-01 (H045: 0,10 a 0,40 por partida). Si la ganadora queda en un borde (15 o 40 % de banda, Δ de 7 o 21 días, A de 6 USD) la siguiente lo pasa; si las partidas tardías vuelven a hundirse con las bandas de 15 y 20 %, el óptimo robusto queda entre 25 y 40 % y se afina ahí.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 6 o 7,5 USD', 'inicial': 7.5, 'rango': (6.0, 7.5), 'opciones': [6.0, 7.5]},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD; en el 40 % de arriba del rango visto pasa a 40 USD', 'inicial': 65.0, 'rango': (40.0, 65.0)},
        'delta_h': {'regla': 'Cada 7, 14 o 21 días', 'inicial': 336.0, 'rango': (168.0, 504.0), 'opciones': [168.0, 336.0, 504.0]},
        'd': {'regla': 'Ancho de la banda y fecha de partida: "b15@2024-07-01" es banda de 15 % bajo el precio con el 99 % de los niveles en ella y el resto parejo, '
                       'sin poner niveles hasta el 2024-07-01, además de la espera de 35 % del rango visto. Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 12,
              'opciones': ['b%d@%s' % (b, f) for b in ANCHOS for f in PARTIDAS]},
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
    ancho_txt, fecha = p.d.split('@')
    ancho = int(ancho_txt[1:]) / 100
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
