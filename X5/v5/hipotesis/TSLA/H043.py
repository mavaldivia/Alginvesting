import pandas as pd

HIPOTESIS = {
    'id': 'H043',
    'activo': 'TSLA',
    'compara_con': 'H042',
    'cambio': 'El tramo de abajo del rango visto donde van los niveles (el que se usa mientras el precio esté en la parte de abajo del rango) se mueve de a 2 puntos porcentuales: 44, 46, 48, 50 y 52 %, con el umbral de 70 o 75 % y el tramo de arriba fijo en 75 %, en las seis partidas de H042 (2022-11-08, 2023-06-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 60 combinaciones con 10 semillas (600 corridas). Lo demás es lo de H042: 250 niveles al azar, A de 27,5 USD, factor_B en 1, pérdida máxima de 150 USD fuera de la mitad de abajo del rango visto (85 USD dentro), Δ de 24 horas, techo del tramo de al menos 0,80 veces la media de 200 velas y nivel de riesgo 14.',
    'mecanismo': 'En H042 la ganadora quedó con tramo de abajo de 50 %, que era el borde de arriba de lo probado (45 y 50 %), y en la comprobación de dos semillas antes de H042 un tramo de 55 % hundió la partida del 2024-01-02 en una semilla (205 USD). Antes de formular esta hipótesis se miró con dos semillas (valor final en USD y peor caída, primero la semilla 0 y después la 3) en las partidas del 2022-11-08, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01, con umbral de 75 % y tramo de arriba de 75 %. Con tramo de abajo de 50 %: 26.578 y 54 % (26.835 y 58 %), 13.748 y 68 % (11.340 y 79 %), 9.825 y 66 % (8.040 y 54 %), 8.877 y 75 % (6.430 y 64 %) y 5.456 y 13 % (3.701 y 10 %). Con 49 %: 27.282 y 54 % (25.675 y 58 %), 14.390 y 78 % (11.434 y 69 %), 11.755 y 55 % (8.947 y 50 %), 8.718 y 66 % (6.459 y 62 %) y 5.353 y 14 % (3.663 y 10 %). Con 48 %: 26.389 y 54 % (25.152 y 60 %), 14.781 y 78 % (la otra semilla 323 USD y 90 %), 11.318 y 55 % (7.945 y 49 %), 8.844 y 58 % (6.229 y 53 %) y 5.270 y 14 % (3.644 y 10 %). Con 46 %: 25.370 y 58 % (23.294 y 60 %), 12.706 y 81 % (10.582 y 75 %), 10.657 y 50 % (7.807 y 45 %), 8.212 y 57 % (6.515 y 46 %) y 5.270 y 14 % (3.644 y 10 %). Con 51 %: la partida del 2024-01-02 queda en 116 y 11.096 USD; con 52 %: 263 y 11.889 USD, y con 54 % 242 y 11.551 USD, y la de 2022 baja a 19.066 y 22.216 USD con 54 %. Con tramo de arriba de 70 % las partidas de 2024 y 2025 bajan (por ejemplo 7.736 y 6.877 USD en la del 2024-07-01 contra 9.825 y 8.040 con 75 %) y con 65 y 60 % dan lo mismo que el tramo fijo de 50 % de H037 (24.327 y 25.998 USD en la de 2022). Con dos semillas cada número es un indicio y no una medida. Lo que se ve es que la partida del 2024-01-02 se hunde en una semilla con tramo de abajo de 51 % o más y en una con 48 %, o sea que 50 % queda justo bajo un borde y no en una zona, y que entre 46 y 50 % las partidas de 2022 a 2025 quedan parecidas. No se sabe por qué cae justo en 51 %. No se miró OA por OA.',
    'comprobacion': 'El control es H042 (13,392 con umbral de 75 %, tramo de abajo de 50 % y de arriba de 75 %; por partida 13,60, 9,69, 4,32, 4,89, 3,80 y 2,50) y H041 (13,154). Cuenta como mejora una combinación con puntaje sobre 13,392 y 12 compras al año o más. Mirar el promedio por tramo de abajo (44, 46, 48, 50 y 52 %), por umbral (70 y 75 %) y por partida, las partidas hundidas (valor final bajo 3.000 USD), las corridas quemadas, el valor final y la peor caída (pesa la mitad). Si el promedio baja al pasar de 50 a 52 % y las cuentas hundidas de 2024-01-02 se concentran en 52 %, el borde está entre 50 y 52 % y 50 queda justo sobre él; si el promedio de 46 a 50 % es parejo, la regla es una zona y no un punto. Si la ganadora queda en un borde (tramo de abajo de 44 o 52 %, umbral de 70 o 75 %), la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 27,5 USD', 'inicial': 27.5, 'rango': (27.5, 27.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 150 USD fuera de la mitad de abajo del rango visto; dentro de esa mitad vale 85 USD',
                        'inicial': 150.0, 'rango': (85.0, 150.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Umbral, tramo de abajo y tramo de arriba y fecha de partida: "u70_l50_h75@2024-07-01" es tramo de abajo de 50 % del rango visto mientras el precio esté hasta en el 70 % de abajo del rango, y de 75 % si está más arriba, sin poner niveles hasta el 2024-07-01. Los niveles son al azar desde el mínimo visto hasta el mayor entre ese tramo y 0,80 veces la media de 200 velas (sma_200); no hay espera por el rango visto (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['u70_l44_h75@2022-11-08', 'u70_l44_h75@2023-06-01', 'u70_l44_h75@2024-01-02', 'u70_l44_h75@2024-07-01', 'u70_l44_h75@2025-01-02', 'u70_l44_h75@2025-07-01', 'u70_l46_h75@2022-11-08', 'u70_l46_h75@2023-06-01', 'u70_l46_h75@2024-01-02', 'u70_l46_h75@2024-07-01', 'u70_l46_h75@2025-01-02', 'u70_l46_h75@2025-07-01', 'u70_l48_h75@2022-11-08', 'u70_l48_h75@2023-06-01', 'u70_l48_h75@2024-01-02', 'u70_l48_h75@2024-07-01', 'u70_l48_h75@2025-01-02', 'u70_l48_h75@2025-07-01', 'u70_l50_h75@2022-11-08', 'u70_l50_h75@2023-06-01', 'u70_l50_h75@2024-01-02', 'u70_l50_h75@2024-07-01', 'u70_l50_h75@2025-01-02', 'u70_l50_h75@2025-07-01', 'u70_l52_h75@2022-11-08', 'u70_l52_h75@2023-06-01', 'u70_l52_h75@2024-01-02', 'u70_l52_h75@2024-07-01', 'u70_l52_h75@2025-01-02', 'u70_l52_h75@2025-07-01', 'u75_l44_h75@2022-11-08', 'u75_l44_h75@2023-06-01', 'u75_l44_h75@2024-01-02', 'u75_l44_h75@2024-07-01', 'u75_l44_h75@2025-01-02', 'u75_l44_h75@2025-07-01', 'u75_l46_h75@2022-11-08', 'u75_l46_h75@2023-06-01', 'u75_l46_h75@2024-01-02', 'u75_l46_h75@2024-07-01', 'u75_l46_h75@2025-01-02', 'u75_l46_h75@2025-07-01', 'u75_l48_h75@2022-11-08', 'u75_l48_h75@2023-06-01', 'u75_l48_h75@2024-01-02', 'u75_l48_h75@2024-07-01', 'u75_l48_h75@2025-01-02', 'u75_l48_h75@2025-07-01', 'u75_l50_h75@2022-11-08', 'u75_l50_h75@2023-06-01', 'u75_l50_h75@2024-01-02', 'u75_l50_h75@2024-07-01', 'u75_l50_h75@2025-01-02', 'u75_l50_h75@2025-07-01', 'u75_l52_h75@2022-11-08', 'u75_l52_h75@2023-06-01', 'u75_l52_h75@2024-01-02', 'u75_l52_h75@2024-07-01', 'u75_l52_h75@2025-01-02', 'u75_l52_h75@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
K = 0.80
ZONA = 0.50
PM_ZONA = 85.0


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
        pm = PM_ZONA
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(p.d.split('@')[1]):
        return Ajuste(perdida_max=pm)
    regla, fecha = p.d.split('@')
    umbral_txt, bajo_txt, alto_txt = regla.split('_')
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
