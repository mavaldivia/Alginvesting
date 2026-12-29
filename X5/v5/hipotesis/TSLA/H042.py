import pandas as pd

HIPOTESIS = {
    'id': 'H042',
    'activo': 'TSLA',
    'compara_con': 'H041',
    'cambio': 'Se pasa el borde del umbral de H041 (el tramo de los niveles es corto mientras el precio esté hasta en cierto porcentaje de abajo del rango visto, y largo arriba) a 65, 70, 75 y 80 % con tramo de abajo de 45 o 50 % y de arriba de 75 u 80 %, en las seis partidas de H041 (2022-11-08, 2023-06-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 96 combinaciones con 10 semillas (960 corridas). Lo demás es lo de H041: 250 niveles al azar, A de 27,5 USD, factor_B en 1, pérdida máxima de 150 USD fuera de la mitad de abajo del rango visto (85 USD dentro), Δ de 24 horas, techo del tramo de al menos 0,80 veces la media de 200 velas y nivel de riesgo 14.',
    'mecanismo': 'En H041 el promedio de las seis partidas subió parejo con el umbral de 45, 55 y 65 % (4,75, 5,58 y 6,16) y la ganadora quedó en el borde de arriba (65 %, tramo de abajo de 50 % y de arriba de 80 %, 13,154). No se probó más arriba de 65 %. Antes de formular esta hipótesis se miró con dos semillas y factor_B en 1 (valor final y peor caída en las partidas del 2022-11-08, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01): con umbral de 65 %, tramo de abajo de 50 % y de arriba de 80 % 25.552 USD y 54 % (la otra semilla 27.444 y 58 %), 14.931 y 71 % (11.592 y 79 %), 11.395 y 78 % (9.250 y 75 %), 4.185 y 87 % (6.755 y 83 %) y 6.538 y 70 % (6.482 y 60 %); con 70 % 24.633 y 54 % (26.339 y 58 %), 14.335 y 68 % (11.483 y 79 %), 8.706 y 78 % (7.950 y 71 %), 3.211 y 87 % (4.902 y 83 %) y 4.549 y 57 % (4.701 y 51 %); con 75 % 26.574, 15.123, 9.520, 1.710 y 4.634 USD con la primera semilla (la partida del 2025-01-02 se hunde a 1.710 USD) y con 80 % 24.247, 11.273, 7.422, 3.461 y 4.972 USD; con umbral de 65 % y tramo de arriba de 75 % 23.745, 12.923, 10.088, 8.454 y 7.648 USD. Con tramo de abajo de 55 % se hunde la partida del 2024-01-02 en una semilla (205 USD, en tres de tres combinaciones) y con tramo de arriba de 85 % se hunden las partidas tardías. Con dos semillas cada número es un indicio y no una medida. Lo que se ve es que con umbral de 70 % o más las partidas tardías pierden valor final (de 11.400 a 8.700 USD en la del 2024-07-01 al pasar de 65 a 70 %) sin ganar en 2022, y que con tramo de arriba de 75 % la del 2025-01-02 queda mejor (8.454 USD) que con 80 % (4.185). No se sabe si el máximo está en 65 % o antes. No se miró OA por OA.',
    'comprobacion': 'El control es H041 (13,154; con umbral de 65 % por partida 12,77, 9,06, 4,68, 4,53, 2,57 y 3,33, promedio de 6,16) y H037 (12,435). Cuenta como mejora una combinación con puntaje sobre 13,154 y 12 compras al año o más. Mirar el promedio por umbral (65, 70, 75 y 80 %), por tramo de abajo (45 y 50 %) y de arriba (75 y 80 %), las partidas con corridas quemadas, el valor final, la peor caída (pesa la mitad) y las compras. Si el promedio baja desde 65 a 80 %, el máximo está en 65 % o antes y el borde queda cerrado hacia arriba; si sube, el borde estaba en otra parte. Si la ganadora queda en un borde (umbral de 65 u 80 %, tramo de abajo de 45 o 50 %, de arriba de 75 u 80 %) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 27,5 USD', 'inicial': 27.5, 'rango': (27.5, 27.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 150 USD fuera de la mitad de abajo del rango visto; dentro de esa mitad vale 85 USD',
                        'inicial': 150.0, 'rango': (85.0, 150.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Umbral, tramo de abajo y tramo de arriba y fecha de partida: "u70_l50_h80@2024-07-01" es tramo de abajo de 50 % del rango visto mientras el precio esté hasta en el 70 % de abajo del rango, y de 80 % si está más arriba, sin poner niveles hasta el 2024-07-01. Los niveles son al azar desde el mínimo visto hasta el mayor entre ese tramo y 0,80 veces la media de 200 velas (sma_200); no hay espera por el rango visto (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['u65_l45_h75@2022-11-08', 'u65_l45_h75@2023-06-01', 'u65_l45_h75@2024-01-02', 'u65_l45_h75@2024-07-01', 'u65_l45_h75@2025-01-02', 'u65_l45_h75@2025-07-01', 'u65_l45_h80@2022-11-08', 'u65_l45_h80@2023-06-01', 'u65_l45_h80@2024-01-02', 'u65_l45_h80@2024-07-01', 'u65_l45_h80@2025-01-02', 'u65_l45_h80@2025-07-01', 'u65_l50_h75@2022-11-08', 'u65_l50_h75@2023-06-01', 'u65_l50_h75@2024-01-02', 'u65_l50_h75@2024-07-01', 'u65_l50_h75@2025-01-02', 'u65_l50_h75@2025-07-01', 'u65_l50_h80@2022-11-08', 'u65_l50_h80@2023-06-01', 'u65_l50_h80@2024-01-02', 'u65_l50_h80@2024-07-01', 'u65_l50_h80@2025-01-02', 'u65_l50_h80@2025-07-01', 'u70_l45_h75@2022-11-08', 'u70_l45_h75@2023-06-01', 'u70_l45_h75@2024-01-02', 'u70_l45_h75@2024-07-01', 'u70_l45_h75@2025-01-02', 'u70_l45_h75@2025-07-01', 'u70_l45_h80@2022-11-08', 'u70_l45_h80@2023-06-01', 'u70_l45_h80@2024-01-02', 'u70_l45_h80@2024-07-01', 'u70_l45_h80@2025-01-02', 'u70_l45_h80@2025-07-01', 'u70_l50_h75@2022-11-08', 'u70_l50_h75@2023-06-01', 'u70_l50_h75@2024-01-02', 'u70_l50_h75@2024-07-01', 'u70_l50_h75@2025-01-02', 'u70_l50_h75@2025-07-01', 'u70_l50_h80@2022-11-08', 'u70_l50_h80@2023-06-01', 'u70_l50_h80@2024-01-02', 'u70_l50_h80@2024-07-01', 'u70_l50_h80@2025-01-02', 'u70_l50_h80@2025-07-01', 'u75_l45_h75@2022-11-08', 'u75_l45_h75@2023-06-01', 'u75_l45_h75@2024-01-02', 'u75_l45_h75@2024-07-01', 'u75_l45_h75@2025-01-02', 'u75_l45_h75@2025-07-01', 'u75_l45_h80@2022-11-08', 'u75_l45_h80@2023-06-01', 'u75_l45_h80@2024-01-02', 'u75_l45_h80@2024-07-01', 'u75_l45_h80@2025-01-02', 'u75_l45_h80@2025-07-01', 'u75_l50_h75@2022-11-08', 'u75_l50_h75@2023-06-01', 'u75_l50_h75@2024-01-02', 'u75_l50_h75@2024-07-01', 'u75_l50_h75@2025-01-02', 'u75_l50_h75@2025-07-01', 'u75_l50_h80@2022-11-08', 'u75_l50_h80@2023-06-01', 'u75_l50_h80@2024-01-02', 'u75_l50_h80@2024-07-01', 'u75_l50_h80@2025-01-02', 'u75_l50_h80@2025-07-01', 'u80_l45_h75@2022-11-08', 'u80_l45_h75@2023-06-01', 'u80_l45_h75@2024-01-02', 'u80_l45_h75@2024-07-01', 'u80_l45_h75@2025-01-02', 'u80_l45_h75@2025-07-01', 'u80_l45_h80@2022-11-08', 'u80_l45_h80@2023-06-01', 'u80_l45_h80@2024-01-02', 'u80_l45_h80@2024-07-01', 'u80_l45_h80@2025-01-02', 'u80_l45_h80@2025-07-01', 'u80_l50_h75@2022-11-08', 'u80_l50_h75@2023-06-01', 'u80_l50_h75@2024-01-02', 'u80_l50_h75@2024-07-01', 'u80_l50_h75@2025-01-02', 'u80_l50_h75@2025-07-01', 'u80_l50_h80@2022-11-08', 'u80_l50_h80@2023-06-01', 'u80_l50_h80@2024-01-02', 'u80_l50_h80@2024-07-01', 'u80_l50_h80@2025-01-02', 'u80_l50_h80@2025-07-01']},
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
