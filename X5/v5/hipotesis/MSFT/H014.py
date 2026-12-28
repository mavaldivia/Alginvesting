HIPOTESIS = {
    'id': 'H014',
    'activo': 'MSFT',
    'compara_con': 'H013',
    'cambio': 'Pérdida máxima en 150, 200, 270, 400 y 550 USD, qué tan ancha es la banda bajo el precio donde va el 80 % de los niveles '
              '(10, 15 o 20 % del precio) y cuántos niveles (12, 20 o 40), todas las combinaciones (45 combinaciones). Los '
              'niveles se sortean al azar y cada combinación corre 12 semillas (540 corridas). Lo demás igual a la ganadora de '
              'H013: A en 12 USD, factor_B en 0,2, 20 % de los niveles parejo en todo el rango, regenerados cada 30 días.',
    'mecanismo': 'En MSFT la pérdida máxima no se movió desde H006, cuando eran 2 niveles y el tope de OA no se tocaba (L005). Con 20 '
                 'niveles en la banda las OA llegan a 14 a la vez en la ganadora de H013, y el tope de OA con la cuenta en 4.720 USD y '
                 'pérdida máxima de 270 USD es floor(0,85 x 4.720 / 270) = 14: el tope está pegado. Con 150 USD sería 26, con '
                 '400 USD 10 y con 550 USD 7. En L004 la caída de MSFT venía de OA compradas cerca del máximo y que quedaban '
                 'abiertas, así que más tope puede dar más valor y más caída juntos, como en GOOGL, y menos tope lo contrario. '
                 'Se cruza con la banda y N porque cambian cuántas OA hay y a qué distancia del precio: en H013 el promedio por '
                 'banda fue 0,77, 0,85, 0,86 y 0,83 para 5, 10, 15 y 25 %, y por N 0,81, 0,82, 0,84 y 0,82 para 6, 8, 12 y 20, así que '
                 '20 no es un borde claro, pero 40 niveles nunca se probó con la banda. No se sabe si el puntaje sube; con 12 '
                 'semillas se ve cuánto es suerte.',
    'comprobacion': 'La combinación de pérdida máxima en 270 USD, banda del 15 % y 20 niveles es la ganadora de H013 (promedio de 0,905 por '
                    'semilla con 10 semillas, 4.720 USD y peor caída de 27,6 %): tiene que quedar cerca, con las mismas 10 primeras '
                    'semillas. Cuenta como mejora una combinación con puntaje sobre 0,895 y 12 compras al año o más. Mirar máximo de OA '
                    '(el tope teórico de cada pérdida máxima), compras, valor final y peor caída. Si la ganadora queda en un borde '
                    '(pérdida máxima de 150 o de 550, banda de 10 o de 20 %, 12 o 40 niveles) la siguiente lo pasa.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': '12, 20 o 40 niveles libres, más las OA abiertas (que suman a la lista); al azar dos pueden caer en el mismo '
                       'precio y queda uno', 'inicial': 20, 'rango': (2, 60), 'opciones': [12, 20, 40]},
        'a': {'regla': 'Siempre 12 USD', 'inicial': 12.0, 'rango': (12.0, 12.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Pérdida máxima de 150, 200, 270, 400 o 550 USD', 'inicial': 270.0, 'rango': (150.0, 550.0),
                        'opciones': [150.0, 200.0, 270.0, 400.0, 550.0]},
        'delta_h': {'regla': 'Cada 30 días', 'inicial': 720.0, 'rango': (720.0, 720.0)},
        'd': {'regla': 'Niveles al azar: el 80 % en la banda del 10, 15 o 20 % bajo el precio y el 20 % parejo en todo el rango (la '
                       'semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 12, 'opciones': ['a10', 'a15', 'a20']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

PESO = 0.8


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    ancho = int(p.d[1:]) / 100
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles)
