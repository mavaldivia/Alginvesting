HIPOTESIS = {
    'id': 'H019',
    'activo': 'MSFT',
    'compara_con': 'H018',
    'cambio': 'Se afina la espera de la ganadora de H018 y se pasan los bordes de A y de Δ: el rango visto tiene que llegar al 35, 40 o 45 % del precio '
              'antes de poner niveles, A en 24, 28 o 32 USD y Δ de 7, 10 o 15 días, todas las combinaciones (27 combinaciones). Lo demás es la '
              'ganadora de H018: pérdida máxima de 180 USD, 40 niveles, factor_B en 0,5, nivel de riesgo 14 y niveles al azar con el 80 % '
              'en la banda del 10 % bajo el precio y el 20 % parejo. Cada combinación corre 20 semillas (540 corridas).',
    'mecanismo': 'En H018 la mejor (2,007; 9.783 USD, peor caída de 43,8 %) usó espera de 35 %, A en 24 USD (borde) y Δ de 15 días (borde); '
                 'con Δ de 30 días la espera cambiaba poco y con Δ de 15 días sin esperar se rompía. Los promedios por espera de 0, 20, 35 y '
                 '50 % fueron 0,75, 1,34, 1,51 y 0,68. En la corrida de H018 la primera compra es del 2022-06-10 (los niveles partieron el '
                 '2022-05-12) y las 19 OA que quedan abiertas al terminar 2022 se compraron en septiembre de 2022, entre 248,8 y 257,3 USD. '
                 'Con los datos de MSFT el rango visto llega al 35 % del precio el 2022-05-12 (precio 250,6), al 40 % el 2022-09-19 (242,5), '
                 'al 45 % el 2022-10-03 (233,9) y al 50 % el 2022-10-11 (225,3); el 50 % de H018 daba 0,68 de promedio. Entre 45 y 50 % hay '
                 '8 días de diferencia, y como en GOOGL se mira si el puntaje salta con la fecha. Con A en 24, 28 y 32 USD y Δ de 7, 10 y '
                 '15 días se pasa el borde de H018. Ejemplo con la cuenta en 9.783 USD y nivel 14: con 180 USD el tope de OA es floor(0,99 x '
                 '9.783 / 180) = 53, y la mejor llegó a 35 OA a la vez, así que el tope casi no aprieta.',
    'comprobacion': 'La combinación de espera de 35 %, A en 24 USD y Δ de 15 días es la ganadora de H018 otra vez (promedio de 2,058 por semilla con 12 '
                    'semillas, 9.783 USD, peor caída de 43,8 %, puntaje 2,007): tiene que dar parecido con 20 semillas. Cuenta como mejora '
                    'una combinación con puntaje sobre 2,007 y 12 compras al año o más. Mirar el promedio por espera (35, 40, 45): si 40 y '
                    '45 % suben sobre 35 %, evitar las OA de septiembre sirve; si bajan, la partida de mayo era la fecha buena. Mirar '
                    'el resultado por año (2022 en +355 USD en H018), peor caída, máximo de OA y cuántas corridas queman la cuenta. Si la '
                    'ganadora queda en un borde (espera de 35 o de 45 %, A de 24 o de 32, Δ de 7 o de 15 días) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles libres, más las OA abiertas (que suman a la lista); al azar dos pueden caer en el mismo precio '
                       'y queda uno', 'inicial': 40, 'rango': (2, 60)},
        'a': {'regla': 'A de 24, 28 o 32 USD', 'inicial': 24.0, 'rango': (24.0, 32.0), 'opciones': [24.0, 28.0, 32.0]},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 180 USD', 'inicial': 180.0, 'rango': (180.0, 180.0)},
        'delta_h': {'regla': 'Cada 7, 10 o 15 días', 'inicial': 360.0, 'rango': (168.0, 360.0), 'opciones': [168.0, 240.0, 360.0]},
        'd': {'regla': 'Espera antes de poner niveles: "e40" es esperar a que el rango visto sea el 40 % del precio. Los niveles son al azar con '
                       'el 80 % en la banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 20, 'opciones': ['e35', 'e40', 'e45']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = 0.10
PESO = 0.8


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    espera = int(p.d[1:]) / 100
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.niveles and (e.maximo - e.minimo) / e.precio < espera:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles)
