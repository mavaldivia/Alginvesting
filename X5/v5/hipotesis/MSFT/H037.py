import pandas as pd

HIPOTESIS = {
    'id': 'H037',
    'activo': 'MSFT',
    'compara_con': 'H036',
    'cambio': 'Se prueba cuántos niveles se reparten (90, 120 o 150) cruzado con cada cuánto se regeneran (13 o 20 días), con la banda de 40 % bajo el precio (80 % de los niveles en ella) y A en 38 USD, en las seis partidas de H036 (2022-09-20, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 36 combinaciones con 15 semillas (540 corridas). '
              'Lo demás es lo de H036: factor_B en 0,5, pérdida máxima de 100 USD y nivel de riesgo 14.',
    'mecanismo': 'En H036 el puntaje subió con el número de niveles (0,94, 1,04 y 1,37 con 30, 45 y 90) y Δ de 13 días quedó sobre 7 y 28 (1,19 contra 1,02 y 1,14), o sea que 90 niveles era el borde de arriba y 13 días quedó entre los dos. '
                 'Antes de formular esta hipótesis se miró en una semilla (con A de 38 USD y banda de 40 %, valor final en las partidas del 2022-09-20, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01): con 90 niveles 11.850, 9.162, 8.244, 7.759 y 3.352 USD; con 150 niveles 19.084, 8.970, 6.032, 7.279 y 1.253 USD; con 250 niveles 28.821, 1.397, 1.197, 2.426 y 1.524 USD. '
                 'Con una semilla cada número es un indicio y no una medida; lo que se ve es que con más niveles la partida del 2022 sube y las tardías bajan: el puntaje de H036 por partida con 90 niveles en promedio era 1,78, 1,41, 1,27, 1,11, 0,95 y 0,18. '
                 'En otra comprobación con Δ de 28 días y 90 niveles el valor final fue de 10.232, 8.359, 8.779, 6.518 y 2.263 USD, parecido al de 13 días en las partidas del medio. '
                 'Después del 2025-07-01 el precio de MSFT llega a un máximo de 561 USD y a un mínimo de 349 USD (371 USD a fines de marzo del 2026), y no se sabe si es esa baja lo que deja la partida del 2025-07-01 cerca de cero; en una semilla pausar los niveles (6 en vez de 90) cuando el precio está 15 o 25 % bajo el máximo visto no ayudó (valor final menor en las cinco partidas, y la caída de la última de 72 a 57 y 65 %). '
                 'La prueba mide niveles y Δ en seis partidas con 15 semillas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'No hay control de 90 niveles con Δ de 13 días y banda de 40 % fuera de la propia combinación: la referencia es H036 (1,78, 1,41, 1,27, 1,11, 0,95 y 0,18 por partida, promedio sobre niveles y Δ). Cuenta como mejora una combinación con puntaje sobre 6,120 y 12 compras al año o más. '
                    'Mirar el promedio por partida, por niveles (90, 120 y 150) y por Δ (13 y 20 días), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída y las compras. '
                    'Si la ganadora queda en un borde (150 niveles, Δ de 20 días) la siguiente lo pasa; si 90 niveles sigue ganando, el número de niveles queda descartado como palanca para las partidas tardías de MSFT.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '90, 120 o 150 niveles libres, más las OA abiertas', 'inicial': 90, 'rango': (2, 250), 'opciones': [90, 120, 150]},
        'a': {'regla': 'Siempre 38 USD', 'inicial': 38.0, 'rango': (38.0, 38.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 100 USD', 'inicial': 100.0, 'rango': (100.0, 100.0)},
        'delta_h': {'regla': 'Cada 13 o 20 días', 'inicial': 312.0, 'rango': (312.0, 480.0), 'opciones': [312.0, 480.0]},
        'd': {'regla': 'Banda y fecha de partida: "b40_w80@2024-07-01" es banda de 40 % bajo el precio con 80 % de los niveles en ella y el resto parejo, sin poner niveles hasta el 2024-07-01. '
                       'Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 15, 'opciones': ['b40_w80@2022-09-20', 'b40_w80@2023-06-05', 'b40_w80@2024-01-02', 'b40_w80@2024-07-01', 'b40_w80@2025-01-02', 'b40_w80@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    regla, fecha = p.d.split('@')
    ancho_txt, peso_txt = regla.split('_')
    ancho = int(ancho_txt[1:]) / 100
    peso = int(peso_txt[1:]) / 100
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles)
