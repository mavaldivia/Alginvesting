import pandas as pd

PARTIDAS = ['2022-09-20', '2023-06-05', '2024-01-02', '2024-07-01', '2025-01-02', '2025-07-01']
# La ganadora de H045 (umbral de 65 %, no comprar desde el 76 % del rango, pérdida base de 100 USD) con la pérdida base por valor de cuenta:
# h USD mientras la cuenta esté bajo t USD y l USD desde ahí. 'h100_l100_t0' es el control (100 USD fijos).
REGLAS_D = ['u65_n8_w70_q76_m6000_h100_l100_t0'] + ['u65_n8_w70_q76_m6000_h%d_l%d_t%d' % (h, l, t) for h in (100, 105, 110, 120) for l in (80, 90, 100) for t in (4000, 6000)]
OPCIONES_D = [r + '@' + f for r in REGLAS_D for f in PARTIDAS]

HIPOTESIS = {
    'id': 'H046',
    'activo': 'MSFT',
    'compara_con': 'H045',
    'cambio': 'La pérdida máxima base deja de ser fija en 100 USD: vale h (100, 105, 110 o 120 USD) mientras la cuenta esté bajo un umbral t (4.000 o 6.000 USD) y l (80, 90 o 100 USD) desde ahí, con la cuenta medida en el cierre de la vela anterior; con el precio desde el 76 % del rango visto sigue siendo 6.000 USD (cupo 0). Ejemplo: con h de 110, l de 90 y t de 4.000 USD, con 3.000 USD de cuenta el cupo de OA es floor(1,83 × 3.000 / 110) = 49 y con 8.000 USD es floor(1,83 × 8.000 / 90) = 162. Hay 25 reglas (24 combinaciones y el control de 100 USD fijos, la ganadora de H045) por 6 partidas (del 2022-09-20 al 2025-07-01) y 14 semillas, 2.100 corridas. Lo demás es H045: nivel de riesgo 38, 150 niveles al azar con el 99 % en la banda (8 % bajo el precio hasta el 65 % del rango visto y 70 % arriba), A de 38 USD, factor_B de 0,5 y Δ de 312 horas.',
    'mecanismo': 'En MSFT la ganadora de H045 (pérdida base de 100 USD, 11,526; 43.622 USD, caída de 27,4 %) está en el borde de abajo de lo probado (de 100 a 130 USD) y su promedio de la partida del 2022-09-20 baja al subir la base: 11,58, 11,54, 11,49, 11,44, 11,39 y 11,30 con 100, 105, 110, 115, 120 y 130 USD; en cambio la del 2025-01-02 sube de 4,64 a 7,35 con la base y las quemadas de esa partida bajan de 43 % a 2 %. Antes de formular se midió con 3 semillas por partida (valor final promedio en USD, peor caída y cuentas hundidas de 3, o sea con valor final bajo 3.000 USD; partidas del 2022-09-20, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01): 100 USD fijos 44.560, 30.796, 27.867, 33.637, 21.810 (1) y 1.893 (3); 90 USD fijos 44.906, 11.905 (2), 28.876, 12.703 (2), 12.251 (2) y 2.017 (3); 80 USD fijos 45.180 y las otras cinco partidas hundidas (de 1.997 a 2.333). Con la base por valor de cuenta: h de 110 con l de 80 y umbral de 5.000 USD da 44.635, 30.086, 27.368, 32.681, 31.331 y 1.767 (3), o sea que la del 2025-01-02 pasa de 21.810 con una hundida a 31.331 sin hundidas y la de 2022 queda igual; h de 110 con l de 90 y umbral de 4.000 da 44.608, 30.350, 27.247, 32.820, 31.190 y 1.767 (3); con h de 100 y l de 70 a 90 las seis partidas quedan como con 100 fijos (la del 2025-01-02 con una hundida); con h de 95 se hunden la del 2023-06-05 y la del 2024-07-01 (1 de 3), y con l de 60 la del 2024-01-02 baja de 27.867 a 17.171. La partida del 2025-07-01 se hunde con todas las reglas probadas. Con la cuenta de 3.000 USD el cupo es de 54 OA con 100 USD, 49 con 110 y 45 con 120: las partidas tardías se queman con un cupo de unos 57 OA o más al partir, y con la cuenta más grande la base menor ya no quema. Una lectura posible, no medida OA por OA. Son 3 semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es h100_l100_t0, 100 USD fijos con las seis partidas, que repite la ganadora de H045 (11,526 con 56 semillas) con los mismos datos. Cuenta como mejora una combinación con puntaje sobre 11,526 y 12 compras al año o más. Como el criterio premia la mejor combinación y la partida del 2022-09-20 ya está en su máximo de fase (la fecha solo cambia la fase del reloj de 13 días: de 36 fechas del 2022-08-30 al 2022-10-04 salen 11 valores y la del 2022-09-20 es la mejor, 44.560 USD), no se espera subir mucho el puntaje; lo que mide la hipótesis es si la regla arregla las partidas tardías sin costo en la de 2022: mirar el promedio por partida, por h (100, 105, 110 y 120), por l (80, 90 y 100) y por umbral (4.000 y 6.000), el valor final, la peor caída, las cuentas hundidas y las corridas quemadas contra el control. Si la ganadora está en h de 120, en l de 80 o en un umbral de 6.000, la siguiente pasa ese borde. Con 14 semillas por combinación, una diferencia de menos de 0,3 de puntaje es de ruido.',
    'nivel_riesgo': 38,
    'reglas': {
        'n': {'regla': 'Siempre 150 niveles libres, más las OA abiertas', 'inicial': 150, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 38 USD', 'inicial': 38.0, 'rango': (38.0, 38.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima base de h USD con la cuenta bajo el umbral t y de l USD desde ahí (la de d, 100 fijos en el control); con el precio en el tramo de arriba del rango visto sube a 6.000 USD', 'inicial': 100.0, 'rango': (80.0, 6000.0)},
        'delta_h': {'regla': 'Cada 13 días', 'inicial': 312.0, 'rango': (312.0, 312.0)},
        'd': {'regla': ('Umbral, banda angosta, banda ancha, tramo de arriba con su pérdida máxima, pérdida base por valor de cuenta y fecha de partida: '
                       '"u65_n8_w70_q76_m6000_h110_l90_t4000@2024-07-01" es banda de 8 % bajo el precio mientras el precio esté hasta en el 65 % de abajo del rango visto y de 70 % si está más arriba, '
                       'con pérdida máxima de 6.000 USD cuando el precio está desde el 76 % del rango visto (cupo 0) y, en el resto, de 110 USD mientras la cuenta esté bajo 4.000 USD y de 90 USD desde ahí, '
                       'sin poner niveles hasta el 2024-07-01. El 99 % de los niveles va en la banda y el resto parejo; los niveles son al azar (la semilla fija el sorteo)'),
              'azar': True, 'semilla': 0, 'semillas': 14, 'opciones': OPCIONES_D},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


PESO = 0.99


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    regla, fecha = p.d.split('@')
    umbral_txt, angosta_txt, ancha_txt, q_txt, m_txt, h_txt, l_txt, t_txt = regla.split('_')
    # La cuenta es el valor del cierre anterior; 't0' (el control) nunca baja del umbral.
    pm_base = float(h_txt[1:]) if e.valor < float(t_txt[1:]) else float(l_txt[1:])
    umbral = int(umbral_txt[1:]) / 100
    pos = _posicion(e)
    # Con el precio hasta en el `umbral` de abajo del rango visto la banda es angosta; arriba, ancha.
    ancho = int(angosta_txt[1:]) / 100 if (pos is None or pos <= umbral) else int(ancha_txt[1:]) / 100
    peso = PESO
    # La pérdida máxima sube con el precio desde el `q` % del rango visto y vuelve a 100 USD cuando baja de ahí.
    pm = float(m_txt[1:]) if (pos is not None and pos >= int(q_txt[1:]) / 100) else pm_base
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles, perdida_max=pm)
