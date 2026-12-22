HIPOTESIS = {
    'id': 'H001',
    'activo': 'NVDA',
    'compara_con': 'H000',
    'cambio': 'A en 0,6, 1, 1,5, 2, 2,5, 3 y 4 USD (7 corridas); lo demás igual a H000: grilla de 180 niveles regenerada '
              'cada 24 horas, factor_B en 0,5 y pérdida máxima en 200. La de 3 es H000 otra vez.',
    'mecanismo': 'En NVDA con el lote mínimo 1 USD de precio es 1 USD de cuenta. Con A en 3 una OA necesita que el precio '
                 'suba 3 USD para quedar con trailing stop: en 2022, con NVDA entre 11 y 30, eso es entre 10 y 27 %. Ese año '
                 'H000 cerró solo 12 OC y terminó en -208 USD; de 2023 a 2025, con el precio más alto, cerró entre 97 y 289 '
                 'por año y ganó. Con A más chico las OA deberían salir antes y liberar cupo para comprar de nuevo, pero '
                 'cada OC gana menos (el mínimo es A/2). No se sabe cuál efecto pesa más.',
    'comprobacion': 'La de 3 USD tiene que dar lo mismo que H000 (5.336 USD y peor caída de 19,9 %). Después, para cada '
                    'A, valor final, peor caída, cuántas OC hay y cómo sale 2022. El simulador no descuenta el spread del '
                    'valor: con A en 0,6 el mínimo ganado es 0,30 y el spread 0,11, así que un A chico que gane hay que '
                    'mirarlo restando el costo de spread. Sin azar, cada valor es una sola corrida.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'A de 0,6, 1, 1,5, 2, 2,5, 3 o 4 USD', 'inicial': 3.0, 'rango': (0.6, 4.0),
              'opciones': [0.6, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0]},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 200 USD', 'inicial': 200.0, 'rango': (200.0, 200.0)},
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
