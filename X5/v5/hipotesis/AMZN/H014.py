HIPOTESIS = {
    'id': 'H014',
    'activo': 'AMZN',
    'compara_con': 'H013',
    'cambio': 'factor_B en 0,15, 0,25 y 0,35, pérdida máxima en 83, 85 y 88 USD y A en 4,5, 6 y 8 USD, todas las combinaciones (27 '
              'combinaciones). Los niveles se sortean al azar y cada combinación corre 20 semillas (540 corridas). Lo demás igual a '
              'la ganadora de H013: 250 niveles con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo en todo el rango, '
              'regenerados cada 3 días.',
    'mecanismo': 'En H013 la ganadora quedó en dos bordes a la vez: factor_B en 0,35 (lo más bajo que se probó) y pérdida máxima en 85 '
                 'USD. El promedio por opción bajó parejo en las dos: factor_B de 0,35, 0,5 y 0,65 dio 1,80, 1,70 y 1,66, y pérdida '
                 'máxima de 85, 90 y 95 dio 1,79, 1,70 y 1,67. Por eso se pasa el borde de factor_B con 0,25 y 0,15. La pérdida máxima '
                 'es distinta: por debajo de 85 se rompe (80 USD dio 0,00 en H012 y 70 USD dio -1,61 en H011), así que no se baja de '
                 '83 y se mide cuánto falta para el precipicio. A se fijó en 6 USD desde H011 y nunca se movió con 250 niveles ni con '
                 'pérdida máxima de 85 a 100 (L006 la movió con pérdida máxima de 1.200). Ejemplo con A de 6 USD: con factor_B de 0,35, '
                 'B es 2,1 y el primer stop queda 3,9 USD sobre el precio de compra; con 0,15, B es 0,9 y queda 5,1 sobre la compra; '
                 'con A de 8 y factor_B de 0,25, B es 2 y queda 6. Más ganancia asegurada por OA, pero la OA sale antes si el precio '
                 'sube y baja. No se sabe por qué bajo 85 USD de pérdida máxima se rompe; solo que se rompe. Se miden 20 semillas '
                 'para ver cuánto es suerte.',
    'comprobacion': 'La combinación de factor_B en 0,35, pérdida máxima en 85 USD y A en 6 USD es la ganadora de H013 (promedio de 2,655 por '
                    'semilla con 20 semillas, valor final de 18.621 USD y peor caída de 81,5 %): tiene que quedar igual con las mismas '
                    '20 semillas. Cuenta como mejora una combinación con puntaje sobre 2,617 y 12 compras al año o más. Mirar máximo '
                    'de OA (con la cuenta en 17.000 USD y pérdida máxima de 85 USD el tope es 170), compras, peor caída (pesa la mitad '
                    'en el puntaje) y el 2022. Si alguna combinación con pérdida máxima de 83 da 0,00 o negativo, el precipicio está '
                    'entre 83 y 85. Si la ganadora queda en un borde (factor_B de 0,15, pérdida máxima de 88, A de 4,5 u 8) la '
                    'siguiente lo pasa.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 4,5, 6 u 8 USD', 'inicial': 6.0, 'rango': (4.5, 8.0), 'opciones': [4.5, 6.0, 8.0]},
        'factor_b': {'regla': 'factor_B de 0,15, 0,25 o 0,35', 'inicial': 0.35, 'rango': (0.15, 0.35), 'opciones': [0.15, 0.25, 0.35]},
        'perdida_max': {'regla': 'Pérdida máxima de 83, 85 u 88 USD', 'inicial': 85.0, 'rango': (83.0, 88.0),
                        'opciones': [83.0, 85.0, 88.0]},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Niveles al azar: el 80 % en la banda del 10 % bajo el precio y el 20 % parejo en todo el rango (la semilla '
                       'fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 20},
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
