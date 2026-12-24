HIPOTESIS = {
    'id': 'H006',
    'activo': 'AMZN',
    'compara_con': 'H005',
    'cambio': 'A en 3, 6, 9 y 12 USD y factor_B en 0,5, 0,75 y 1, todas las combinaciones (12 corridas); pérdida máxima fija '
              'en 1.200 USD, esperar a que el rango visto llegue al 65 % del precio antes de poner niveles, y lo demás igual a '
              'H005: 180 niveles regenerados cada 24 horas. La de A 3 con 0,5 es la de 1.200 USD y 65 % de H005 otra vez.',
    'mecanismo': 'En H005 la pérdida máxima y la espera llegaron a un techo: con 2.700 USD el tope de OA es 0 y la cuenta no '
                 'compra (3.000 USD, caída 0 %, puntaje 0,494), y entre las que sí operan el puntaje queda plano en torno a '
                 '0,48 a 0,49 (1.800 con 65 %: 0,491; 1.200 con 65 %: 0,476). Para superar el 0,494 de no hacer nada hay que '
                 'ganar plata operando, no mover más estas dos cosas. Queda A y factor_B, que nunca se movieron en AMZN (A 3, '
                 'factor_B 0,5). Con 1.200 y 65 % hay 138 compras en 4,5 años y la ganancia por cierre es chica: con A más '
                 'grande cada ganancia debería ser mayor, a costa de menos compras. factor_B es una proporción de A entre 0 '
                 'y 1: con 1, B = A y el primer stop queda justo en el precio de compra. AMZN pasó de 82 a unos 250 USD, así '
                 'que 3 USD es mucho menos en 2026 que en 2022. No se sabe si A y factor_B se compensan entre ellos, y cada '
                 'combinación es una sola corrida.',
    'comprobacion': 'La combinación A 3 y factor_B 0,5 tiene que dar lo mismo que la de 1.200 USD y 65 % de H005 (3.493 USD, '
                    'peor caída de 4,3 % y puntaje 0,476). Cuenta como mejora una combinación que supere el 0,494 de no '
                    'operar y que opere (compras y valor final sobre 3.000). Si el ganador queda en A 12, la siguiente lo pasa '
                    'otra vez; si queda en factor_B 1, ahí se queda. Sin azar, cada combinación es una corrida.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'A de 3, 6, 9 o 12 USD', 'inicial': 3.0, 'rango': (3.0, 12.0), 'opciones': [3.0, 6.0, 9.0, 12.0]},
        'factor_b': {'regla': 'factor_B de 0,5, 0,75 o 1', 'inicial': 0.5, 'rango': (0.5, 1.0),
                     'opciones': [0.5, 0.75, 1.0]},
        'perdida_max': {'regla': 'Siempre 1.200 USD', 'inicial': 1200.0, 'rango': (1200.0, 1200.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Sin niveles hasta que el rango visto sea el 65 % del precio; después, grilla equidistante entre el '
                       'mínimo y el máximo vistos', 'azar': False, 'semilla': None},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = 0.65


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Con el rango visto bajo el umbral no se pone ningún nivel; el reloj sigue esperando.
    if (e.maximo - e.minimo) / e.precio < UMBRAL:
        return None
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles)
