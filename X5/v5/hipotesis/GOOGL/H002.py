HIPOTESIS = {
    'id': 'H002',
    'activo': 'GOOGL',
    'compara_con': 'H001',
    'cambio': 'A en 1, 2, 3, 4,5 y 5,5 USD y factor_B en 0,3, 0,5 y 0,7, todas las combinaciones (15 corridas); pérdida '
              'máxima fija en 130 USD, la ganadora de H001, y lo demás igual: 180 niveles en grilla regenerados cada 24 horas.',
    'mecanismo': 'En H001 la pérdida máxima de 130 ganó contra la de 200, pero no por cortar posiciones: hubo 0 cierres por '
                 'pérdida máxima. Lo que cambia es el tope de OA, que es 0,85 × cuenta / pérdida máxima: con 200 y unos '
                 '3.000 USD caben 13, y en 2023 las 13 OA estaban abiertas el 100 % de las horas y no entró ninguna compra. '
                 'Con 130 caben 19. O sea que H001 compró más riesgo (6.467 USD con 38,7 % de caída contra 5.370 con 26,3 %) '
                 'y no una regla mejor. Para H002 la pérdida máxima queda quieta y se mira el otro lado: en H001 los 887 '
                 'trailing stops dan 4,6 USD cada uno con A en 3. A es cuánto tiene que subir una OA para que parta su stop '
                 'y a qué distancia del precio se pone una OE, y factor_B cuánto se acerca el stop al precio (B = factor_B × '
                 'A). Con A más grande cada ganancia debería ser mayor, a costa de menos compras; con A más chico, al revés. '
                 'En GOOGL el precio pasó de 84 a 406 en el aprendizaje, así que 3 USD fue el 3,6 % del precio en 2022 y '
                 'el 0,7 % en 2026: un A fijo no es el mismo A todos los años. No se sabe cuál de las dos fuerzas pesa más, '
                 'ni si A y factor_B se compensan entre ellos.',
    'comprobacion': 'La combinación A 3 y factor_B 0,5 tiene que dar lo mismo que H001 con 130 USD (6.467 USD y peor caída de '
                    '38,7 %). Después, para cada A y cada factor_B: las compras, la ganancia media de los trailing stops y '
                    'el máximo de OA a la vez. Cuenta como mejora una combinación que suba el valor final sin subir la peor '
                    'caída contra H001, o que baje la caída sin bajar el valor final; si suben las dos, es más riesgo y no '
                    'una mejora. Como no hay azar, cada combinación es una sola corrida y no se sabe cuánto es suerte de '
                    'la grilla.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'A de 1, 2, 3, 4,5 o 5,5 USD', 'inicial': 3.0, 'rango': (1.0, 5.5),
              'opciones': [1.0, 2.0, 3.0, 4.5, 5.5]},
        'factor_b': {'regla': 'factor_B de 0,3, 0,5 o 0,7', 'inicial': 0.5, 'rango': (0.3, 0.7), 'opciones': [0.3, 0.5, 0.7]},
        'perdida_max': {'regla': 'Siempre 130 USD', 'inicial': 130.0, 'rango': (130.0, 130.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Grilla equidistante entre el mínimo y el máximo vistos', 'azar': False, 'semilla': None},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles)
