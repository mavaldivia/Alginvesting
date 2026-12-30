import numpy as np
import pandas as pd

_FECHAS = ('2022-11-08', '2024-01-02')
# La ganadora de H051 (forma g de 45, piso de 0,020, nivel 14, Δ de 24 horas, factor_B de 1 bajo el 65 % del rango visto y de 0,60 desde ahí, A de 28,0 USD bajo el 65 % y de 27,0 USD desde ahí) afinada alrededor de su pico:
# q, la posición (en %) desde la que cambian factor_B y A; f, factor_B desde q (en %). A fijo en 28,0 USD bajo q y 27,0 USD desde q ('a280_b270'); factor_B de 1 bajo q ('l100').
_REGLAS = ['tb48_k80_m80_g45_p20_q%d_l100_f%d_a280_b270' % (q, f) for q in (63, 65, 67) for f in (58, 60, 62)]

REPARTO = ('250 niveles libres, más las OA abiertas, al azar (la semilla fija el sorteo) entre el mínimo visto y el techo del tramo, con peso u^45 más un piso de 2 % (u = 0 en el mínimo y 1 en el techo), o sea cargados hacia el techo. '
           'El techo del tramo es el 48 % del rango visto mientras el precio esté hasta en el 75 % de abajo del rango (75 % si está más arriba) y no baja de 0,80 veces la media de 200 velas. Se rehace cada 24 horas, sin niveles hasta la fecha de partida. '
           'Ejemplo: con el mínimo visto en 50 USD, el máximo en 150 USD y el precio en 100 USD, el techo queda en 98 USD; unos 140 de los 250 niveles (56 %) caen entre 93,2 y 98 USD y los otros 110 parejo entre 50 y 98 USD.')

HIPOTESIS = {
    'id': 'H052',
    'activo': 'TSLA',
    'compara_con': 'H051',
    'cambio': 'factor_B de arriba, que en H051 es de 0,60 desde el 65 % del rango visto (la posición del precio entre el mínimo y el máximo visto), se afina a 0,58, 0,60 o 0,62 y la posición desde la que cambian factor_B y A (65 % en H051) a 63, 65 o 67 %; A queda en 28,0 USD bajo esa posición y 27,0 USD desde ahí, y factor_B de abajo en 1 (9 reglas por las partidas 2022-11-08 y 2024-01-02, 18 combinaciones con 114 semillas, 2.052 corridas). Ejemplo: con el mínimo visto en 100 USD y el máximo en 300 USD, el 65 % del rango es 230 USD; con el precio en 250 USD y factor_B de 0,60 el trailing stop de una OA sube en pasos de 16,2 USD (0,60 × 27,0 USD) y con 0,58 en pasos de 15,7 USD. Lo demás es la ganadora de H051: 250 niveles al azar con peso u^45, nivel de riesgo 14, Δ de 24 horas y pérdida máxima de 80 USD en la mitad de abajo del rango y 150 USD arriba.',
    'mecanismo': 'En TSLA la ganadora de H051 (34,066; 63.713 USD, caída de 43,5 %) subió con factor_B por posición, pero con una sola combinación en la punta: q de 65, factor_B de 0,60 y A de 28,0/27,0 da 34,3 de puntaje promedio por semilla y las siguientes dan 33,2, 32,8 y 32,7, con una confiabilidad de 30 % (33 semillas, desvío de 1,5 entre semillas y error del promedio de 0,26). Antes de formular se midió con 12 semillas en las dos partidas esa ganadora cambiando una palanca por vez (puntaje de la ficha: 1,63 por valor final sobre 3.000 USD menos 0,72 por la peor caída; control 27,71 de promedio, con 57.551 USD y 52 % de caída en la partida del 2022-11-08 y 46.093 USD y 77 % en la del 2024-01-02): factor_B de arriba de 0,55 da 26,60, de 0,50 25,06, de 0,45 23,34, de 0,40 22,93 y de 0,30 24,85, y el corte de 60 o 70 % del rango da 24,39 y 26,70, o sea que 0,60 y 65 % siguen siendo el máximo de su eje y no hay un borde por pasar. También se probó escalar A y factor_B con la volatilidad (atr_pct de X3 dividido por su mediana de 1,27 %, elevado a 0,5, 1 o −0,5): todo baja, de 23,6 a 7,3, así que la volatilidad no ordena nada en TSLA y queda descartada. Como el máximo de 62 combinaciones de H051 sobre 33 semillas es en parte suerte, esta hipótesis pone 114 semillas (error del promedio de 0,14) en una grilla de 9 reglas alrededor del pico para ver si queda en pie.',
    'comprobacion': 'El control es la ganadora de H051 (q de 65, factor_B de 0,60, A de 28,0/27,0, partida del 2022-11-08: 34,324 de promedio por semilla con 33 semillas) y viene dentro de la grilla. Cuenta como mejora una combinación con puntaje sobre 34,066 y 12 compras al año o más; la medida previa no espera mejora, solo confirmar el pico. Con 114 semillas el error del promedio por combinación es de unos 0,14, así que una diferencia de menos de 0,3 contra el control se toma como parte de la meseta. Mirar el promedio por posición (63, 65 y 67 %) y por factor_B (0,58, 0,60 y 0,62) en la partida del 2022-11-08, y el valor final, la peor caída y la confiabilidad del promedio contra H051. Si el control queda sobre 33 con 114 semillas, el pico es real y TSLA se da por afinado en factor_B y posición; si cae bajo 32, el 34,3 de H051 era suerte de la grilla y el mejor real queda cerca de 32,5 a 33; si otra combinación lo pasa por más de 0,3, la ganadora marca el borde nuevo.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 28,0 USD bajo la posición q del rango visto y 27,0 USD desde ahí (los de d)', 'inicial': 27.5, 'rango': (27.0, 28.0)},
        'factor_b': {'regla': 'factor_B de 1 bajo la posición q del rango visto y de 0,58, 0,60 o 0,62 desde ahí (los de d)', 'inicial': 0.65, 'rango': (0.58, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 80 o 90 USD (la de d) mientras el precio esté en la mitad de abajo del rango visto y de 150 USD si está más arriba',
                        'inicial': 150.0, 'rango': (80.0, 150.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': ('Tramo de abajo, techo, pérdida de dentro, forma, factor_B y A según la posición y fecha de partida: "tb48_k80_m80_g45_p20_q67_l100_f58_a280_b270@2024-01-02" reparte los niveles al azar entre el mínimo visto y el techo del tramo con peso u^45 + 0,020, donde u va de 0 en el mínimo a 1 en el techo; '
                       'mientras el precio esté hasta en el 75 % del rango visto el tramo llega hasta el 48 % del rango (arriba, hasta el 75 %), el techo no baja de 0,80 veces la media de 200 velas y la pérdida máxima de la mitad de abajo del rango es de 80 USD; '
                       'factor_B de 1 con el precio bajo el 67 % del rango visto y de 0,58 desde ahí, A de 28,0 USD bajo el 67 % y de 27,0 USD desde ahí; no se ponen niveles hasta el 2024-01-02'),
              'azar': True, 'semilla': 0, 'semillas': 114, 'reparto': REPARTO,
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
