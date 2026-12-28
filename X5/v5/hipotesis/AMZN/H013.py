HIPOTESIS = {
    'id': 'H013',
    'activo': 'AMZN',
    'compara_con': 'H012',
    'cambio': 'Pérdida máxima en 85, 90 y 95 USD, factor_B en 0,35, 0,5 y 0,65, y qué tan ancha es la banda bajo el precio donde va el '
              '80 % de los niveles (8, 10 o 12 % del precio), todas las combinaciones (27 combinaciones). Los niveles se sortean al '
              'azar y cada combinación corre 20 semillas (540 corridas). Lo demás igual a la ganadora de H012: 250 niveles, A en '
              '6 USD, 20 % de los niveles parejo en todo el rango, regenerados cada 3 días.',
    'mecanismo': 'En H012 la pérdida máxima de 90 USD fue la mejor (promedio de 1,93 con 80, 90, 100, 115 y 140 USD: 0,00, 1,93, 1,67, '
                 '1,35 y 0,85) y 80 USD se rompe: el óptimo está entre 80 y 100. Con 250 niveles la ganadora llega a 153 OA a '
                 'la vez; con 17.000 USD en la cuenta el tope de OA es 0,85 x 17.000 / 90 = 160, o sea que el tope está casi '
                 'pegado. factor_B de 0,5 fue el mejor de 0,5, 0,75 y 1 (1,27, 0,87 y 1,35 de promedio, sin orden claro), y 0,5 '
                 'es el valor más bajo que se probó en AMZN con esta forma, así que se prueba 0,35. El ancho de la banda se fijó '
                 'en 10 % con 180 niveles y una sola grilla (H008): con 250 niveles al azar la mejor banda podría ser otra. '
                 'Ejemplo con el precio en 200 USD: con 10 % la banda va de 180 a 200; con 8 % de 184 a 200 y los 200 niveles '
                 'quedan más apretados, con 12 % de 176 a 200. Se afinan las tres cosas juntas porque las tres cambian cuántas '
                 'OA caben y qué tan rápido salen. No se sabe cuánto es suerte: se mide con 20 semillas.',
    'comprobacion': 'La combinación de pérdida máxima en 90 USD, factor_B en 0,5 y banda del 10 % es la ganadora de H012 (promedio de '
                    '2,39 por semilla con 12 semillas, valor final de 17.148 USD y peor caída de 77 %): tiene que quedar cerca, '
                    'con las mismas 12 primeras semillas. Cuenta como mejora una combinación con puntaje sobre 2,328 y 12 compras '
                    'al año o más. Mirar máximo de OA (el tope de 160 con 17.000 USD), compras, peor caída (pesa la mitad en el '
                    'puntaje) y el 2022 (-2.218 USD en H012). Si la ganadora queda en un borde (pérdida máxima de 85 o de 95, '
                    'factor_B de 0,35 o 0,65, banda de 8 o de 12 %) la siguiente lo pasa.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'factor_B de 0,35, 0,5 o 0,65', 'inicial': 0.5, 'rango': (0.35, 0.65), 'opciones': [0.35, 0.5, 0.65]},
        'perdida_max': {'regla': 'Pérdida máxima de 85, 90 o 95 USD', 'inicial': 90.0, 'rango': (85.0, 95.0),
                        'opciones': [85.0, 90.0, 95.0]},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Niveles al azar: el 80 % en la banda del 8, 10 o 12 % bajo el precio y el 20 % parejo en todo el rango '
                       '(la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 20, 'opciones': ['a08', 'a10', 'a12']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO = 0.8


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    ancho = int(p.d[1:]) / 100
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250 (254 en NVDA H012). Con todo el reparto
    # ocupado por OA no queda ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan
    # fuera siguen abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles)
