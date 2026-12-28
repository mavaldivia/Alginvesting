HIPOTESIS = {
    'id': 'H017',
    'activo': 'NVDA',
    'compara_con': 'H016',
    'cambio': 'Nivel de riesgo en 14 en vez de 25 (el techo de la plata real), A en 8, 10, 12 y 15 USD, factor_B en 0,4, 0,55 y 0,7 y '
              'pérdida máxima en 45, 50 y 58 USD, todas las combinaciones (36 combinaciones). Los niveles son los de H016: 250 al '
              'azar con el 80 % en la banda del 8 % bajo el precio y el 20 % parejo, regenerados cada 24 horas. Cada combinación '
              'corre 15 semillas (540 corridas).',
    'mecanismo': 'La ganadora de H016 (A en 8, factor_B en 0,7, pérdida máxima en 50 USD) quedó en el borde de A (5, 6 y 8 dieron 2,20, '
                 '2,71 y 2,82) y en el borde de abajo de factor_B (0,7 y 1 dieron 2,45 y 2,71 de promedio, pero la mejor combinación '
                 'usa 0,7). Con A en 8 y factor_B en 0,7, B es 5,6 USD; con A en 6 y factor_B en 1 (la de H012), B es 6: lo que cambia '
                 'es A, la distancia a la que parte el stop sobre la compra (2,4 USD contra 0). Ejemplo: con A en 12 y factor_B '
                 'en 0,4, B es 4,8 y el primer stop queda 7,2 USD sobre la compra; con A en 10 y factor_B en 0,55, B es 5,5 y '
                 'queda 4,5. Se prueba si seguir subiendo A y bajando factor_B, que dejan a B casi igual, mejora o no. '
                 'La pérdida máxima de 50 USD tuvo el óptimo adentro (40, 50, 65 y 80 dieron 2,59, 2,84, 2,77 y 2,11) y se afina '
                 'con 45 y 58. H016 usó el nivel de riesgo 25, que pasa el techo de 14 de la plata real, y mostró que el '
                 'tope de OA no era lo que limitaba (máximo de 225 a 279 OA a la vez); con nivel 14 el tope con la cuenta en '
                 '3.000 USD y pérdida máxima de 50 USD es floor(0,99 x 3.000 / 50) = 59 OA y con 25 sería 82, así que al '
                 'comienzo puede apretar. No se sabe cuánto de la mejora de H016 venía del nivel 25 y cuánto de A y factor_B.',
    'comprobacion': 'La combinación de A en 8, factor_B en 0,7 y pérdida máxima en 50 USD con nivel 14 se compara contra la misma de H016 con '
                    'nivel 25 (promedio de 3,181 por semilla con 22 semillas, 33.603 USD y peor caída de 41,8 %) y contra H012 con '
                    'nivel 10 (2,902). Cuenta como mejora una combinación con puntaje sobre 3,136 y 12 compras al año o más; si solo '
                    'supera 2,902 es la mejor de NVDA con nivel 14 o menos (la de H016 pasa el techo). Mirar máximo de OA, compras, '
                    'peor caída (pesa la mitad en el puntaje) y el resultado por año. Si la ganadora queda en un borde (A de 8 o de '
                    '15, factor_B de 0,4, pérdida máxima de 45 o de 58) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 8, 10, 12 o 15 USD', 'inicial': 8.0, 'rango': (8.0, 15.0), 'opciones': [8.0, 10.0, 12.0, 15.0]},
        'factor_b': {'regla': 'factor_B de 0,4, 0,55 o 0,7', 'inicial': 0.7, 'rango': (0.4, 0.7), 'opciones': [0.4, 0.55, 0.7]},
        'perdida_max': {'regla': 'Pérdida máxima de 45, 50 o 58 USD', 'inicial': 50.0, 'rango': (45.0, 58.0),
                        'opciones': [45.0, 50.0, 58.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Niveles al azar: el 80 % en la banda del 8 % bajo el precio y el 20 % parejo en todo el rango (la semilla '
                       'fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 15},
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
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250 (254 en H012, 279 en H016). Con todo el
    # reparto ocupado por OA no queda ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que
    # quedan fuera siguen abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles)
