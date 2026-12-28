HIPOTESIS = {
    'id': 'H013',
    'activo': 'ANT',
    'compara_con': 'H012',
    'cambio': 'Nivel de riesgo en 12 en vez de 5, o sea un tope de OA de 0,92 en vez de 0,675 veces la cuenta, y se cruzan los parámetros '
              'que lo acompañan: pérdida máxima en 1.200, 1.600, 2.000 y 2.400 USD, A en 1,5, 3 y 6 USD, regenerados cada 7, 10 o 20 '
              'días, 90, 180 o 250 niveles, factor_B en 0,2, 0,5 y 1, y los niveles en grilla pareja o con el 80 % en la banda del 10 % '
              'bajo el precio, todas las combinaciones (648 combinaciones). La de pérdida máxima 1.200, A 3, factor_B 1, 10 días, 250 '
              'niveles y grilla pareja es la ganadora de H012 con el nivel de riesgo en 12.',
    'mecanismo': 'En H012 las 648 combinaciones con nivel de riesgo 5 dieron la misma mejor (0,909, 3.224 USD, peor caída de 0,8 %) y casi '
                 'nada se movió con N, la forma, factor_B ni A (menos de 0,01): la meseta la fija el cupo de OA. En H010 con nivel 25 '
                 'y pérdida máxima de 550 USD el valor subió de 3.227 a 3.419 USD y la caída de 2,9 a 4,9 %, y el puntaje bajó '
                 '(0,818 a 0,780). Ahora la caída ya es 0,8 %, así que lo único que queda por ganar es valor final. Ejemplo con la '
                 'cuenta en 3.224 USD y pérdida máxima de 1.200 USD: con nivel 5 el cupo es floor(0,675 x 3.224 / 1.200) = 1 OA; '
                 'con nivel 12 es floor(0,92 x 3.224 / 1.200) = 2, y con pérdida máxima de 2.400 USD vuelve a 1. Se espera algo '
                 'más de valor con algo más de caída, entre lo de H007 (nivel 10, 2,9 %) y lo de H012; no se sabe si el puntaje '
                 'sube. Bajar el nivel a 0 no se prueba: la caída ya está casi en cero y solo bajaría el valor. El techo de '
                 'plata real es 14, y 12 queda debajo. Son 32 días y un solo camino de precios: una diferencia de milésimas '
                 'puede ser ruido.',
    'comprobacion': 'La combinación de pérdida máxima en 1.200 USD, A en 3, factor_B en 1, Δ de 10 días, 250 niveles y grilla pareja con '
                    'nivel 12 se compara contra la ganadora de H012 con nivel 5 (0,909, 3.224 USD y peor caída de 0,8 %). Cuenta '
                    'como mejora una combinación con puntaje sobre 0,909 y 12 compras al año o más. Mirar máximo de OA (si pasa de '
                    '1 a 2 o más, el cupo era lo que limitaba), compras, valor final y peor caída. Si la ganadora queda en un borde '
                    '(pérdida máxima de 1.200 o de 2.400, A de 1,5 o de 6, Δ de 7 o de 20 días, 90 niveles, factor_B de 0,2) la '
                    'siguiente lo pasa; factor_B de 1 y N de 250 son topes y ahí se quedan.',
    'nivel_riesgo': 12,
    'reglas': {
        'n': {'regla': '90, 180 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250),
              'opciones': [90, 180, 250]},
        'a': {'regla': 'A de 1,5, 3 o 6 USD (1,5 es el piso)', 'inicial': 3.0, 'rango': (1.5, 6.0), 'opciones': [1.5, 3.0, 6.0]},
        'factor_b': {'regla': 'factor_B de 0,2, 0,5 o 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (0.2, 1.0),
                     'opciones': [0.2, 0.5, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima de 1.200, 1.600, 2.000 o 2.400 USD', 'inicial': 1200.0, 'rango': (1200.0, 2400.0),
                        'opciones': [1200.0, 1600.0, 2000.0, 2400.0]},
        'delta_h': {'regla': 'Cada 7, 10 o 20 días', 'inicial': 240.0, 'rango': (168.0, 480.0), 'opciones': [168.0, 240.0, 480.0]},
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
