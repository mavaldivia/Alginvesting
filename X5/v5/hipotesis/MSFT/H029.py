HIPOTESIS = {
    'id': 'H029',
    'activo': 'MSFT',
    'compara_con': 'H028',
    'cambio': 'Se mira Δ entre 10 y 15 días (240, 288, 312, 336 y 360 horas) y factor_B en 0,45, 0,5 o 0,55 (15 combinaciones), porque H023 dejó el óptimo de Δ entre 12 y 15 días sin mirarlo y factor_B de 0,4 y 0,6 dio menos que 0,5 en H027. '
              'Lo demás es la ganadora de H027: pérdida máxima fija de 100 USD, A en 35 USD, 90 niveles al azar con el 80 % en la banda del 10 % bajo el precio, espera de 40 % antes de poner niveles y nivel de riesgo 14. Cada combinación corre 36 semillas (540 corridas).',
    'mecanismo': 'En H023 Δ de 15 y 18 días dio 3,56 y 1,97 (4,03 y 2,40 con 90 niveles) y 20 días dio 1,55 contra 2,29 en H020: baja de golpe sobre 15 días y el máximo queda en 15 días o antes. Bajo 15 días solo se ha medido en una etapa vieja de MSFT (H019, con A de 24 a 32 USD): '
                 'Δ de 7, 10 y 15 días dio 1,63, 1,55 y 1,98, o sea que 10 días baja pero no se probó 12 a 14. Con Δ de 15 días el reloj regenera niveles cada 15 días calendario en la apertura de la sesión; con 12 días hay unas 25 % más regeneraciones. '
                 'factor_B de 0,4, 0,5 y 0,6 dio 3,73, 5,26 y 4,26 en H027 (0,35, 0,5 y 0,7 dio 2,86, 4,80 y 3,70 en H026): 0,5 queda adentro y 0,45 y 0,55 no se han probado. '
                 'No se sabe si Δ de 15 días está sobre un borde de un precipicio (18 días rompe) o si 12 a 14 días suben o bajan un poco; es un camino de precios y la espera de 40 % parte el 2022-09-20.',
    'comprobacion': 'La combinación de Δ de 15 días y factor_B en 0,5 es la ganadora de H027 y H028 otra vez (5,455; 22.013 USD, peor caída de 36,9 %; el promedio de sus 54 semillas fue 5,506) y tiene que dar parecido con 36 semillas. Cuenta como mejora una combinación con puntaje sobre 5,455 y 12 compras al año o más. '
                    'Mirar el promedio por Δ (10, 12, 13, 14 y 15 días) y por factor_B (0,45, 0,5 y 0,55), la peor caída (pesa la mitad en el puntaje), el máximo de OA, las compras y las corridas quemadas. '
                    'Si la ganadora queda en un borde (Δ de 10 o 15 días, factor_B de 0,45 o 0,55) la siguiente lo pasa; si 15 días queda arriba de 12 a 14, Δ de 15 días queda como el máximo.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 90 niveles libres, más las OA abiertas', 'inicial': 90, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 35 USD', 'inicial': 35.0, 'rango': (35.0, 35.0)},
        'factor_b': {'regla': 'factor_B de 0,45, 0,5 o 0,55', 'inicial': 0.5, 'rango': (0.45, 0.55), 'opciones': [0.45, 0.5, 0.55]},
        'perdida_max': {'regla': 'Pérdida máxima fija de 100 USD', 'inicial': 100.0, 'rango': (100.0, 100.0)},
        'delta_h': {'regla': 'Cada 10, 12, 13, 14 o 15 días', 'inicial': 360.0, 'rango': (240.0, 360.0), 'opciones': [240.0, 288.0, 312.0, 336.0, 360.0]},
        'd': {'regla': 'Niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo, y espera de 40 % antes de poner niveles (el rango visto tiene '
                       'que llegar al 40 % del precio); la semilla fija el sorteo',
              'azar': True, 'semilla': 0, 'semillas': 36},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = 0.10
PESO = 0.8
ESPERA = 0.40


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.niveles and (e.maximo - e.minimo) / e.precio < ESPERA:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles)
