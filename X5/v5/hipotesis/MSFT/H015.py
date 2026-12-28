HIPOTESIS = {
    'id': 'H015',
    'activo': 'MSFT',
    'compara_con': 'H014',
    'cambio': 'Nivel de riesgo en 14 en vez de 10, o sea un tope de OA de 0,99 en vez de 0,85 veces la cuenta, y se cruzan lo que lo acompaña: '
              'pérdida máxima en 200, 230, 270 y 350 USD, A en 9, 12 y 16 USD, la banda bajo el precio donde va el 80 % de los niveles '
              '(10 o 15 % del precio) y 20 o 30 niveles, todas las combinaciones (48 combinaciones). Los niveles se sortean al azar y '
              'cada combinación corre 12 semillas (576 corridas). Lo demás igual a la ganadora de H014: factor_B en 0,2, 20 % de los '
              'niveles parejo en todo el rango, regenerados cada 30 días.',
    'mecanismo': 'En MSFT el nivel de riesgo siempre fue 10. En H014 la pérdida máxima tuvo el óptimo adentro, en 200 USD (150, 200, 270, '
                 '400 y 550 dieron 0,88, 0,94, 0,84, 0,76 y 0,74), con más valor y más caída mientras caben más OA (L011). Con la '
                 'cuenta en 5.547 USD y pérdida máxima de 200 USD, el tope de OA con nivel 10 es floor(0,85 x 5.547 / 200) = 23 y con '
                 'nivel 14 es floor(0,99 x 5.547 / 200) = 27; la ganadora llegó a 18 OA a la vez, así que el tope puede no estar '
                 'pegado todavía. El nivel 14 es el techo de la plata real. Con nivel 14 y 270 USD el tope es 20, el mismo de '
                 'nivel 10 con 230 USD (20): si 270 con nivel 14 da lo mismo que 230 con nivel 10, lo que mueve es el tope y no la '
                 'distancia del stop. A en 9, 12 y 16 USD se cruza porque en H013 A casi no movió (0,82 con 6, 9 y 12) pero con más '
                 'OA a la vez la distancia a la que parte el stop puede pesar más. No se sabe si el puntaje sube; la caída ya está '
                 'en 36,4 % y pesa la mitad.',
    'comprobacion': 'La combinación de pérdida máxima en 200 USD, A en 12 USD, banda del 10 % y 20 niveles con nivel 14 se compara contra la '
                    'ganadora de H014 con nivel 10 (promedio de 1,016 por semilla con 12 semillas, 5.547 USD, peor caída de 36,4 %, '
                    'puntaje 0,993): tiene que quedar con las mismas 12 semillas. Cuenta como mejora una combinación con puntaje '
                    'sobre 0,993 y 12 compras al año o más. Mirar máximo de OA (si sigue en 18, el tope no apretaba), compras, valor '
                    'final y peor caída. Si la ganadora queda en un borde (pérdida máxima de 200 o de 350, A de 9 o de 16, banda de '
                    '10 o de 15 %, 20 o 30 niveles) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '20 o 30 niveles libres, más las OA abiertas (que suman a la lista); al azar dos pueden caer en el mismo '
                       'precio y queda uno', 'inicial': 20, 'rango': (2, 60), 'opciones': [20, 30]},
        'a': {'regla': 'A de 9, 12 o 16 USD', 'inicial': 12.0, 'rango': (9.0, 16.0), 'opciones': [9.0, 12.0, 16.0]},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Pérdida máxima de 200, 230, 270 o 350 USD', 'inicial': 200.0, 'rango': (200.0, 350.0),
                        'opciones': [200.0, 230.0, 270.0, 350.0]},
        'delta_h': {'regla': 'Cada 30 días', 'inicial': 720.0, 'rango': (720.0, 720.0)},
        'd': {'regla': 'Niveles al azar: el 80 % en la banda del 10 o 15 % bajo el precio y el 20 % parejo en todo el rango (la '
                       'semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 12, 'opciones': ['a10', 'a15']},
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
