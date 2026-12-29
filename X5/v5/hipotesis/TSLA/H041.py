import pandas as pd

HIPOTESIS = {
    'id': 'H041',
    'activo': 'TSLA',
    'compara_con': 'H040',
    'cambio': 'El tramo de abajo del rango visto donde van los niveles deja de ser fijo y sigue dónde está el precio dentro del rango: de 40 o 50 % mientras el precio esté hasta en el 45, 55 o 65 % de abajo del rango, y de 75 u 80 % si está más arriba, en las seis partidas de H039 (2022-11-08, 2023-06-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 72 combinaciones con 10 semillas (720 corridas). Lo demás es lo de H037: 250 niveles al azar, A de 27,5 USD, factor_B en 1, pérdida máxima de 150 USD fuera de la mitad de abajo del rango visto (85 USD dentro), Δ de 24 horas, techo del tramo de al menos 0,80 veces la media de 200 velas y nivel de riesgo 14.',
    'mecanismo': 'En H037 el tramo de 50 % ganó con la partida del 2022-11-08 (12,57) y los de 70 y 80 % subieron las partidas tardías (las cuatro desde el 2024-01-02 pasaron de 3,09 a 3,90 y 4,38 de promedio) y bajaron las de 2022 y 2023. O sea que con el precio abajo en el rango conviene el tramo corto y con el precio arriba el largo, y una regla fija obliga a elegir. Atar el tramo a dónde está el precio dentro del rango visto (0 en el mínimo y 1 en el máximo) permite tener los dos. Antes de formular esta hipótesis se miró con dos semillas y factor_B en 1 (valor final y peor caída en las partidas del 2022-11-08, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01): con el tramo fijo de 50 % 24.327 USD y 54 % (la otra semilla 25.998 y 58 %), 11.276 y 68 % (10.227 y 79 %), 7.559 y 72 % (6.817 y 57 %), 6.727 y 74 % (5.801 y 54 %) y 3.709 y 11 % (3.200 y 3 %); con 40 % hasta el 55 % del rango y 75 % arriba 23.588 y 65 % (19.461 y 61 %), 12.107 y 84 % (12.662 y 70 %), 9.353 y 81 % (8.417 y 70 %), 7.619 y 80 % (5.809 y 75 %) y 7.449 y 60 % (6.007 y 53 %); con 80 % arriba 25.137 y 63 % (20.861 y 61 %), 13.420 y 84 % (14.476 y 70 %), 10.446 y 76 % (11.018 y 68 %), 4.113 y 87 % (6.488 y 77 %) y 7.406 y 62 % (6.370 y 60 %). Con tramo de 90 % arriba se hunden casi todas las partidas tardías (de 176 a 4.500 USD). Con dos semillas cada número es un indicio y no una medida. Lo que se ve es que el valor final de las partidas tardías sube sobre el tramo fijo de 50 % (con 75 % arriba, de 6.727 a 7.619 USD en la del 2025-01-02 y de 3.709 a 7.449 USD en la del 2025-07-01 en la primera semilla) y que 2022 queda parecido, pero la peor caída sube a 60 a 87 % en todas, así que el criterio, que castiga la caída, puede no premiarlo. No se sabe si el umbral entre 45 y 65 % importa. No se miró OA por OA.',
    'comprobacion': 'El control es H037 (12,435 con el tramo de 50 % y la partida del 2022-11-08; por partida 12,57, 8,46, 3,73, 3,89, 2,88 y 1,88 con tramo de 50 %, y 7,76, 3,78, 5,18, 4,02, 3,10 y 3,32 con 70 %). Cuenta como mejora una combinación con puntaje sobre 12,435 y 12 compras al año o más. Mirar el promedio por partida, por umbral (45, 55 y 65 %), por tramo de abajo (40 y 50 %) y por tramo de arriba (75 y 80 %), las corridas quemadas, el valor final, la peor caída (pesa la mitad) y las compras. Si el promedio de las cuatro partidas desde el 2024-01-02 sube sobre 3,90 (el del tramo de 70 % en H037) sin bajar la de 2022 de 8, el tramo atado a la posición sirve para TSLA aunque la ganadora no pase de 12,435; si la peor caída de la ganadora pasa de 80 %, el criterio no lo premia. Si la ganadora queda en un borde (umbral de 45 o 65 %, tramo de abajo de 40 o 50 %, de arriba de 75 u 80 %) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 27,5 USD', 'inicial': 27.5, 'rango': (27.5, 27.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 150 USD fuera de la mitad de abajo del rango visto; dentro de esa mitad vale 85 USD',
                        'inicial': 150.0, 'rango': (85.0, 150.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Umbral, tramo de abajo y tramo de arriba y fecha de partida: "u55_l50_h80@2024-07-01" es tramo de abajo de 50 % del rango visto mientras el precio esté hasta en el 55 % de abajo del rango, y de 80 % si está más arriba, sin poner niveles hasta el 2024-07-01. Los niveles son al azar desde el mínimo visto hasta el mayor entre ese tramo y 0,80 veces la media de 200 velas (sma_200); no hay espera por el rango visto (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['u45_l40_h75@2022-11-08', 'u45_l40_h75@2023-06-01', 'u45_l40_h75@2024-01-02', 'u45_l40_h75@2024-07-01', 'u45_l40_h75@2025-01-02', 'u45_l40_h75@2025-07-01', 'u45_l40_h80@2022-11-08', 'u45_l40_h80@2023-06-01', 'u45_l40_h80@2024-01-02', 'u45_l40_h80@2024-07-01', 'u45_l40_h80@2025-01-02', 'u45_l40_h80@2025-07-01', 'u45_l50_h75@2022-11-08', 'u45_l50_h75@2023-06-01', 'u45_l50_h75@2024-01-02', 'u45_l50_h75@2024-07-01', 'u45_l50_h75@2025-01-02', 'u45_l50_h75@2025-07-01', 'u45_l50_h80@2022-11-08', 'u45_l50_h80@2023-06-01', 'u45_l50_h80@2024-01-02', 'u45_l50_h80@2024-07-01', 'u45_l50_h80@2025-01-02', 'u45_l50_h80@2025-07-01', 'u55_l40_h75@2022-11-08', 'u55_l40_h75@2023-06-01', 'u55_l40_h75@2024-01-02', 'u55_l40_h75@2024-07-01', 'u55_l40_h75@2025-01-02', 'u55_l40_h75@2025-07-01', 'u55_l40_h80@2022-11-08', 'u55_l40_h80@2023-06-01', 'u55_l40_h80@2024-01-02', 'u55_l40_h80@2024-07-01', 'u55_l40_h80@2025-01-02', 'u55_l40_h80@2025-07-01', 'u55_l50_h75@2022-11-08', 'u55_l50_h75@2023-06-01', 'u55_l50_h75@2024-01-02', 'u55_l50_h75@2024-07-01', 'u55_l50_h75@2025-01-02', 'u55_l50_h75@2025-07-01', 'u55_l50_h80@2022-11-08', 'u55_l50_h80@2023-06-01', 'u55_l50_h80@2024-01-02', 'u55_l50_h80@2024-07-01', 'u55_l50_h80@2025-01-02', 'u55_l50_h80@2025-07-01', 'u65_l40_h75@2022-11-08', 'u65_l40_h75@2023-06-01', 'u65_l40_h75@2024-01-02', 'u65_l40_h75@2024-07-01', 'u65_l40_h75@2025-01-02', 'u65_l40_h75@2025-07-01', 'u65_l40_h80@2022-11-08', 'u65_l40_h80@2023-06-01', 'u65_l40_h80@2024-01-02', 'u65_l40_h80@2024-07-01', 'u65_l40_h80@2025-01-02', 'u65_l40_h80@2025-07-01', 'u65_l50_h75@2022-11-08', 'u65_l50_h75@2023-06-01', 'u65_l50_h75@2024-01-02', 'u65_l50_h75@2024-07-01', 'u65_l50_h75@2025-01-02', 'u65_l50_h75@2025-07-01', 'u65_l50_h80@2022-11-08', 'u65_l50_h80@2023-06-01', 'u65_l50_h80@2024-01-02', 'u65_l50_h80@2024-07-01', 'u65_l50_h80@2025-01-02', 'u65_l50_h80@2025-07-01']},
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
