HIPOTESIS = {
    'id': 'H003',
    'activo': 'AMZN',
    'compara_con': 'H002',
    'cambio': 'Pérdida máxima en 200, 260, 330, 400 y 500 USD (5 corridas); lo demás igual a H002: grilla de 180 niveles '
              'regenerada cada 24 horas, A en 3 y factor_B en 0,5. La de 200 es la ganadora de H002 otra vez.',
    'mecanismo': 'En H002 el puntaje subía a medida que la pérdida máxima subía (de -1,66 con 60 a 0,16 con 200) y la de 200 '
                 'es lo más alto que se probó. Bajarla suma valor final (de 5.880 a 8.313 USD) pero la peor caída pasa de '
                 '35 a 81 %. Falta mirar hacia el otro lado. El tope de OA es 0,85 x cuenta / pérdida máxima: con 200 caben '
                 '12 con 3.000 USD y con 400 caben 6. Las 12 OA del primer día cerca de 169 son las que llenan el tope hasta '
                 '2024 y dejan 2022 en -1.028 USD, así que con menos cupo habría menos OA apiladas en el primer día. A '
                 'cambio se compra menos y una OA que baja mucho tarda más en cortarse (con 400 una OA comprada en 169 se '
                 'corta en 0, o sea que casi nunca). No se sabe si el menor cupo cuesta más valor del que ahorra en caída.',
    'comprobacion': 'La de 200 tiene que dar lo mismo que la ganadora de H002 (5.880 USD, peor caída de 35,2 % y puntaje '
                    '0,160). Cuenta como mejora un valor que supere ese puntaje. Si el ganador vuelve a quedar en el borde '
                    '(500 USD), la siguiente lo pasa otra vez. Mirar compras, máximo de OA y cómo sale 2022. Sin azar, cada '
                    'valor es una corrida y no se sabe cuánto es suerte.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 200, 260, 330, 400 o 500 USD', 'inicial': 200.0,
                        'rango': (200.0, 500.0), 'opciones': [200.0, 260.0, 330.0, 400.0, 500.0]},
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
