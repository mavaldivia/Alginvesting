HIPOTESIS = {
    'id': 'H012',
    'activo': 'ANT',
    'compara_con': 'H011',
    'cambio': 'Pérdida máxima en 1.200, 1.500, 1.800 y 2.100 USD, A en 3, 4,5 y 6 USD, regenerados cada 10, 14 o 20 días, 90, 180 o 250 niveles, '
              'factor_B en 0,2, 0,5 y 1, y los niveles en grilla pareja o con el 80 % en la banda del 10 % bajo el precio, todas '
              'las combinaciones (648 combinaciones). Nivel de riesgo en 5, como H011. La de pérdida máxima 1.200, A 3, factor_B 1, '
              '10 días, 250 niveles y grilla pareja es la ganadora de H011 otra vez.',
    'mecanismo': 'En H011 la pérdida máxima subió el puntaje en cada paso (250, 400, 550, 800 y 1.200 USD: 0,740, 0,795, 0,833, 0,851 y '
                 '0,868 de promedio) y la ganadora quedó en el valor más alto probado, además de en A de 3 y Δ de 10 días '
                 '(0,909, 3.224 USD, peor caída de 0,8 %). Varios bordes a la vez: hay que pasarlos antes de dar por cerrado '
                 'ANT. Ejemplo: con 3.224 USD en la cuenta y nivel 5, el cupo teórico es floor(0,675 x 3.224 / 1.200) = 1 OA, '
                 'y con más de unos 2.176 USD de pérdida máxima el cupo baja a 0 y no hay compras; por eso la prueba llega a '
                 '2.100 y no más allá. La mejor de H011 llegó a 21 OA a la vez con un cupo teórico de 1, y no se sabe por qué: '
                 'se mira en esta. Con tan pocas OA, la forma de los niveles y N podrían volver a importar (en H008 y H009 no '
                 'movieron nada con un cupo de 4), así que se prueba también la banda del 10 % bajo el precio. La mejora de '
                 'cada paso es chica (0,017 entre 800 y 1.200) y son 32 días con un solo camino de precios: una diferencia de '
                 'milésimas puede ser ruido.',
    'comprobacion': 'La combinación de pérdida máxima en 1.200 USD, A en 3, factor_B en 1, Δ de 10 días, 250 niveles y grilla pareja es la '
                    'ganadora de H011 (0,909, 3.224 USD y peor caída de 0,8 %): tiene que dar lo mismo, si no la política está '
                    'mal. Cuenta como mejora una combinación con puntaje sobre 0,909 y 12 compras al año o más (una cuenta que no '
                    'compra queda como "sin operar"). Mirar compras, máximo de OA, valor final y peor caída. Si la ganadora '
                    'queda en un borde (pérdida máxima de 2.100, A de 6, Δ de 20 días, 90 niveles, factor_B de 0,2) la siguiente '
                    'lo pasa; factor_B de 1 y N de 250 son topes y ahí se quedan.',
    'nivel_riesgo': 5,
    'reglas': {
        'n': {'regla': '90, 180 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250),
              'opciones': [90, 180, 250]},
        'a': {'regla': 'A de 3, 4,5 o 6 USD', 'inicial': 3.0, 'rango': (3.0, 6.0), 'opciones': [3.0, 4.5, 6.0]},
        'factor_b': {'regla': 'factor_B de 0,2, 0,5 o 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (0.2, 1.0),
                     'opciones': [0.2, 0.5, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima de 1.200, 1.500, 1.800 o 2.100 USD', 'inicial': 1200.0, 'rango': (1200.0, 2100.0),
                        'opciones': [1200.0, 1500.0, 1800.0, 2100.0]},
        'delta_h': {'regla': 'Cada 10, 14 o 20 días', 'inicial': 240.0, 'rango': (240.0, 480.0), 'opciones': [240.0, 336.0, 480.0]},
        'd': {'regla': 'Grilla pareja entre el mínimo y el máximo vistos, o el 80 % de los niveles en la banda del 10 % bajo el '
                       'precio y el 20 % parejo en todo el rango',
              'azar': False, 'semilla': None, 'opciones': ['pareja', 'banda_10']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = 0.10


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    if p.d == 'pareja':
        return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((0.8, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (0.2, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles)
