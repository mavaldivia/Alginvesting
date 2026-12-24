HIPOTESIS = {
    'id': 'H007',
    'activo': 'GOOGL',
    'compara_con': 'H006',
    'cambio': 'Qué tan angosta es la banda bajo el precio donde va el 80 % de los 180 niveles: 3, 5, 7 o 10 % del precio (4 '
              'corridas). El otro 20 % va parejo en todo el rango. Lo demás igual a la ganadora de H006: A en 3 USD, factor_B en '
              '0,5, pérdida máxima en 130 USD, regenerados cada 14 días. La de 10 % es la ganadora de H006 otra vez.',
    'mecanismo': 'En H006 el puntaje subió cada vez que la banda se angostó (70 %: 0,772, 50 %: 0,859, 25 %: 1,018, 10 %: 1,252) y '
                 'el ganador quedó en la más angosta que se probó. Con 10 % hay 2.479 compras, hasta 134 OA a la vez y 8.159 USD, '
                 'contra 979 compras y 5.468 USD con 70 %. Ejemplo: con el precio en 300 USD, la banda de 10 % mide 30 USD y 144 '
                 'niveles quedan a 0,2 USD; con 5 % mide 15 USD y quedan a 0,1 USD, así que cada baja de 1 USD compra el doble '
                 'de veces. A cambio con la caída de 2022 pasa lo mismo que en las otras bandas (-895 a -1.144 USD) y la banda '
                 'angosta deja de comprar cuando el precio cae más que ella entre una regeneración y la siguiente (cada 14 '
                 'días). No se sabe si la mejora sigue o se corta: a más compras también sube el tope de OA que se usa. Una '
                 'sola corrida por ancho.',
    'comprobacion': 'La de 10 % tiene que dar lo mismo que la ganadora de H006 (8.159 USD, peor caída de 51,0 % y puntaje '
                    '1,252). Cuenta como mejora un ancho que supere ese puntaje y siga operando. Si el ganador queda en 3 %, la '
                    'siguiente lo pasa otra vez, y también hay que mirar si los vecinos acompañan (un pico aislado puede ser '
                    'suerte de un solo camino de precios). Mirar compras, máximo de OA y 2022. Sin azar, cada ancho es una '
                    'corrida.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Hasta 180 niveles distintos: con una banda angosta dos niveles pueden caer en el mismo precio y queda '
                       'uno', 'inicial': 180, 'rango': (2, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 130 USD', 'inicial': 130.0, 'rango': (130.0, 130.0)},
        'delta_h': {'regla': 'Cada 14 días', 'inicial': 336.0, 'rango': (336.0, 336.0)},
        'd': {'regla': 'Ancho de la banda bajo el precio con el 80 % de los niveles (el 20 % va parejo): banda_3, banda_5, '
                       'banda_7 o banda_10, el porcentaje del precio que baja la banda',
              'azar': False, 'semilla': None,
              'opciones': ['banda_3', 'banda_5', 'banda_7', 'banda_10']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = {'banda_3': 0.03, 'banda_5': 0.05, 'banda_7': 0.07, 'banda_10': 0.10}


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((0.8, niv.tramo((1.0 - ANCHO[p.d]) * e.precio, e.precio)), (0.2, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles)
