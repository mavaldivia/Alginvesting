HIPOTESIS = {
    'id': 'H014',
    'activo': 'GOOGL',
    'compara_con': 'H013',
    'cambio': 'Nivel de riesgo en 14 en vez de 10, o sea un tope de OA de 0,99 en vez de 0,85 veces la cuenta, y se cruzan lo que lo '
              'acompaña: pérdida máxima en 65, 75 y 90 USD, A en 3 y 3,5 USD y la banda bajo el precio donde va el 80 % de los niveles '
              '(10, 12, 15 o 20 % del precio), todas las combinaciones (24 combinaciones). Los niveles se sortean al azar y cada '
              'combinación corre 22 semillas (528 corridas). Lo demás igual a la ganadora de H013: 250 niveles, factor_B en 1, '
              '20 % de los niveles parejo en todo el rango, regenerados cada 7 días.',
    'mecanismo': 'En GOOGL el nivel de riesgo siempre fue 10, y en H001 la pérdida máxima actuó por el tope de OA y no cortando '
                 'posiciones: más valor y más caída vienen juntos porque caben más OA (L004, L008). Ejemplo con la cuenta en 10.000 '
                 'USD y pérdida máxima de 75 USD: con nivel 10 el tope es floor(0,85 x 10.000 / 75) = 113 OA y con nivel 14 es '
                 'floor(0,99 x 10.000 / 75) = 132. Con 250 niveles la ganadora de H013 llega a 195 OA a la vez, así que el tope '
                 'puede estar apretando. El nivel 14 es el techo de la plata real, así que lo que salga aquí sirve. Cambiar el nivel '
                 'mueve el óptimo de la pérdida máxima (con más tope, una pérdida máxima mayor deja las mismas OA), por eso se '
                 'cruza con 65, 75 y 90 USD. La banda del 15 % fue la de mejor promedio en H013 (1,38 contra 1,20 del 12 % y 1,11 del '
                 '10 %) pero la mejor combinación quedó en 10 %: se pasa el borde con 20 %. A en 3,5 USD nunca se probó (3 y 4,5 '
                 'quedaron a 0,04 en H009). No se sabe si el tope era lo que limitaba; el máximo de OA a la vez lo dice. Con 22 '
                 'semillas se ve cuánto es suerte.',
    'comprobacion': 'La combinación de banda del 10 %, A en 3 USD y pérdida máxima en 75 USD con nivel 14 se compara contra la ganadora '
                    'de H013 con nivel 10 (promedio de 2,941 por semilla con 12 semillas, valor final de 16.780 USD y peor caída de '
                    '60,3 %). Cuenta como mejora una combinación con puntaje sobre 2,908 y 12 compras al año o más. Mirar máximo '
                    'de OA (si sigue en unas 195, el tope no era lo que limitaba y el nivel no mueve nada), compras, peor caída (pesa '
                    'la mitad en el puntaje) y el resultado por año. Si la ganadora queda en un borde (banda de 10 o de 20 %, A de 3 '
                    'o de 3,5, pérdida máxima de 65 o de 90) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 3 o 3,5 USD', 'inicial': 3.0, 'rango': (3.0, 3.5), 'opciones': [3.0, 3.5]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 65, 75 o 90 USD', 'inicial': 75.0, 'rango': (65.0, 90.0),
                        'opciones': [65.0, 75.0, 90.0]},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'Niveles al azar: el 80 % en la banda del 10, 12, 15 o 20 % bajo el precio y el 20 % parejo en todo el rango '
                       '(la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 22, 'opciones': ['a10', 'a12', 'a15', 'a20']},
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
