HIPOTESIS = {
    'id': 'H015',
    'activo': 'AMZN',
    'compara_con': 'H014',
    'cambio': 'Nivel de riesgo en 5 en vez de 10, o sea un tope de OA de 0,675 en vez de 0,85 veces la cuenta, y la pérdida máxima en 68, 75, '
              '85 y 95 USD, A en 6 y 8 USD y factor_B en 0,35 y 0,5, todas las combinaciones (16 combinaciones). Los niveles son los de '
              'la ganadora de H014: 250 al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo, regenerados cada 3 '
              'días. Cada combinación corre 34 semillas (544 corridas).',
    'mecanismo': 'En AMZN el nivel de riesgo siempre fue 10. La ganadora llega a 155 OA a la vez, y con la cuenta en 17.000 USD y pérdida máxima '
                 'de 85 USD el tope es floor(0,85 x 17.000 / 85) = 170: está casi pegado. La pérdida máxima tiene un precipicio entre 83 '
                 'y 85 USD (con 83 USD el puntaje promedio cae a 0,82; con 80 dio 0,00 en H012 y con 70 dio -1,61 en H011), y no se '
                 'sabe si el precipicio es de la distancia del stop o del tope de OA: con menos pérdida máxima caben más OA, y en L004 '
                 'las 12 OA del primer día llenaban el tope hasta 2024. Ejemplo: con nivel 5 y pérdida máxima de 68 USD el tope '
                 'con 17.000 USD es floor(0,675 x 17.000 / 68) = 168, casi el mismo que el de nivel 10 con 85 USD (170); con '
                 'la cuenta en 3.000 USD es 29 contra 30. Si con nivel 5 la pérdida máxima de 68 USD no se rompe, el precipicio es '
                 'del tope y no de la distancia del stop. Con 75 USD el tope a 17.000 USD es 153. Con nivel 5 y 85 USD baja a 135 y se '
                 'espera menos valor y menos caída (la ganadora de H014 tiene 81,5 %); no se sabe cuánto pesa cada uno en el puntaje. '
                 'A en 8 USD se cruza porque en H014 fue la mejor de A cuando la pérdida máxima era 83 (1,99 contra 0,29 y 0,17), '
                 'y factor_B en 0,5 porque 0,35, 0,5 y 0,65 dieron 1,80, 1,70 y 1,66 en H013. Con 34 semillas se ve cuánto es '
                 'suerte.',
    'comprobacion': 'La combinación de pérdida máxima en 85 USD, A en 6 USD y factor_B en 0,35 con nivel 5 se compara contra la misma de H014 '
                    'con nivel 10 (promedio de 2,655 por semilla con 20 semillas, 18.621 USD y peor caída de 81,5 %), con las mismas 20 '
                    'primeras semillas. Cuenta como mejora una combinación con puntaje sobre 2,617 y 12 compras al año o más. Mirar '
                    'máximo de OA (el tope teórico de cada pérdida máxima), compras, peor caída (pesa la mitad en el puntaje), si '
                    'las combinaciones con 68 y 75 USD se rompen (puntaje bajo 1 o cuenta quemada) y el 2022. Si la ganadora queda en '
                    'un borde (pérdida máxima de 68 o de 95, A de 6 o de 8, factor_B de 0,35) la siguiente lo pasa.',
    'nivel_riesgo': 5,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 6 u 8 USD', 'inicial': 6.0, 'rango': (6.0, 8.0), 'opciones': [6.0, 8.0]},
        'factor_b': {'regla': 'factor_B de 0,35 o 0,5', 'inicial': 0.35, 'rango': (0.35, 0.5), 'opciones': [0.35, 0.5]},
        'perdida_max': {'regla': 'Pérdida máxima de 68, 75, 85 o 95 USD', 'inicial': 85.0, 'rango': (68.0, 95.0),
                        'opciones': [68.0, 75.0, 85.0, 95.0]},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Niveles al azar: el 80 % en la banda del 10 % bajo el precio y el 20 % parejo en todo el rango (la semilla '
                       'fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 34},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.10
PESO = 0.8


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250 (254 en NVDA H012). Con todo el reparto
    # ocupado por OA no queda ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan
    # fuera siguen abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles)
