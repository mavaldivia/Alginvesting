HIPOTESIS = {
    'id': 'H012',
    'activo': 'AMZN',
    'compara_con': 'H011',
    'cambio': 'Pérdida máxima en 80, 90, 100, 115 y 140 USD, factor_B en 0,5, 0,75 y 1, y cuántos niveles hay (180, 220 o 250), todas las '
              'combinaciones (45 combinaciones). Los niveles se sortean al azar dentro de la forma de H011 (el 80 % en la banda del '
              '10 % bajo el precio y el 20 % parejo) y cada combinación corre 12 semillas (540 corridas). Lo demás igual a la '
              'ganadora de H011: A en 6 USD, regenerados cada 3 días.',
    'mecanismo': 'En H011 la pérdida máxima de 100 USD dio 14.144 USD y 1,845 de puntaje, y la de 70 se rompió (-1,610): el pico es '
                 'angosto y falta mirar entre 70 y 140 (L008). Lo que la pérdida máxima hace es fijar el tope de OA (0,85 x cuenta / '
                 'pérdida máxima) y cuánto se pierde al cortar. Ejemplo con la cuenta en 14.000 USD: con 100 USD caben 119 OA a la '
                 'vez, con 80 USD 148 y con 140 USD 85. N también es un tope de OA, así que con 114 OA a la vez la grilla de 180 '
                 'niveles ya se acerca a su límite, y 220 o 250 lo corren. factor_B se movió en H002 a 0,5 y no se tocó más, y con '
                 'más OA abiertas la salida por trailing pesa más. Las tres cosas cambian cuántas OA hay abiertas y cuánto '
                 'tardan en salir, por eso se cruzan. Con niveles al azar y 12 semillas por combinación se ve cuánto del pico '
                 'de H011 es de la grilla: el resultado de AMZN depende del primer día de 2022 y se vio con un solo reparto de '
                 'niveles. No se sabe cuánto es suerte.',
    'comprobacion': 'La combinación de pérdida máxima en 100 USD, factor_B en 0,5 y 180 niveles es la ganadora de H011 (14.144 USD, peor '
                    'caída de 69,5 % y puntaje 1,845); con azar debería quedar cerca, y si el promedio cae a menos de la mitad, '
                    'el valor de H011 era de esa grilla. Cuenta como mejora una combinación con puntaje sobre 1,845 y 12 compras '
                    'al año o más. Mirar máximo de OA, compras, peor caída (pesa la mitad en el puntaje) y el 2022 (-1.984 USD en '
                    'H011). Si la ganadora queda en un borde (pérdida máxima de 80 o de 140 USD) la siguiente lo pasa; factor_B '
                    'de 1 y N de 250 son topes y ahí se quedan.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': '180, 220 o 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 180, 'rango': (2, 250), 'opciones': [180, 220, 250]},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'factor_B de 0,5, 0,75 o 1 (el tope de factor_B)', 'inicial': 0.5, 'rango': (0.5, 1.0),
                     'opciones': [0.5, 0.75, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima de 80, 90, 100, 115 o 140 USD', 'inicial': 100.0, 'rango': (80.0, 140.0),
                        'opciones': [80.0, 90.0, 100.0, 115.0, 140.0]},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Niveles al azar: el 80 % en la banda del 10 % bajo el precio y el 20 % parejo en todo el rango (la semilla '
                       'fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 12},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.10


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((0.8, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (0.2, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250 (254 en NVDA H012). Con todo el reparto
    # ocupado por OA no queda ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan
    # fuera siguen abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles)
