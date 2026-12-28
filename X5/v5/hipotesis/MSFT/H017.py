HIPOTESIS = {
    'id': 'H017',
    'activo': 'MSFT',
    'compara_con': 'H015',
    'cambio': 'Sin regla de posición (en H016 no sirvió): vuelve el tope de OA fijo de H015 y se mueven sus cuatro números a la vez alrededor de la '
              'ganadora: A en 12, 16 y 20 USD, 20, 30 y 40 niveles, pérdida máxima en 180, 200 y 220 USD y factor_B en 0,2 y 0,5, todas '
              'las combinaciones (54 combinaciones). Nivel de riesgo en 14. Los niveles son los de H015: al azar con el 80 % en la banda '
              'del 10 % bajo el precio y el 20 % parejo, regenerados cada 30 días. Cada combinación corre 12 semillas (648 corridas).',
    'mecanismo': 'La ganadora de H015 quedó en tres bordes a la vez (A en 16, 30 niveles, pérdida máxima de 200 USD; 1,109, 6.658 USD, peor '
                 'caída de 47,1 %), pero los promedios por opción no suben hacia esos bordes: A de 9, 12 y 16 USD dio 0,91, 0,95 y 0,93, y '
                 '20 y 30 niveles dio 0,94 y 0,92. Eso sugiere que la ganadora es una combinación angosta, con un camino de precios y '
                 '12 semillas (L012). Con la pérdida máxima el óptimo estaba entre 150 y 230 USD (150, 200 y 270 dieron 0,88, 0,94 y 0,84 '
                 'en H014 y 200, 230, 270 y 350 dieron 1,05, 0,99, 0,90 y 0,78 en H015), así que se prueba 180 y 220 alrededor de 200. '
                 'Ejemplo con la cuenta en 6.936 USD y nivel 14: con 200 USD el tope de OA es floor(0,99 x 6.936 / 200) = 34, con 180 USD '
                 '38 y con 220 USD 31; la ganadora llegó a 25 OA a la vez, así que el tope casi no aprieta. factor_B en 0,5 porque con 6 '
                 'niveles casi no movía nada (0,857 con 0,2 y 0,843 con 0,5, L007), pero con A en 16 USD el valor de B pasa de 3,2 a 8 '
                 'USD y no se sabe qué pasa con 30 niveles. La mejor hasta ahora (H016, 1,210) usó una regla de posición que en promedio '
                 'ganaba +0,016 sobre la fija, así que esta hipótesis solo puede superarla si la fija tiene un óptimo mejor que el de '
                 'H015.',
    'comprobacion': 'La combinación de A en 16 USD, 30 niveles, pérdida máxima de 200 USD y factor_B en 0,2 es la ganadora de H015 otra vez '
                    '(promedio de 1,137 por semilla con 12 semillas, 6.658 USD, peor caída de 47,1 %, puntaje 1,109): tiene que dar lo '
                    'mismo con las mismas semillas. Cuenta como mejora una combinación con puntaje sobre 1,210 (la mejor de MSFT, H016) '
                    'y 12 compras al año o más; sobre 1,109 es mejor que la fija de H015. Mirar el promedio por A, por N, por pérdida '
                    'máxima y por factor_B: si ninguno sube hacia un lado, la mejor es suerte de elegir entre 54. Mirar el resultado por '
                    'año (2022 en -598 USD), peor caída, máximo de OA y desvío entre semillas. Si la ganadora queda en un borde (A de 12 o '
                    'de 20, 20 o 40 niveles, 180 o 220 USD, factor_B de 0,5) la siguiente lo pasa; factor_B en 0,2 es el piso de lo probado.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '20, 30 o 40 niveles libres, más las OA abiertas (que suman a la lista); al azar dos pueden caer en el mismo precio '
                       'y queda uno', 'inicial': 30, 'rango': (2, 60), 'opciones': [20, 30, 40]},
        'a': {'regla': 'A de 12, 16 o 20 USD', 'inicial': 16.0, 'rango': (12.0, 20.0), 'opciones': [12.0, 16.0, 20.0]},
        'factor_b': {'regla': 'factor_B de 0,2 o 0,5', 'inicial': 0.2, 'rango': (0.2, 0.5), 'opciones': [0.2, 0.5]},
        'perdida_max': {'regla': 'Pérdida máxima de 180, 200 o 220 USD', 'inicial': 200.0, 'rango': (180.0, 220.0),
                        'opciones': [180.0, 200.0, 220.0]},
        'delta_h': {'regla': 'Cada 30 días', 'inicial': 720.0, 'rango': (720.0, 720.0)},
        'd': {'regla': 'Niveles al azar: el 80 % en la banda del 10 % bajo el precio y el 20 % parejo en todo el rango (la semilla fija '
                       'el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 12, 'opciones': ['a10']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = 0.10
PESO = 0.8


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles)
