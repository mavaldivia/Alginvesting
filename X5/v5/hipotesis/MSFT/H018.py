HIPOTESIS = {
    'id': 'H018',
    'activo': 'MSFT',
    'compara_con': 'H017',
    'cambio': 'Los niveles no se ponen desde el primer día: se espera a que el rango visto (máximo menos mínimo) llegue al 0, 20, 35 o 50 % del '
              'precio. Se cruza con A (16, 20 o 24 USD), la pérdida máxima (160 o 180 USD) y Δ (15 o 30 días), todas las combinaciones '
              '(48 combinaciones). Lo demás es la ganadora de H017: 40 niveles, factor_B en 0,5, nivel de riesgo 14 y niveles al azar '
              'con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo. Cada combinación corre 12 semillas (576 corridas).',
    'mecanismo': 'En MSFT, en la corrida de H017, las 17 OA que quedan abiertas al terminar 2022 se compraron todas en abril de 2022, entre 286,4 y '
                 '301,3 USD, y se cerraron la mitad antes y la mitad después del 2023-05-24; el precio cerró marzo en 310 y junio en 257. '
                 'El 2022 queda en -571 USD y es el único año negativo. Con los datos de MSFT el rango visto llega al 20 % del precio el '
                 '2022-01-24 (precio 281,9, contra 337,6 el 3 de enero), al 35 % el 2022-05-12 (250,6, después de la caída de abril) '
                 'y al 50 % el 2022-10-11 (225,3). Con espera de 35 % los niveles parten bajo 251 y las OA de abril no existirían; con '
                 '20 % siguen existiendo. En GOOGL esperar 35 % mejoró el 2022 y en NVDA no (los niveles ya existían en abril), pero '
                 'son activos distintos con otros caminos de precios; en MSFT el año parece explicarse por las OA de abril, como en '
                 'GOOGL (no se midió OA por OA), y por eso se prueba. A en 16, 20 y 24 USD y pérdida máxima en 160 y 180 USD para no soltar los bordes de H017, que '
                 'quedó en A de 20 (borde), 180 USD (borde) y factor_B de 0,5 (borde). Con espera de 0 % es la ganadora de H017 si A '
                 'es 20 y la pérdida máxima 180.',
    'comprobacion': 'La combinación de espera de 0 %, A en 20 USD, pérdida máxima de 180 USD y Δ de 30 días es la ganadora de H017 con 40 niveles '
                    'y factor_B en 0,5 (promedio de 1,303 por semilla con 12 semillas, 7.604 USD, peor caída de 54,5 %, puntaje 1,262): '
                    'tiene que dar lo mismo con las mismas semillas. Cuenta como mejora una combinación con puntaje sobre 1,262 y 12 '
                    'compras al año o más. Mirar el promedio por espera (0, 20, 35, 50) y por Δ: si con 35 % el 2022 (-571 USD) mejora, '
                    'la lectura de las OA de abril es cierta. Mirar peor caída (54,5 %), máximo de OA y cuántas corridas queman la '
                    'cuenta (con 20 % en GOOGL quemaban el 68 %). Si la ganadora queda en un borde (espera de 50 %, A de 16 o de 24, '
                    'pérdida máxima de 160, Δ de 15 días) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles libres, más las OA abiertas (que suman a la lista); al azar dos pueden caer en el mismo precio '
                       'y queda uno', 'inicial': 40, 'rango': (2, 60)},
        'a': {'regla': 'A de 16, 20 o 24 USD', 'inicial': 20.0, 'rango': (16.0, 24.0), 'opciones': [16.0, 20.0, 24.0]},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 160 o 180 USD', 'inicial': 180.0, 'rango': (160.0, 180.0), 'opciones': [160.0, 180.0]},
        'delta_h': {'regla': 'Cada 15 o 30 días', 'inicial': 720.0, 'rango': (360.0, 720.0), 'opciones': [360.0, 720.0]},
        'd': {'regla': 'Espera antes de poner niveles: "e35" es esperar a que el rango visto sea el 35 % del precio; "e0" no espera. Los '
                       'niveles son al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 12, 'opciones': ['e0', 'e20', 'e35', 'e50']},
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
