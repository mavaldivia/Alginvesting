import numpy as np
import pandas as pd

_FECHAS = ('2022-11-08', '2024-01-02', '2025-01-02')
_FORMAS = ('g0_e0',) + tuple(f'g{g}_e{e}' for g in (12, 16, 24, 36) for e in (2, 5, 10))

HIPOTESIS = {
    'id': 'H046',
    'activo': 'TSLA',
    'compara_con': 'H045',
    'cambio': 'Se pasa el borde de la forma de H045: su ganadora tenía g en 12 y el piso e en 5 %, los dos en lo más alto de lo que se probó. Los 250 niveles al azar siguen entre el mínimo visto y el techo del tramo, con peso u^g más e (u = 0 en el mínimo visto y u = 1 en el techo del tramo), y ahora g va en 12, 16, 24 o 36 y e en 2, 5 o 10 %. Se deja g0_e0 (parejo) de control (13 formas). Se cruza con las partidas del 2022-11-08, 2024-01-02 y 2025-01-02 (39 combinaciones con 61 semillas, 2.379 corridas). Lo demás es la ganadora de H045: pérdida máxima de 80 USD con el precio en la mitad de abajo del rango visto y de 150 USD fuera, umbral de 75 %, tramo de abajo de 50 % y de arriba de 75 %, techo del tramo de al menos 0,80 veces la media de 200 velas, A de 27,5 USD, factor_B en 1, Δ de 24 horas y nivel de riesgo 14.',
    'mecanismo': 'H045 subió el puntaje de la ganadora de H044 de 13,7 a 19,7 al cargar los niveles hacia el techo del tramo. En la partida del 2022-11-08, con 61 semillas, el promedio por forma fue 13,50 parejo (g0), 17,62 con g de 2 y 17,88 con g de 8 sin piso, y 19,85 con g de 12 y piso de 5 % (la ganadora: 37.273 USD de valor final, peor caída de 58,6 %, 1.250 compras y ninguna cuenta quemada). Por g, promediando las dos e y las tres partidas, sube casi sin pausa: 7,05 con 0, 10,17 con 2, 9,64 con 4, 10,49 con 6, 11,95 con 8 y 12,74 con 12. Por e: 9,64 con 0 y 11,84 con 5 %. La ganadora está en el borde de las dos cosas a la vez, y por eso esta hipótesis pasa las dos. Un dato que sirve para entender el piso: g de 12 sin piso (e de 0) da 14,56 en la misma partida, con peor caída de 81,5 % y 11,5 % de cuentas quemadas; con el piso de 5 % da 19,85, con caída de 58,6 % y ninguna quemada. Lectura posible: con u^12 el peso bajo u de 0,78 es menor que el piso de 5 % (u^12 de 0,5 es 0,0002), así que sin piso todos los niveles quedan pegados al techo y no queda ninguno para las caídas largas. Con el piso de 5 %, unos 4 de cada 10 niveles quedan repartidos parejo de arriba a abajo y los otros 6 en la punta. Esa proporción es lo que se mueve cuando suben g y e: la parte pareja es de 21, 25, 33 y 43 % con e de 2 % (g de 12, 16, 24 y 36), de 39, 46, 56 y 65 % con e de 5 %, y de 57, 63, 71 y 79 % con e de 10 %. No se sabe si lo que importa es g, e o esa proporción; la grilla los cruza para poder verlo. Tampoco es parejo entre partidas: en la del 2025-01-02 g12_e0 rinde más que g12_e5 (9,34 contra 8,10) y en la del 2024-01-02 pasa lo contrario (9,07 contra 15,52). La ganadora de H045 tiene 58 % de confiabilidad con 61 semillas (desvío de 0,97, EE de 0,12) y queda 2 puntos sobre la siguiente forma de su partida (17,88). No se miró OA por OA.',
    'comprobacion': 'El control es la ganadora de H045 (g12_e5 con partida del 2022-11-08, 19,85 de promedio con 61 semillas; con las mismas semillas debería dar lo mismo) y g0_e0 (parejo, 13,50). Cuenta como mejora una combinación con puntaje sobre 19,722 y 12 compras al año o más. Mirar el promedio por g (12, 16, 24 y 36) y por e (2, 5 y 10 %), por partida, la peor caída, el valor final y las cuentas quemadas (g de 12 sin piso quemó una de cada ocho en 2022 y g de 4 o 6 sin piso, tres de cada cuatro en el 2024-01-02). Si el puntaje sigue subiendo hasta g de 36 o e de 10 %, la ganadora queda otra vez en el borde y la siguiente lo pasa; si el máximo queda en g de 16 o 24, o en e de 2 o 5 %, es un máximo adentro. Si la ganadora tiene peor caída sobre 80 %, el análisis lo dice. Si sigue siendo g12_e5, esta hipótesis queda como repetida de H045: se habría aprendido que 12 y 5 % eran un máximo adentro aunque fueran el borde de lo probado.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 27,5 USD', 'inicial': 27.5, 'rango': (27.5, 27.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 80 USD mientras el precio esté en la mitad de abajo del rango visto y de 150 USD si está más arriba',
                        'inicial': 150.0, 'rango': (80.0, 150.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Forma de los niveles y fecha de partida: "g16_e5@2024-07-01" reparte los niveles al azar entre el mínimo visto y el techo del tramo con peso u^16 + 0,05, donde u va de 0 en el mínimo a 1 en el techo, sin poner niveles hasta el 2024-07-01. El techo es el mayor entre el tramo de abajo (50 % del rango visto mientras el precio esté hasta en el 75 % de abajo del rango, 75 % si está más arriba) y 0,80 veces la media de 200 velas (sma_200); no hay espera',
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
