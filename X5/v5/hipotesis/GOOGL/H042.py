import pandas as pd

HIPOTESIS = {
    'id': 'H042',
    'activo': 'GOOGL',
    'compara_con': 'H041',
    'cambio': 'La pérdida máxima deja de ser fija en 62 USD: sube a 100, 150 o 200 USD mientras el precio esté desde el 80, 85 o 90 % del rango visto, y vuelve a 62 USD cuando baja de ahí. Ejemplo: con el rango visto entre 80 y 200 USD el 85 % es 182 USD; con el precio en 190 la pérdida máxima es de 150 USD y con el precio en 170, de 62 USD. El tope de OA es el piso de 0,99 por la cuenta dividida por la pérdida máxima, así que con la cuenta en 3.000 USD pasa de 47 OA a 29, 19 o 14 en esa zona. Son 9 combinaciones de tramo y valor más el control de 62 USD fijos, con A de 8,25 u 8,5 % del precio, en las seis partidas de H041 (2022-05-23, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01) y 10 semillas: 1.200 corridas. Lo demás es H041: 250 niveles al azar con 99 % en una banda de 15 % bajo el precio, factor_B en 1, Δ de 5 días y nivel de riesgo 14.',
    'mecanismo': 'En GOOGL la partida del 2025-01-02 pierde entre 70 y 72 % en las cuatro semillas de una comprobación (H041 con A de 8,5 % y 62 USD; valor final de 21.509, 13.293, 16.853 y 19.812 USD) y se miró OA por OA la peor (semilla 1): 597 compras, 69 cierres por pérdida máxima (-4.304 USD, -62 en promedio) y 385 por trailing stop (+14.015 USD). Los 69 cortes son de octubre a diciembre de 2026 (21, 38 y 10), ninguno en la caída de 2025: en enero de 2025 se compran 48 OA a 191 USD en promedio, con el precio en el 92 % del rango visto (mediana, con el mínimo y el máximo de las velas H1 hasta esa hora: 83,7 y 201,3 USD, precio de 189,1 USD el 2025-01-02), y el precio de cierre del mes baja de 204 USD en enero a 169 en febrero y 155 en marzo, con la cuenta en 3.605, 2.188 y 1.615 USD y el tope de OA bajando de 47 a 33, 23 y 17 con 42 a 48 OA abiertas. O sea que la caída viene de las OA abiertas arriba en el rango y no de cortes. Una lectura posible, no medida, es que un tope de OA más bajo solo con el precio arriba reduce lo que se abre en esa zona. Comprobación de nivel de riesgo antes de formular (A de 8,5 %, 62 USD, 3 semillas; valor final y entre paréntesis la peor caída): con nivel de 14, 10, 7, 4 y 0 la partida del 2025-01-02 queda en 17.218 (71 %), 14.707 (64 %), 9.860 (67 %), 5.715 (79 %) y 2.395 (84 %), y la del 2024-07-01 en 20.302 (71 %), 16.998 (61 %), 13.311 (63 %), 6.658 (76 %) y 2.687 (83 %): bajar el tope parejo baja el valor y no la caída. Comprobación de dos semillas del tramo (A de 8,5 %; valor final promedio en USD por partida del 2022-05-23, 2024-07-01, 2025-01-02 y 2025-07-01): 62 USD fijos 32.378, 19.348, 17.401 y 18.083; tramo desde 85 % con 200 USD 28.606, 18.341, 17.550 y 9.994; desde 85 % con 100 USD 33.333, 18.484, 6.620 y 11.045; desde 90 % con 150 USD 30.690, 12.589, 12.207 y 6.208; desde 80 % con 150 USD 27.796, 4.915, 2.873 y 1.942. Con dos semillas no se ve una mejora clara: el tramo cuesta valor en 2022 y en la partida del 2025-07-01, y desde 80 % hunde las partidas tardías.',
    'comprobacion': 'El control es H041 (5,526; 31.514 USD; con 62 USD fijos la combinación es una de las de esta hipótesis) y H037 (6,868 con A fijo en 20 USD). Cuenta como mejora una combinación con puntaje sobre 5,526 y 12 compras al año o más. Como el criterio premia la mejor combinación y esa es de la partida de 2022, mirar por partida: promedio por semilla por tramo (80, 85 y 90 %) y por pérdida máxima (100, 150 y 200 USD), las cuentas hundidas (valor final bajo 3.000 USD) y la peor caída de las cuatro partidas desde el 2024-01-02, contra los 62 USD fijos de la misma hipótesis. Si el tramo baja la peor caída de las partidas tardías (hoy de 62 a 72 %) sin bajar su valor final, el tope de OA atado a la posición sirve en GOOGL como en MSFT; si solo cuesta valor y no baja la caída, no sirve y el riesgo de las partidas tardías de GOOGL viene de otra parte.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre un porcentaje del precio de la hora de actualización (8,25 u 8,5 %, mínimo 6 USD)', 'inicial': 15.0, 'rango': (6.0, 80.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 62 USD; con el precio en el tramo de arriba del rango visto sube a 100, 150 o 200 USD (el tramo y el valor van en d)', 'inicial': 62.0, 'rango': (62.0, 200.0)},
        'delta_h': {'regla': 'Cada 5 días', 'inicial': 120.0, 'rango': (120.0, 120.0)},
        'd': {'regla': 'Porcentaje de A, tramo de arriba con su pérdida máxima y fecha de partida: "p0_k850_q85_m150@2024-07-01" es A de 8,5 % del precio de la hora de actualización (mínimo 6 USD), con pérdida máxima de 150 USD cuando el precio está desde el 85 % del rango visto (62 USD en el resto; "m62" es 62 USD siempre), sin poner niveles hasta el 2024-07-01. La banda es de 15 % bajo el precio con 99 % de los niveles en ella y el resto parejo; los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['p0_k825_q85_m62@2022-05-23', 'p0_k825_q85_m62@2023-06-05', 'p0_k825_q85_m62@2024-01-02', 'p0_k825_q85_m62@2024-07-01', 'p0_k825_q85_m62@2025-01-02', 'p0_k825_q85_m62@2025-07-01', 'p0_k825_q80_m100@2022-05-23', 'p0_k825_q80_m100@2023-06-05', 'p0_k825_q80_m100@2024-01-02', 'p0_k825_q80_m100@2024-07-01', 'p0_k825_q80_m100@2025-01-02', 'p0_k825_q80_m100@2025-07-01', 'p0_k825_q80_m150@2022-05-23', 'p0_k825_q80_m150@2023-06-05', 'p0_k825_q80_m150@2024-01-02', 'p0_k825_q80_m150@2024-07-01', 'p0_k825_q80_m150@2025-01-02', 'p0_k825_q80_m150@2025-07-01', 'p0_k825_q80_m200@2022-05-23', 'p0_k825_q80_m200@2023-06-05', 'p0_k825_q80_m200@2024-01-02', 'p0_k825_q80_m200@2024-07-01', 'p0_k825_q80_m200@2025-01-02', 'p0_k825_q80_m200@2025-07-01', 'p0_k825_q85_m100@2022-05-23', 'p0_k825_q85_m100@2023-06-05', 'p0_k825_q85_m100@2024-01-02', 'p0_k825_q85_m100@2024-07-01', 'p0_k825_q85_m100@2025-01-02', 'p0_k825_q85_m100@2025-07-01', 'p0_k825_q85_m150@2022-05-23', 'p0_k825_q85_m150@2023-06-05', 'p0_k825_q85_m150@2024-01-02', 'p0_k825_q85_m150@2024-07-01', 'p0_k825_q85_m150@2025-01-02', 'p0_k825_q85_m150@2025-07-01', 'p0_k825_q85_m200@2022-05-23', 'p0_k825_q85_m200@2023-06-05', 'p0_k825_q85_m200@2024-01-02', 'p0_k825_q85_m200@2024-07-01', 'p0_k825_q85_m200@2025-01-02', 'p0_k825_q85_m200@2025-07-01', 'p0_k825_q90_m100@2022-05-23', 'p0_k825_q90_m100@2023-06-05', 'p0_k825_q90_m100@2024-01-02', 'p0_k825_q90_m100@2024-07-01', 'p0_k825_q90_m100@2025-01-02', 'p0_k825_q90_m100@2025-07-01', 'p0_k825_q90_m150@2022-05-23', 'p0_k825_q90_m150@2023-06-05', 'p0_k825_q90_m150@2024-01-02', 'p0_k825_q90_m150@2024-07-01', 'p0_k825_q90_m150@2025-01-02', 'p0_k825_q90_m150@2025-07-01', 'p0_k825_q90_m200@2022-05-23', 'p0_k825_q90_m200@2023-06-05', 'p0_k825_q90_m200@2024-01-02', 'p0_k825_q90_m200@2024-07-01', 'p0_k825_q90_m200@2025-01-02', 'p0_k825_q90_m200@2025-07-01', 'p0_k850_q85_m62@2022-05-23', 'p0_k850_q85_m62@2023-06-05', 'p0_k850_q85_m62@2024-01-02', 'p0_k850_q85_m62@2024-07-01', 'p0_k850_q85_m62@2025-01-02', 'p0_k850_q85_m62@2025-07-01', 'p0_k850_q80_m100@2022-05-23', 'p0_k850_q80_m100@2023-06-05', 'p0_k850_q80_m100@2024-01-02', 'p0_k850_q80_m100@2024-07-01', 'p0_k850_q80_m100@2025-01-02', 'p0_k850_q80_m100@2025-07-01', 'p0_k850_q80_m150@2022-05-23', 'p0_k850_q80_m150@2023-06-05', 'p0_k850_q80_m150@2024-01-02', 'p0_k850_q80_m150@2024-07-01', 'p0_k850_q80_m150@2025-01-02', 'p0_k850_q80_m150@2025-07-01', 'p0_k850_q80_m200@2022-05-23', 'p0_k850_q80_m200@2023-06-05', 'p0_k850_q80_m200@2024-01-02', 'p0_k850_q80_m200@2024-07-01', 'p0_k850_q80_m200@2025-01-02', 'p0_k850_q80_m200@2025-07-01', 'p0_k850_q85_m100@2022-05-23', 'p0_k850_q85_m100@2023-06-05', 'p0_k850_q85_m100@2024-01-02', 'p0_k850_q85_m100@2024-07-01', 'p0_k850_q85_m100@2025-01-02', 'p0_k850_q85_m100@2025-07-01', 'p0_k850_q85_m150@2022-05-23', 'p0_k850_q85_m150@2023-06-05', 'p0_k850_q85_m150@2024-01-02', 'p0_k850_q85_m150@2024-07-01', 'p0_k850_q85_m150@2025-01-02', 'p0_k850_q85_m150@2025-07-01', 'p0_k850_q85_m200@2022-05-23', 'p0_k850_q85_m200@2023-06-05', 'p0_k850_q85_m200@2024-01-02', 'p0_k850_q85_m200@2024-07-01', 'p0_k850_q85_m200@2025-01-02', 'p0_k850_q85_m200@2025-07-01', 'p0_k850_q90_m100@2022-05-23', 'p0_k850_q90_m100@2023-06-05', 'p0_k850_q90_m100@2024-01-02', 'p0_k850_q90_m100@2024-07-01', 'p0_k850_q90_m100@2025-01-02', 'p0_k850_q90_m100@2025-07-01', 'p0_k850_q90_m150@2022-05-23', 'p0_k850_q90_m150@2023-06-05', 'p0_k850_q90_m150@2024-01-02', 'p0_k850_q90_m150@2024-07-01', 'p0_k850_q90_m150@2025-01-02', 'p0_k850_q90_m150@2025-07-01', 'p0_k850_q90_m200@2022-05-23', 'p0_k850_q90_m200@2023-06-05', 'p0_k850_q90_m200@2024-01-02', 'p0_k850_q90_m200@2024-07-01', 'p0_k850_q90_m200@2025-01-02', 'p0_k850_q90_m200@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.15
PESO = 0.99
A_MIN = 6.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    regla, fecha = p.d.split('@')
    piso_txt, k_txt, q_txt, m_txt = regla.split('_')
    piso = float(piso_txt[1:])
    k = int(k_txt[1:]) / 10000
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    # La pérdida máxima sube con el precio desde el `q` % del rango visto y vuelve a 62 USD cuando baja de ahí.
    pos = _posicion(e)
    pm = float(m_txt[1:]) if (pos is not None and pos >= int(q_txt[1:]) / 100) else p.perdida_max
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm)
    ancho = ANCHO
    peso = PESO
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    # Con el precio bajo el piso A vale 20 USD; sobre el piso, un porcentaje del precio de esta hora.
    if e.precio > piso:
        return Ajuste(niveles=niveles, a=max(A_MIN, round(k * e.precio, 2)), perdida_max=pm)
    return Ajuste(niveles=niveles, a=20.0, perdida_max=pm)
