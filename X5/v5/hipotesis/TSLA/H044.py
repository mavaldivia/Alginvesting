import pandas as pd

HIPOTESIS = {
    'id': 'H044',
    'activo': 'TSLA',
    'compara_con': 'H043',
    'cambio': 'La pérdida máxima de dentro de la mitad de abajo del rango visto pasa de 85 USD a 80, 85, 90, 100, 110 y 120 USD, y la de fuera de esa mitad de 150 USD a 135 o 150 USD, con la forma de H043 (umbral de 75 %, tramo de abajo de 50 % y de arriba de 75 %) en las seis partidas de H043 (2022-11-08, 2023-06-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 72 combinaciones con 10 semillas (720 corridas). Lo demás es lo de H043: 250 niveles al azar, A de 27,5 USD, factor_B en 1, Δ de 24 horas, techo del tramo de al menos 0,80 veces la media de 200 velas y nivel de riesgo 14.',
    'mecanismo': 'En H043 la pérdida máxima de dentro y de fuera de la mitad de abajo del rango visto quedó fija en 85 y 150 USD, y lo que falta según su lección es moverlas. Antes de formular esta hipótesis se miró con dos semillas (la 0 y la 3; valor final en USD y peor caída, umbral de 75 %, tramo de abajo de 50 % y de arriba de 75 %) en las partidas del 2022-11-08, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01. Con 85 USD dentro y 150 fuera: 26.578 y 54 % (26.835 y 58 %), 13.748 y 68 % (11.340 y 79 %), 9.825 y 66 % (8.040 y 54 %), 8.877 y 75 % (6.430 y 64 %) y 5.456 y 13 % (3.701 y 10 %). Con la de fuera en 120, 135, 165 y 180 USD (85 dentro) casi no cambia nada: con 120 la partida del 2024-01-02 va a 12.291 y 68 % en una semilla y la del 2024-07-01 a 11.216 y 67 %, con 135 la del 2024-07-01 a 10.013 y 65 %, y con 165 y 180 la del 2025-01-02 queda en 6.776 y 52 % en la semilla 3 (6.430 y 64 % con 150). Con la de dentro en 80 y 75 USD la partida del 2024-01-02 queda en 205 USD y 93 % en la semilla 0 (con 75 USD, 8.650 y 78 % en la otra; con 80 USD, 9.925 y 79 %). Con 90 USD: 25.909 y 53 % (26.708 y 56 %), 13.450 y 68 % (10.611 y 75 %), 9.777 y 65 % (7.891 y 53 %) y 8.777 y 71 % (6.368 y 62 %). Con 100 USD: 24.823 y 54 % (25.075 y 56 %), 13.347 y 68 % (10.063 y 68 %), 9.762 y 65 % (7.609 y 51 %) y 8.679 y 68 % (6.183 y 58 %). Con 110 USD: 23.952 y 52 % (20.861 y 57 %), 13.296 y 63 % (9.652 y 64 %), 9.417 y 61 % (7.521 y 50 %) y 8.509 y 68 % (6.063 y 55 %); con 120 USD: 23.722 y 50 % (20.480 y 57 %), 11.027 y 58 % (8.281 y 59 %), 9.182 y 59 % (7.536 y 49 %) y 8.063 y 58 % (5.947 y 52 %); con 135 y 150 USD la de 2022 baja a 16.617 y 61 % (14.156 y 55 %) y 18.489 y 64 % (12.775 y 55 %). La partida del 2025-07-01 da 5.456 y 13 % (3.701 y 10 %) con cualquier valor. Con dos semillas cada número es un indicio y no una medida. Lo que se ve es que la de fuera no importa entre 120 y 180 USD, que la de dentro baja el valor final y la caída a la vez al subir (de 85 a 120 USD la caída de la semilla 3 de la partida del 2024-01-02 pasa de 79 % a 59 % y el valor de 11.340 a 8.281 USD) y que bajo 85 USD se hunde una semilla de la partida del 2024-01-02. No se sabe por qué cae justo ahí. No se miró OA por OA.',
    'comprobacion': 'El control es H043 (13,392 con 85 USD dentro de la mitad de abajo y 150 USD fuera; por partida 13,60, 9,69, 4,32, 4,89, 3,80 y 2,50 en la ganadora) y H041 (13,154). Cuenta como mejora una combinación con puntaje sobre 13,392 y 12 compras al año o más. Mirar el promedio por pérdida máxima de dentro (80, 85, 90, 100, 110 y 120 USD) y de fuera (135 y 150 USD), el promedio por partida, las cuentas hundidas (valor final bajo 3.000 USD) y quemadas por valor de dentro, el valor final y la peor caída (pesa la mitad). Si con 80 USD (y en parte con 85) se hunde la partida del 2024-01-02, el borde está entre 80 y 90 USD y 85 queda justo sobre él; si el promedio sube con 100 o 110 USD y la caída baja, el valor de 85 USD de H043 no era el mejor para las seis partidas aunque lo fuera para la de 2022; si la de fuera da lo mismo con 135 que con 150 USD, no pesa en esta forma. Si la ganadora queda en un borde (dentro de 80 o 120 USD, fuera de 135 USD), la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 27,5 USD', 'inicial': 27.5, 'rango': (27.5, 27.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 135 o 150 USD fuera de la mitad de abajo del rango visto; dentro de esa mitad vale 80, 85, 90, 100, 110 o 120 USD (va en d)',
                        'inicial': 150.0, 'rango': (80.0, 150.0), 'opciones': [135.0, 150.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Pérdida máxima de dentro de la mitad de abajo y fecha de partida: "u75_l50_h75_z85@2024-07-01" es tramo de abajo de 50 % del rango visto mientras el precio esté hasta en el 75 % de abajo del rango, y de 75 % si está más arriba, con pérdida máxima de 85 USD mientras el precio esté en la mitad de abajo del rango visto, sin poner niveles hasta el 2024-07-01. Los niveles son al azar desde el mínimo visto hasta el mayor entre ese tramo y 0,80 veces la media de 200 velas (sma_200); no hay espera',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['u75_l50_h75_z80@2022-11-08', 'u75_l50_h75_z80@2023-06-01', 'u75_l50_h75_z80@2024-01-02', 'u75_l50_h75_z80@2024-07-01', 'u75_l50_h75_z80@2025-01-02', 'u75_l50_h75_z80@2025-07-01', 'u75_l50_h75_z85@2022-11-08', 'u75_l50_h75_z85@2023-06-01', 'u75_l50_h75_z85@2024-01-02', 'u75_l50_h75_z85@2024-07-01', 'u75_l50_h75_z85@2025-01-02', 'u75_l50_h75_z85@2025-07-01', 'u75_l50_h75_z90@2022-11-08', 'u75_l50_h75_z90@2023-06-01', 'u75_l50_h75_z90@2024-01-02', 'u75_l50_h75_z90@2024-07-01', 'u75_l50_h75_z90@2025-01-02', 'u75_l50_h75_z90@2025-07-01', 'u75_l50_h75_z100@2022-11-08', 'u75_l50_h75_z100@2023-06-01', 'u75_l50_h75_z100@2024-01-02', 'u75_l50_h75_z100@2024-07-01', 'u75_l50_h75_z100@2025-01-02', 'u75_l50_h75_z100@2025-07-01', 'u75_l50_h75_z110@2022-11-08', 'u75_l50_h75_z110@2023-06-01', 'u75_l50_h75_z110@2024-01-02', 'u75_l50_h75_z110@2024-07-01', 'u75_l50_h75_z110@2025-01-02', 'u75_l50_h75_z110@2025-07-01', 'u75_l50_h75_z120@2022-11-08', 'u75_l50_h75_z120@2023-06-01', 'u75_l50_h75_z120@2024-01-02', 'u75_l50_h75_z120@2024-07-01', 'u75_l50_h75_z120@2025-01-02', 'u75_l50_h75_z120@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
K = 0.80
ZONA = 0.50


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def _media_200(e):
    """Media de 200 velas de X3; None si aún no la trae."""
    m = e.mercado.get('sma_200') if e.mercado else None
    if m is None or m != m:
        return None
    return float(m)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de abajo del rango visto (posición hasta 0,50).
    if pos is not None and pos <= ZONA:
        pm = float(p.d.split('@')[0].split('_')[3][1:])
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(p.d.split('@')[1]):
        return Ajuste(perdida_max=pm)
    regla, fecha = p.d.split('@')
    umbral_txt, bajo_txt, alto_txt, zona_txt = regla.split('_')
    umbral = int(umbral_txt[1:]) / 100
    # Con el precio hasta en el `umbral` de abajo del rango visto el tramo es el de abajo; arriba, el más alto.
    tramo = int(bajo_txt[1:]) / 100 if (pos is None or pos <= umbral) else int(alto_txt[1:]) / 100
    techo = e.minimo + (e.maximo - e.minimo) * tramo
    media = _media_200(e)
    if media is not None:
        techo = min(max(techo, K * media), e.maximo)
    forma = niv.tramo(e.minimo, techo)
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan aparte de N: con tope alto la lista puede pasar de 250. Se entregan solo los 250 más cercanos al precio;
    # las OA que quedan fuera siguen abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
