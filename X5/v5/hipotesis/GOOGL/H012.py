HIPOTESIS = {
    'id': 'H012',
    'activo': 'GOOGL',
    'compara_con': 'H011',
    'cambio': 'Pérdida máxima en 65, 75, 85 y 95 USD, factor_B en 0,5, 0,75 y 1, y cuántos niveles hay (180, 220 o 250), todas las '
              'combinaciones (36 combinaciones). Los niveles se sortean al azar dentro de la forma de H011 (el 80 % en la banda del '
              '10 % bajo el precio y el 20 % parejo) y cada combinación corre 15 semillas (540 corridas). Lo demás igual a la '
              'ganadora de H011: A en 3 USD, regenerados cada 7 días.',
    'mecanismo': 'En H011 la pérdida máxima tuvo el óptimo entre 70 y 85 USD (1,998 y 2,009) y se rompió bajo 55 (L009); con 85 USD son '
                 '12.118 USD, peor caída de 54,2 % y 139 OA a la vez. Lo que queda por mover con esta forma son factor_B y N '
                 '(L009). La pérdida máxima fija el tope de OA (0,85 x cuenta / pérdida máxima) y cuánto se pierde al cortar: '
                 'con la cuenta en 12.000 USD caben unas 120 OA con 85 USD y unas 156 con 65 USD, y N también es un tope de '
                 'OA, así que con 139 OA a la vez la grilla de 180 niveles ya está cerca de su límite; 220 o 250 lo corren. '
                 'factor_B se fijó en 0,5 en H002 y no se tocó más; en AMZN los valores 0,5 y 1 quedaron casi iguales y 0,75 '
                 'peor, pero eso es de AMZN. Las tres cosas cambian cuántas OA hay abiertas y cuánto tardan en salir, por eso '
                 'se cruzan. Con niveles al azar y 15 semillas por combinación se ve cuánto del pico de H011 es de la grilla: '
                 'todas las hipótesis de GOOGL tuvieron un solo reparto de niveles y un solo camino de precios. No se sabe '
                 'cuánto es suerte.',
    'comprobacion': 'La combinación de pérdida máxima en 85 USD, factor_B en 0,5 y 180 niveles es la ganadora de H011 (12.118 USD, peor '
                    'caída de 54,2 % y puntaje 2,009); con azar debería quedar cerca, y si el promedio cae a menos de la mitad, '
                    'el valor de H011 era de esa grilla. Cuenta como mejora una combinación con puntaje sobre 2,009 y 12 compras '
                    'al año o más. Mirar máximo de OA, compras, peor caída (pesa la mitad en el puntaje) y el 2022 (-1.271 USD '
                    'en H010). Si la ganadora queda en un borde (pérdida máxima de 65 o de 95 USD) la siguiente lo pasa; '
                    'factor_B de 1 y N de 250 son topes y ahí se quedan.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': '180, 220 o 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 180, 'rango': (2, 250), 'opciones': [180, 220, 250]},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'factor_B de 0,5, 0,75 o 1 (el tope de factor_B)', 'inicial': 0.5, 'rango': (0.5, 1.0),
                     'opciones': [0.5, 0.75, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima de 65, 75, 85 o 95 USD', 'inicial': 85.0, 'rango': (65.0, 95.0),
                        'opciones': [65.0, 75.0, 85.0, 95.0]},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'Niveles al azar: el 80 % en la banda del 10 % bajo el precio y el 20 % parejo en todo el rango (la semilla '
                       'fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 15},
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
