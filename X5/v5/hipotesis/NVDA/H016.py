HIPOTESIS = {
    'id': 'H016',
    'activo': 'NVDA',
    'compara_con': 'H012',
    'cambio': 'Nivel de riesgo en 25 en vez de 10, o sea un tope de OA de 1,375 en vez de 0,85 veces la cuenta, y se cruzan los parámetros '
              'que lo acompañan: pérdida máxima en 40, 50, 65 y 80 USD, A en 5, 6 y 8 USD y factor_B en 0,7 y 1, todas las '
              'combinaciones (24 combinaciones). Los niveles son los de H012: 250 al azar con el 80 % en la banda del 8 % bajo el '
              'precio y el 20 % parejo, regenerados cada 24 horas. Cada combinación corre 22 semillas (528 corridas).',
    'mecanismo': 'En NVDA el nivel de riesgo nunca se movió: siempre 10. El tope de OA es nivel x cuenta / pérdida máxima: con la cuenta '
                 'en 3.000 USD y pérdida máxima de 50 USD, el tope con nivel 10 es floor(0,85 x 3.000 / 50) = 51 OA, y con nivel '
                 '25 es floor(1,375 x 3.000 / 50) = 82. La cuenta parte con 3.000 USD y llega a más de 30.000, y la mejor llega '
                 'a 254 a 270 OA a la vez con tope teórico de 500 a 600 al final, así que el tope solo aprieta los primeros años, '
                 'cuando la cuenta es chica: 2022 y 2023 dieron -885 y +3.405 USD en H012, contra +11.992 en 2024. Ejemplo: con '
                 'más tope al inicio caben 31 OA más y las ganancias de 2023 se reinvierten antes; lo que se arriesga es una '
                 'caída más grande en las bajas (la peor de H012 es 42,3 %) y que el techo de 14 de la plata real queda '
                 'pasado. La pérdida máxima también mueve el tope (más baja, más OA caben), y A y factor_B se cruzan porque '
                 'cambian cuánto tardan las OA en salir. En H010 de ANT y en GOOGL, AMZN y NVDA más valor venía con más caída: '
                 'no se sabe qué pasa con el puntaje en NVDA. Con 22 semillas se ve cuánto es suerte.',
    'comprobacion': 'La combinación de A en 6 USD, factor_B en 1 y pérdida máxima en 50 USD con nivel 25 se compara contra la ganadora de '
                    'H012 con nivel 10 (promedio de 2,960 por semilla, 32.012 USD y peor caída de 42,3 %). Cuenta como mejora '
                    'una combinación con puntaje sobre 2,902 y 12 compras al año o más. Mirar máximo de OA, compras, peor caída '
                    '(pesa la mitad en el puntaje), el resultado por año (si la mejora viene de 2022 y 2023, es el tope) y el '
                    'desvío entre semillas. Si la ganadora queda en un borde (pérdida máxima de 40 o de 80, A de 5 o de 8, '
                    'factor_B de 0,7) la siguiente lo pasa; factor_B de 1 es el tope. Si la mejor tiene nivel sobre 14, el '
                    'análisis lo dice: ese es el techo de plata real.',
    'nivel_riesgo': 25,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 5, 6 o 8 USD', 'inicial': 6.0, 'rango': (5.0, 8.0), 'opciones': [5.0, 6.0, 8.0]},
        'factor_b': {'regla': 'factor_B de 0,7 o 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (0.7, 1.0),
                     'opciones': [0.7, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima de 40, 50, 65 o 80 USD', 'inicial': 50.0, 'rango': (40.0, 80.0),
                        'opciones': [40.0, 50.0, 65.0, 80.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Niveles al azar: el 80 % en la banda del 8 % bajo el precio y el 20 % parejo en todo el rango (la semilla '
                       'fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 22},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.08
PESO = 0.8


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250 (254 en H012). Con todo el reparto ocupado por
    # OA no queda ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen
    # abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles)
