import pandas as pd

HIPOTESIS = {
    'id': 'H037',
    'activo': 'AMZN',
    'compara_con': 'H036',
    'cambio': 'Se prueba la pérdida máxima fuera de la mitad de arriba del rango visto en 60, 65, 70, 78 o 85 USD (dentro de esa mitad vale 74/85 de ese valor y nunca menos de 60 USD), con la banda de 30 % bajo el precio, A en 15 USD, factor_B en 0,1, 250 niveles y Δ de 3 días, en las seis partidas de H036 (2022-12-20, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 30 combinaciones con 18 semillas (540 corridas). Lo demás es lo de H036: nivel de riesgo 14.',
    'mecanismo': 'En H036 la pérdida máxima de 85, 110 y 130 USD dio 2,07, 1,95 y 1,76 de promedio, o sea que subirla bajaba el puntaje y la ganadora quedó en el borde de 85 USD. La ficha deja 60 USD como piso. Antes de formular esta hipótesis se miró en una semilla (valor final y peor caída en las partidas del 2022-12-20, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01, con A de 15 USD): con 60 USD 21.207 USD y 32 %, 16.105 y 51 %, 10.850 y 70 %, 8.466 y 81 % y 10.896 y 43 %; con 70 USD 20.827 y 33 %, 15.854 y 52 %, 10.486 y 70 %, 1.484 y 81 % y 10.896 y 43 %; con 85 USD 21.092 y 35 %, 16.304 y 53 %, 11.242 y 66 %, 11.298 y 73 % y 9.657 y 38 %. Con una semilla cada número es un indicio y no una medida. Lo que se ve es que 60 USD baja la caída de las dos primeras partidas en 2 a 3 puntos y la sube en las tres últimas en 4 a 8, y que el valor final casi no cambia entre 60 y 85 USD salvo con la partida del 2025-01-02 (8.466 contra 11.298 USD) y la del 2025-07-01 (10.896 contra 9.657 USD). La partida del 2025-01-02 es la que se hunde en la semilla (1.484 USD con 70 USD, y 1.132 y 676 con A de 18 USD y 60 o 85 USD); como en otros activos, no se sabe si es la partida o la semilla. En la misma semilla A de 12 USD dio un valor final de 2 a 12 % menos que 15 USD en las cinco partidas con 60 USD, y A de 18 y 22 USD no mejoró (20.368 y 19.455 USD con la partida del 2022-12-20 contra 21.207 con 15 USD), por eso A queda en 15. La prueba mide pérdida máxima en seis partidas con 18 semillas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'No hay control de A distinto de 15 ni de niveles distintos de 250: la referencia es H036 (3,46, 2,65, 2,15, 1,08, 0,87 y 1,35 por partida con banda de 30 %; 9,829 la mejor de AMZN, H030). Cuenta como mejora una combinación con puntaje sobre 9,829 y 12 compras al año o más. Mirar el promedio por partida y por pérdida máxima (60, 65, 70, 78 y 85 USD), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída (pesa la mitad en el puntaje), el máximo de OA y las compras. Si la ganadora queda en un borde (60 o 85 USD) la siguiente lo pasa; si 60 USD gana, no hay nada más abajo que probar (es el piso de la ficha) y se mira la caída antes de seguir.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 15 USD', 'inicial': 15.0, 'rango': (15.0, 15.0)},
        'factor_b': {'regla': 'Siempre 0,1', 'inicial': 0.1, 'rango': (0.1, 0.1)},
        'perdida_max': {'regla': 'Pérdida máxima fuera de la mitad de arriba del rango visto: 60, 65, 70, 78 o 85 USD; dentro vale 74/85 de ese valor, nunca bajo 60 USD',
                        'inicial': 85.0, 'rango': (60.0, 85.0), 'opciones': [60.0, 65.0, 70.0, 78.0, 85.0]},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Ancho de la banda y fecha de partida: "p30@2024-07-01" es banda de 30 % bajo el precio, sin poner niveles hasta el 2024-07-01. '
                       'El 99,5 % de los niveles va en la banda y el resto parejo, al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 18, 'opciones': ['p30@2022-12-20', 'p30@2023-06-05', 'p30@2024-01-02', 'p30@2024-07-01', 'p30@2025-01-02', 'p30@2025-07-01']},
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
