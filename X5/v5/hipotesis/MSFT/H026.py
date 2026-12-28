HIPOTESIS = {
    'id': 'H026',
    'activo': 'MSFT',
    'compara_con': 'H025',
    'cambio': 'Se baja y se sube la pérdida máxima alrededor de los 140 USD de la ganadora (110, 120, 130, 140 y 160 USD) y se mueve factor_B (0,35, 0,5 y 0,7), que no se tocaba desde H017, con A en 35 o 36 USD '
              '(30 combinaciones). Lo demás es la ganadora de H025: espera de 40 % antes de poner niveles, 90 niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo, Δ de 15 días y nivel de riesgo 14. '
              'Cada combinación corre 24 semillas (720 corridas).',
    'mecanismo': 'En la mejor corrida de H025 el tope de OA es floor(0,99 x cuenta / pérdida máxima) y vale en mediana 21, 37, 60, 110 y 114 en 2022 a 2026, con un máximo de OA de 20, 35, 59, 61 y 80: en 2022 a 2024 las OA llegan al tope '
                 '(el 3,8 % de las horas en el tope y el 9,9 % sobre el 90 % del tope) y en 2025 y 2026 no, porque la cuenta ya creció. Con 110 USD de pérdida máxima el tope sería 27, 47 y 76 en 2022, 2023 y 2024, en vez de 21, 37 y 60. '
                 'En H023, con 90 niveles, la pérdida máxima de 140, 160 y 180 USD dio 3,27, 3,32 y 3,06, y en H025 con A en 36 USD 4,20 con 140 contra 3,33 con 180: de 160 a 180 baja, y bajo 140 no se ha probado con la espera. '
                 'factor_B se fijó en 0,5 en H017 mezclado con otros cambios y no se ha movido desde entonces con la espera y los 90 niveles; con 6 niveles (H009) no movía nada, pero ahí había 76 compras en todo el periodo y ahora hay unas 535. '
                 'No se sabe si más tope en los años de cuenta chica compra más o solo suma OA cerca del máximo (que en MSFT fue lo que causaba la caída, H002). Es un camino de precios y la espera de 40 % parte el 2022-09-20, después de la caída de 2022.',
    'comprobacion': 'La combinación de A en 35 USD, pérdida máxima de 140 USD y factor_B en 0,5 es la ganadora de H025 otra vez (4,398; 18.685 USD, peor caída de 44,4 %; el promedio de sus 24 semillas fue 4,502) y tiene que dar parecido con las nuevas 24 semillas. '
                    'Cuenta como mejora una combinación con puntaje sobre 4,398 y 12 compras al año o más. Mirar el promedio por pérdida máxima (110, 120, 130, 140 y 160 USD) y por factor_B, la peor caída (pesa la mitad en el puntaje), el máximo de OA, las corridas quemadas y el resultado por año '
                    '(con más tope, 2022 a 2024). Si la ganadora queda en un borde (110 o 160 USD, factor_B de 0,35 o 0,7) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 90 niveles libres, más las OA abiertas', 'inicial': 90, 'rango': (2, 250)},
        'a': {'regla': 'A de 35 o 36 USD', 'inicial': 35.0, 'rango': (35.0, 36.0), 'opciones': [35.0, 36.0]},
        'factor_b': {'regla': 'factor_B de 0,35, 0,5 o 0,7', 'inicial': 0.5, 'rango': (0.35, 0.7), 'opciones': [0.35, 0.5, 0.7]},
        'perdida_max': {'regla': 'Pérdida máxima de 110, 120, 130, 140 o 160 USD', 'inicial': 140.0, 'rango': (110.0, 160.0),
                        'opciones': [110.0, 120.0, 130.0, 140.0, 160.0]},
        'delta_h': {'regla': 'Cada 15 días', 'inicial': 360.0, 'rango': (360.0, 360.0)},
        'd': {'regla': 'Niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo, y espera de 40 % antes de poner niveles (el rango visto tiene '
                       'que llegar al 40 % del precio); la semilla fija el sorteo',
              'azar': True, 'semilla': 0, 'semillas': 24},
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
