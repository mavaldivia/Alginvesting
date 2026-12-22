HIPOTESIS = {
    'id': 'H001',
    'activo': 'GOOGL',
    'compara_con': 'H000',
    'cambio': 'Pérdida máxima en 55, 60, 70, 80, 100, 130 y 200 USD por acción (7 corridas) y todo lo demás igual a H000: '
              '180 niveles en grilla, regenerados cada 24 horas, A en 3 y factor_B en 0,5.',
    'mecanismo': 'En H000 no hubo ni un cierre por pérdida máxima: los 692 cierres fueron trailing stops. Con 200 USD por '
                 'acción la pérdida máxima nunca llega. El precio cayó de 150 a 84 en 2022, así que una OA comprada arriba '
                 'perdió cerca de 66 USD por acción, lejos de 200. Esas OA quedaron abiertas y se ve en la curva: 13 OA '
                 'todo 2022 y 2023, flotante de hasta -816 USD y cero compras en 2023. La peor caída (26,3 %) fue el '
                 '2022-11-03, con 2.320 USD desde un pico de 3.148. La idea es que con una pérdida máxima más baja esas OA '
                 'se cierran en el piso, el cupo se libera y el sistema vuelve a comprar más abajo, en vez de esperar dos '
                 'años a que el precio vuelva. Lo contrario también puede pasar: cortar sin esperar a que se recupere, '
                 'como pasó en TSLA. No se sabe cuál pesa más en GOOGL, ni por qué no compró en 2023 (puede ser el tope de '
                 'OA de la cuenta, no se confirmó). El 55 es el piso de la ficha de GOOGL.',
    'comprobacion': 'La combinación de 200 USD tiene que dar lo mismo que H000 (5.370 USD y peor caída de 26,3 %). Después, '
                    'para cada valor: los cierres por pérdida máxima, las compras en 2023 y la fecha y el tamaño de la peor '
                    'caída. Cuenta como mejora un valor que baje la peor caída y no baje el valor final contra H000; si solo '
                    'baja la caída a cambio de ganar menos, o al revés, hay que mirar cuánto cambia cada lado. Como no hay '
                    'azar, cada valor es una sola corrida y no se sabe cuánto es suerte de la grilla.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 55, 60, 70, 80, 100, 130 o 200 USD', 'inicial': 200.0,
                        'rango': (55.0, 200.0), 'opciones': [55.0, 60.0, 70.0, 80.0, 100.0, 130.0, 200.0]},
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
