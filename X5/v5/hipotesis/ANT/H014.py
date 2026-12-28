HIPOTESIS = {
    'id': 'H014',
    'activo': 'ANT',
    'compara_con': 'H013',
    'cambio': 'Nivel de riesgo en 0 en vez de 5 o 12, o sea un tope de OA de 0,5 veces la cuenta, y la pérdida máxima baja a 250, 350, 500, '
              '700 y 900 USD, que es donde el tope de OA sí aprieta. Se cruza con A en 1,5, 3 y 4,5 USD, factor_B en 0,2, 0,6 y 1, '
              'regenerados cada 7, 10 o 20 días, 90 o 250 niveles y los niveles en grilla pareja o con el 80 % en la banda del 10 % '
              'bajo el precio, todas las combinaciones (540 combinaciones).',
    'mecanismo': 'En H011, H012 y H013 las 648 combinaciones con pérdida máxima de 1.200 USD o más dan lo mismo en la mejor (0,909, 3.224 USD, '
                 'peor caída de 0,8 %), y N, A, factor_B y la forma casi no mueven el promedio (menos de 0,01). Con la cuenta en '
                 '3.224 USD y pérdida máxima de 1.200 USD el tope de OA es 1 o 2 y no se nota. Más abajo, donde el tope sí '
                 'aprieta, hay solo dos corridas: H010 (550 USD, nivel 25: 3.419 USD, caída de 4,9 %, puntaje 0,780) y H008 (550 '
                 'USD, nivel 10: 3.227 USD, caída de 2,9 %, 0,818), ninguna con A, factor_B, N ni Δ cruzados. Ejemplo con nivel 0: '
                 'con pérdida máxima de 500 USD el tope es floor(0,5 x 3.224 / 500) = 6 OA, con 900 USD es 3, y con 250 USD es 12. La '
                 'idea es medir si con nivel 0, que limita más que el 5 y el 10, hay una combinación que junte más valor que los '
                 '3.224 USD de la meseta con una caída parecida (bajo 2 %). El peso de la caída en el puntaje de ANT es grande '
                 '(L010), así que se espera que pierda; no se sabe. Son 32 días y un camino de precios, y a diferencia de las '
                 'anteriores aquí el valor sí cambia con los parámetros.',
    'comprobacion': 'Cuenta como mejora una combinación con puntaje sobre 0,909 (la meseta de H013: 3.224 USD, peor caída de 0,8 %) y 12 '
                    'compras al año o más. Mirar valor final, peor caída, máximo de OA (el tope teórico de cada pérdida máxima) y '
                    'compras. Si la mejor tiene caída sobre 2 % y valor sobre 3.400 USD, la lección es que ANT con estos pesos no '
                    'paga el riesgo, igual que en H010. Si la ganadora queda en un borde (pérdida máxima de 250 o de 900, A de 1,5 o '
                    'de 4,5, Δ de 7 o de 20 días, 90 niveles, factor_B de 0,2) la siguiente lo pasa; factor_B de 1 y N de 250 son '
                    'topes y ahí se quedan.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': '90 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [90, 250]},
        'a': {'regla': 'A de 1,5, 3 o 4,5 USD (1,5 es el piso)', 'inicial': 3.0, 'rango': (1.5, 4.5), 'opciones': [1.5, 3.0, 4.5]},
        'factor_b': {'regla': 'factor_B de 0,2, 0,6 o 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (0.2, 1.0),
                     'opciones': [0.2, 0.6, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima de 250, 350, 500, 700 o 900 USD', 'inicial': 500.0, 'rango': (250.0, 900.0),
                        'opciones': [250.0, 350.0, 500.0, 700.0, 900.0]},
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
