HIPOTESIS = {
    'id': 'H015',
    'activo': 'NVDA',
    'compara_con': 'H012',
    'cambio': 'Cada cuánto se regeneran los niveles (1, 2, 3, 5, 7 o 14 días) y qué tan ancha es la banda bajo el precio donde va el 80 % '
              'de los niveles (8, 12 o 16 % del precio), todas las combinaciones (18 combinaciones). Los niveles son los de '
              'H012: 250 al azar con el 20 % parejo en todo el rango, A en 6 USD, factor_B en 1, pérdida máxima en 50 USD. Cada '
              'combinación corre 30 semillas (540 corridas).',
    'mecanismo': 'En NVDA Δ siempre fue de 24 horas y no se movió en ninguna hipótesis. En AMZN pasar a 3 días subió el puntaje de 0,96 a '
                 '1,20 (H009) y en GOOGL 7 días fue el mejor de la familia, y en las dos la forma de los niveles ya era la banda '
                 'pegada al precio. Ejemplo: con el precio en 200 USD y la banda del 8 %, los niveles van entre 184 y 200. Si el '
                 'precio sube a 210 en dos días, con Δ de 24 horas los niveles suben con él y las órdenes en espera (OE) se '
                 'reponen cada día; con Δ de 7 días los niveles quedan en 184 a 200, el precio queda 5 % arriba y solo se compra '
                 'si vuelve a bajar. Se espera menos reposición y OA más profundas; lo que se arriesga es quedar fuera de una '
                 'tendencia (NVDA subió de unos 30 a 242 USD). Con Δ largo los niveles viejos quedan lejos del precio y una '
                 'banda más ancha podría compensarlo, por eso se cruza con el ancho de la banda (8, 12 y 16 %). No se sabe '
                 'para qué lado va. Con 30 semillas por combinación se ve cuánto de cada diferencia es de la grilla.',
    'comprobacion': 'La combinación de Δ de 1 día y banda del 8 % es la ganadora de H012 (promedio de 2,960 por semilla con 12 semillas y '
                    '2,926 con 25 en H014; valor final de 32.012 USD y peor caída de 42,3 %): tiene que quedar cerca. Cuenta '
                    'como mejora una combinación con puntaje sobre 2,902 y 12 compras al año o más. Mirar compras, máximo de OA, '
                    'peor caída (pesa la mitad en el puntaje), el desvío entre semillas y el resultado por año. Si la ganadora '
                    'queda en un borde (Δ de 14 días, banda de 16 %) la siguiente lo pasa; si queda en 1 día, Δ no ayuda en '
                    'NVDA (no hay Δ menor: se regenera una vez por día de sesión).',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Siempre 50 USD', 'inicial': 50.0, 'rango': (50.0, 50.0)},
        'delta_h': {'regla': 'Cada 1, 2, 3, 5, 7 o 14 días', 'inicial': 24.0, 'rango': (24.0, 336.0),
                    'opciones': [24.0, 48.0, 72.0, 120.0, 168.0, 336.0]},
        'd': {'regla': 'Niveles al azar: el 80 % en la banda del 8, 12 o 16 % bajo el precio y el 20 % parejo en todo el rango '
                       '(la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 30, 'opciones': ['a08', 'a12', 'a16']},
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
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250 (254 en H012). Con todo el reparto ocupado por
    # OA no queda ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen
    # abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles)
