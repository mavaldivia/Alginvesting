import numpy as np
import pandas as pd

_FECHAS = ('2022-11-08', '2024-01-02', '2025-01-02')
_FORMAS = ('g0_e0', 'g2_e0', 'g2_e5', 'g4_e0', 'g4_e5', 'g6_e0', 'g6_e5', 'g8_e0', 'g8_e5', 'g12_e0', 'g12_e5')

HIPOTESIS = {
    'id': 'H045',
    'activo': 'TSLA',
    'compara_con': 'H044',
    'cambio': 'Los 250 niveles al azar dejan de repartirse parejo en el tramo de abajo del rango visto y se cargan hacia su techo. El peso de cada precio es u^g más un piso e, con u = 0 en el mínimo visto y u = 1 en el techo del tramo, g de 0 (parejo, como H044), 2, 4, 6, 8 o 12 y e de 0 o 5 % (11 formas; g de 0 va solo con e de 0). Se cruza con las partidas del 2022-11-08, 2024-01-02 y 2025-01-02 (33 combinaciones con 61 semillas, 2.013 corridas). Lo demás es la ganadora de H044: pérdida máxima de 80 USD con el precio en la mitad de abajo del rango visto y de 150 USD fuera, umbral de 75 %, tramo de abajo de 50 % y de arriba de 75 %, techo del tramo de al menos 0,80 veces la media de 200 velas, A de 27,5 USD, factor_B en 1, Δ de 24 horas y nivel de riesgo 14.',
    'mecanismo': 'En H044 los niveles se reparten parejos entre el mínimo visto y el techo del tramo, y la lección de H044 dejó cerrado el borde de la pérdida máxima. Antes de formular se probó con cinco semillas (la 0 a la 4) qué más se podía mover, con el puntaje promedio en las partidas del 2022-11-08, 2024-01-02 y 2025-01-02. Parejo (la ganadora de H044): 14,17, 3,02 y 3,78. Peso que sube en línea hacia el techo, de 0,5 a 1,5 del peso medio: 16,15, 6,42 y 4,79; de 0 a 2: 17,33, 6,85 y 5,36. Con u^2: 16,76, 5,51 y 6,02; con u^3: 16,76, 2,70 y 6,74; con u^4: 17,89, 8,19 y 7,58. Con el sentido contrario (más niveles abajo) baja: 12,78, 3,22 y 3,43 con el peso de 1,5 en el mínimo y 11,34, 2,15 y 3,18 con el de 2. En la partida de 2022 el valor final pasa de 26.763 USD parejo a 33.925 con u^4 y las compras de 750 a 1.138; la peor caída sube de 54 % a 77 %, y eso pesa la mitad en el puntaje. En la del 2024-01-02 las cuentas quemadas bajan de 0,4 a 0 en el peso lineal y quedan en 0,4 con u^4. No se sabe por qué rinde más. Una lectura posible: con los niveles más cerca del techo hay más compras de caídas chicas y A de 27,5 USD las cierra con ganancia, y los niveles de abajo quedan más ralos para las caídas largas. No se miró OA por OA. Con u^3 la partida del 2024-01-02 da 2,70 y con u^4 8,19: con cinco semillas eso puede ser suerte, por eso van 61. Lo mismo se probó con otras palancas y no mueve nada. A atado a la volatilidad (A = k veces atr_14 con k de 6, 8, 10 y 12) o al precio (A = 5, 7, 9 u 11 % del precio) queda bajo A fijo en las tres partidas (la mejor, k de 8, da 13,02, 2,57 y 3,06). El nivel de riesgo en 20 y 25 deja igual el 2022 (14,17) y sube las cuentas quemadas del 2024-01-02. La pérdida máxima de dentro entre 60, 70, 80 y 90 USD da en la partida de 2022 11,68, 12,94, 14,17 y 13,74, o sea que 80 es un máximo adentro. Δ de 6 y 12 horas da exactamente lo mismo que 24 (el reloj por sesión regenera una vez al día), y Δ de 48, 72 y 168 horas sube 0,3 a 0,4 en la partida de 2022, que es del orden del ruido. Esto se distingue de H026 (niveles pegados al precio, nivel de riesgo 5 y 180 niveles, que empeoró): aquí la pendiente es suave dentro del tramo de abajo y parte en el mínimo visto, y los niveles no quedan pegados al precio.',
    'comprobacion': 'El control es H044 (13,683; su ganadora, parejo con partida del 2022-11-08, dio 13,904 de promedio con 10 semillas) y la forma parejo (g0_e0) de esta misma hipótesis, que repite esa combinación con 61 semillas y las mismas 10 primeras. Cuenta como mejora una combinación con puntaje sobre 13,683 y 12 compras al año o más. Mirar el promedio por g (0, 2, 4, 6, 8 y 12) y por e (0 y 5 %), por partida, la peor caída, el valor final y las cuentas quemadas (la partida del 2024-01-02 quema una de cada cuatro en otras formas). Si el puntaje sigue subiendo hasta g de 12, la ganadora queda en el borde y la siguiente lo pasa; si el máximo queda en 4, 6 u 8, es un máximo adentro. Si e de 5 % rinde más que 0 con g alto, los niveles de abajo sirven para las caídas largas. Si la peor caída pasa de 80 % con la ganadora, el análisis lo dice, porque la caída pesa la mitad pero una cuenta con 80 % de caída no es la de la demo. Con 61 semillas se espera una confiabilidad de la ganadora sobre la de H044 (34 % con 10).',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 27,5 USD', 'inicial': 27.5, 'rango': (27.5, 27.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 80 USD mientras el precio esté en la mitad de abajo del rango visto y de 150 USD si está más arriba',
                        'inicial': 150.0, 'rango': (80.0, 150.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Forma de los niveles y fecha de partida: "g4_e5@2024-07-01" reparte los niveles al azar entre el mínimo visto y el techo del tramo con peso u^4 + 0,05, donde u va de 0 en el mínimo a 1 en el techo, sin poner niveles hasta el 2024-07-01. El techo es el mayor entre el tramo de abajo (50 % del rango visto mientras el precio esté hasta en el 75 % de abajo del rango, 75 % si está más arriba) y 0,80 veces la media de 200 velas (sma_200); no hay espera',
              'azar': True, 'semilla': 0, 'semillas': 61,
              'opciones': [f'{forma}@{fecha}' for forma in _FORMAS for fecha in _FECHAS]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
K = 0.80
ZONA = 0.50
UMBRAL = 0.75
TRAMO_BAJO = 0.50
TRAMO_ALTO = 0.75
PM_DENTRO = 80.0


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


def _forma_de(minimo, techo, g, piso):
    """Peso u^g + piso entre el mínimo visto y el techo del tramo (u = 0 abajo, 1 arriba); cero fuera del tramo."""
    def forma(p):
        u = np.clip((p - minimo) / (techo - minimo), 0.0, 1.0)
        return np.where((p >= minimo) & (p <= techo), np.power(u, g) + piso, 0.0)
    return forma


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    pm = PM_DENTRO if (pos is not None and pos <= ZONA) else p.perdida_max
    regla, fecha = p.d.split('@')
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm)
    g_txt, e_txt = regla.split('_')
    g = float(g_txt[1:])
    piso = int(e_txt[1:]) / 100
    # Con el precio hasta en el `UMBRAL` de abajo del rango visto el tramo es el de abajo; arriba, el más alto.
    tramo = TRAMO_BAJO if (pos is None or pos <= UMBRAL) else TRAMO_ALTO
    techo = e.minimo + (e.maximo - e.minimo) * tramo
    media = _media_200(e)
    if media is not None:
        techo = min(max(techo, K * media), e.maximo)
    forma = _forma_de(e.minimo, techo, g, piso)
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan aparte de N: con tope alto la lista puede pasar de 250. Se entregan solo los 250 más cercanos al precio;
    # las OA que quedan fuera siguen abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
