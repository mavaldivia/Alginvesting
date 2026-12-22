HIPOTESIS = {
    'id': 'H001',
    'activo': 'MSFT',
    'compara_con': 'H000',
    'cambio': 'Pérdida máxima en 100, 125, 150, 175, 200, 235 y 270 USD (7 corridas); lo demás igual a H000: grilla de 180 '
              'niveles regenerada cada 24 horas, A en 3 y factor_B en 0,5. La de 200 es H000 otra vez.',
    'mecanismo': 'En H000 la peor caída (63,9 %, marzo de 2026) no viene de cortes: había 20 OA con -3.477 USD flotantes, '
                 'unos 174 USD cada una, y el precio en 357. Con 200 de pérdida máxima casi nada se corta (1 OC en todo el '
                 'periodo). En 2022 pasó algo parecido: 0 OC en el año, 12 OA pegadas y el tope dejando fuera unos 158 '
                 'niveles en promedio. Ejemplo: una OA comprada en 540 con pérdida máxima 100 se corta en 440; con 200 sigue '
                 'abierta en 357. Pero la pérdida máxima también mueve el tope: con 100 caben el doble de OA que con 200, y '
                 'con 270 caben menos. No se sabe cuál de los dos efectos pesa más en MSFT.',
    'comprobacion': 'La de 200 USD tiene que dar lo mismo que H000 (2.347 USD y peor caída de 63,9 %). Después, para cada '
                    'valor, valor final, peor caída, máximo de OA, cuántas OC salen por pérdida máxima y cuánto suman, y '
                    'cómo salen 2022 y 2026. Sin azar, cada valor es una sola corrida: no se sabe cuánto es suerte.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 100, 125, 150, 175, 200, 235 o 270 USD', 'inicial': 200.0,
                        'rango': (100.0, 270.0), 'opciones': [100.0, 125.0, 150.0, 175.0, 200.0, 235.0, 270.0]},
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
