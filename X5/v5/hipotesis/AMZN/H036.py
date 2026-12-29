import pandas as pd

HIPOTESIS = {
    'id': 'H036',
    'activo': 'AMZN',
    'compara_con': 'H035',
    'cambio': 'Se prueba la pérdida máxima fuera de la mitad de arriba del rango visto en 85, 110 o 130 USD (dentro de esa mitad vale 74/85 de ese valor, nunca bajo 60 USD), con la banda de 30 % bajo el precio (99,5 % de los niveles en ella) y A en 15 USD, en las seis partidas de H035 (2022-12-20, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 18 combinaciones con 30 semillas (540 corridas). Lo demás es lo de H035: 250 niveles al azar, factor_B en 0,1, Δ de 3 días y nivel de riesgo 14.',
    'mecanismo': 'En H035 la banda de 28 a 33 % con A de 12 a 19 USD dejó las seis partidas en positivo (de 0,61 a 3,81 de puntaje), pero las peores caídas en una semilla de comprobación con la banda de 30 % fueron de 35, 53, 66, 73 y 38 % en cinco partidas (2022-12-20, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Antes de formular esta hipótesis se miró en una semilla qué parámetro baja esa caída: 100 niveles dio 25, 37, 39, 54 y 27 % con valores finales de 10.823, 8.422, 7.493, 6.519 y 6.203 USD (contra 21.092, 16.304, 11.242, 11.298 y 9.657 USD de la base); Δ de 1 día y factor_B de 0,03 y 0,3 no la bajaron, y Δ de 7 días y factor_B en 1 la subieron. Con la pérdida máxima fuera de la zona en 60, 85, 110 y 130 USD el valor final y la peor caída fueron 21.207 USD y 32 %, 16.105 y 51 %, 10.850 y 70 %, 8.466 y 81 % y 10.896 y 43 % con 60 USD; 21.092 y 35 %, 16.304 y 53 %, 11.242 y 66 %, 11.298 y 73 % y 9.657 y 38 % con 85 USD; 20.063 y 37 %, 14.830 y 50 %, 10.361 y 59 %, 7.406 y 61 % y 8.224 y 40 % con 110 USD; y 19.371 y 38 %, 14.134 y 50 %, 8.048 y 52 %, 6.829 y 56 % y 5.530 y 43 % con 130 USD. Con una semilla cada número es un indicio y no una medida: lo que se ve es que con 130 USD la caída baja a 38 a 56 % (contra 35 a 73 %), a costa de un valor final menor en las tres partidas últimas (de 8.048 a 5.530 contra 11.242 a 9.657 USD). Con 85 USD el tope de OA es 34 (floor(0,99 x 3.000 / 85)) y con 130 USD 22, o sea menos OA a la vez y menos caída; no se sabe si el promedio de 30 semillas lo sostiene. La prueba mide la pérdida máxima en seis partidas con 30 semillas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'No hay control fuera de H035: la referencia es H035 (0,61 a 3,81 por partida con la banda de 28 a 33 %; 0,71 a 3,59 con la de 30 %) con la pérdida máxima en 85 USD. Cuenta como mejora una combinación con puntaje sobre 9,829 y 12 compras al año o más, aunque lo que se mira es la caída. Mirar el promedio por partida y por pérdida máxima (85, 110 y 130 USD), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída (pesa la mitad en el puntaje), el máximo de OA y las compras. Si alguna pérdida máxima deja la peor caída bajo 45 % en las seis partidas sin bajar el puntaje de las partidas tardías de 1, esa es la que sirve para AMZN; si la ganadora queda en un borde (85 o 130 USD) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 15 USD', 'inicial': 15.0, 'rango': (15.0, 15.0)},
        'factor_b': {'regla': 'Siempre 0,1', 'inicial': 0.1, 'rango': (0.1, 0.1)},
        'perdida_max': {'regla': 'Pérdida máxima fuera de la mitad de arriba del rango visto: 85, 110 o 130 USD; dentro vale 74/85 de ese valor, nunca bajo 60 USD',
                        'inicial': 85.0, 'rango': (60.0, 130.0), 'opciones': [85.0, 110.0, 130.0]},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Ancho de la banda y fecha de partida: "p30@2024-07-01" es banda de 30 % bajo el precio, sin poner niveles hasta el 2024-07-01. '
                       'El 99,5 % de los niveles va en la banda y el resto parejo, al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 30, 'opciones': ['p30@2022-12-20', 'p30@2023-06-05', 'p30@2024-01-02', 'p30@2024-07-01', 'p30@2025-01-02', 'p30@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.50
PM_ZONA_REL = 74.0 / 85.0
PM_MIN = 60.0
PESO = 0.995


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    banda_txt, fecha = p.d.split('@')
    ancho = int(banda_txt[1:]) / 100
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = max(PM_MIN, pm * PM_ZONA_REL)
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
