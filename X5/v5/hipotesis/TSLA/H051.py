import numpy as np
import pandas as pd

_FECHAS = ('2022-11-08', '2024-01-02')
# La ganadora de H050 (forma g de 45, piso de 0,020, nivel 14, Δ de 24 horas) con factor_B y A según dónde está el precio en el rango visto: q, la posición (en %) desde la que cambian; l, factor_B bajo q (en %);
# f, factor_B desde q (en %); a y b, A bajo q y desde q (en décimas de USD). 'q50_l65_f65_a275_b275' es el control de H050 (factor_B de 0,65 y A de 27,5 USD siempre).
_REGLAS = ['tb48_k80_m80_g45_p20_q%d_l100_f%d_a%d_b%d' % (q, f, a, b) for q in (60, 65, 70, 75, 80) for f in (60, 65, 70) for (a, b) in ((275, 275), (280, 270))]
_REGLAS.append('tb48_k80_m80_g45_p20_q50_l65_f65_a275_b275')

HIPOTESIS = {
    'id': 'H051',
    'activo': 'TSLA',
    'compara_con': 'H050',
    'cambio': 'factor_B, que en H050 es de 0,65 en todo el rango, pasa a ser de 1 mientras el precio esté bajo el 60, 65, 70, 75 u 80 % del rango visto y de 0,60, 0,65 o 0,70 desde ahí; A, que era de 27,5 USD siempre, pasa a 27,5 USD (control) o a 28,0 USD bajo esa posición y 27,0 USD desde ahí. Ejemplo: con el mínimo visto en 150 USD y el máximo en 450 USD, el 70 % es 360 USD; con el precio en 300 USD el trailing stop de una OA parte a 28,0 USD bajo la compra y sube en pasos de 28,0 USD (factor_B de 1), y con el precio en 400 USD parte a 27,0 USD y sube en pasos de 16,2 USD (factor_B de 0,60), o sea que cierra antes cuando el precio devuelve una parte estando arriba. Son 31 reglas por 2 partidas (2022-11-08 y 2024-01-02) con 33 semillas, 2.046 corridas; la partida del 2025-01-02 sale porque en H050 cae sola a 85 % de caída. Lo demás es H050: nivel de riesgo 14, 250 niveles al azar con peso u^45 + 0,020 entre el mínimo visto y el 48 % del rango, Δ de 24 horas, pérdida máxima de 80 USD en la mitad de abajo del rango visto y de 150 USD arriba.',
    'mecanismo': 'En TSLA la ganadora de H050 (30,155; 56.614 USD, caída de 45,5 %) subió con factor_B de 0,65 fijo (de 28,9 a 30,2), y el resto de sus palancas está en una meseta (A de 27 a 28 USD, Δ, pérdida máxima y partida). Lo que no se había movido es factor_B según la posición del precio. Antes de formular se midió con 12 semillas en las partidas del 2022-11-08 y del 2024-01-02 la ganadora de H050 (puntaje de la ficha: 1,63 por valor final sobre 3.000 USD menos 0,72 por la peor caída, promedio de las dos partidas): factor_B de 0,65 siempre da 25,25 (56.967 USD con 45 % de caída y 37.562 USD con 78 %); con factor_B de 1 bajo el 75 % del rango y 0,65 desde ahí da 27,99 (58.107 USD y 49 %, 46.378 USD y 66 %), con 0,80 bajo el 75 % da 26,39, y al revés (0,65 abajo y 1 arriba) da de 25,59 a 26,00; con factor_B de 1 bajo el 65, 70, 75 y 80 % y 0,60 desde ahí da 29,16, 28,96, 28,32 y 27,89, con 0,65 28,61, 28,59, 27,99 y 27,68, con 0,70 27,83, 28,01, 27,49 y 27,59, y con 0,50 desde el 65 % da 26,73 (56.026 USD y 42 %, 43.728 USD y 65 %); con el corte en el 60 % da 27,53 y 26,83 (0,60 y 0,65). Con la mejor de factor_B (1 bajo el 70 %, 0,60 desde ahí) y A de 28,0 USD bajo el 70 % y 27,0 USD desde ahí da 30,33 (61.900 USD y 49 %, 51.202 USD y 66 %), con A de 27,5 bajo y 27,0 sobre 29,82, con 28,0 y 27,5 29,47, con 27,5 y 27,5 28,96, y con A de 29 o 30 USD sube la caída y baja a 26,5 a 28,7. O sea que la meseta de factor_B (1 abajo y de 0,60 a 0,70 arriba, con el corte entre 65 y 80 %) sube el puntaje de 2,7 a 3,9 sobre el control en el promedio de las dos partidas, y A por posición suma otros 0,5 a 1,4. Cada celda son 12 semillas en dos partidas, así que es un indicio y no una medida.',
    'comprobacion': 'El control es la ganadora de H050 (A de 27,5 USD, factor_B de 0,65, g de 45, partida del 2022-11-08: 30,155 con 28 semillas, confiabilidad de 33 %) y viene como regla propia en la grilla, con las mismas partidas. Cuenta como mejora una combinación con puntaje sobre 30,155 y 12 compras al año o más; la mejora esperada de la medida previa es de 2 a 3 en la partida de 2022 (de 30,65 a unos 32,7 con 12 semillas). Con 33 semillas el error del promedio es de unos 0,3, así que una diferencia de menos de 0,6 sobre el control se toma como parte de la meseta. Mirar el puntaje por posición de corte (60 a 80 %), por factor_B de arriba (0,60, 0,65 y 0,70) y por A, el valor final, la peor caída y las cuentas hundidas, en las dos partidas contra el control. Si la ganadora queda con corte de 60 u 80 % o con factor_B de arriba de 0,60, la siguiente pasa ese borde (0,50 bajó el puntaje en la medida previa, así que se baja solo hasta 0,55); si queda con corte de 65 a 75 % y factor_B de 0,60 a 0,70, factor_B por posición es parte de la meseta de TSLA y la pérdida máxima por posición es lo que queda sin medir.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 27,5 USD siempre (el control) o de 28,0 USD bajo la posición q del rango visto y 27,0 USD desde ahí (los de d)', 'inicial': 27.5, 'rango': (27.0, 28.0)},
        'factor_b': {'regla': 'factor_B de 1 bajo la posición q del rango visto y de 0,60, 0,65 o 0,70 desde ahí (los de d); 0,65 siempre en el control', 'inicial': 0.65, 'rango': (0.6, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 80 o 90 USD (la de d) mientras el precio esté en la mitad de abajo del rango visto y de 150 USD si está más arriba',
                        'inicial': 150.0, 'rango': (80.0, 150.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': ('Tramo de abajo, techo, pérdida de dentro, forma, factor_B y A según la posición y fecha de partida: "tb48_k80_m80_g45_p20_q70_l100_f60_a280_b270@2024-01-02" reparte los niveles al azar entre el mínimo visto y el techo del tramo con peso u^45 + 0,020, donde u va de 0 en el mínimo a 1 en el techo; '
                       'mientras el precio esté hasta en el 75 % del rango visto el tramo llega hasta el 48 % del rango (arriba, hasta el 75 %), el techo no baja de 0,80 veces la media de 200 velas y la pérdida máxima de la mitad de abajo del rango es de 80 USD; '
                       'factor_B de 1 con el precio bajo el 70 % del rango visto y de 0,60 desde ahí, A de 28,0 USD bajo el 70 % y de 27,0 USD desde ahí; no se ponen niveles hasta el 2024-01-02'),
              'azar': True, 'semilla': 0, 'semillas': 33,
              'opciones': [f'{regla}@{fecha}' for regla in _REGLAS for fecha in _FECHAS]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.50
UMBRAL = 0.75
TRAMO_ALTO = 0.75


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
    regla, fecha = p.d.split('@')
    tb_txt, k_txt, m_txt, g_txt, piso_txt, q_txt, l_txt, f_txt, a_txt, b_txt = regla.split('_')
    corte = int(q_txt[1:]) / 100
    arriba = pos is not None and pos >= corte
    fb = int(f_txt[1:]) / 100 if arriba else int(l_txt[1:]) / 100
    a = int(b_txt[1:]) / 10 if arriba else int(a_txt[1:]) / 10
    g = float(g_txt[1:])
    piso = int(piso_txt[1:]) / 1000
    tramo_bajo = int(tb_txt[2:]) / 100
    k = int(k_txt[1:]) / 100
    pm = float(m_txt[1:]) if (pos is not None and pos <= ZONA) else p.perdida_max
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm, a=a, factor_b=fb)
    # Con el precio hasta en el `UMBRAL` de abajo del rango visto el tramo es el de abajo; arriba, el más alto.
    tramo = tramo_bajo if (pos is None or pos <= UMBRAL) else TRAMO_ALTO
    techo = e.minimo + (e.maximo - e.minimo) * tramo
    media = _media_200(e)
    if media is not None:
        techo = min(max(techo, k * media), e.maximo)
    forma = _forma_de(e.minimo, techo, g, piso)
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan aparte de N: con tope alto la lista puede pasar de 250. Se entregan solo los 250 más cercanos al precio;
    # las OA que quedan fuera siguen abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm, a=a, factor_b=fb)
