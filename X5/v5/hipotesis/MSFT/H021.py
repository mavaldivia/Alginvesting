HIPOTESIS = {
    'id': 'H021',
    'activo': 'MSFT',
    'compara_con': 'H020',
    'cambio': 'Se pasan los bordes de la ganadora de H020: A sube a 40, 44 o 48 USD (además de 36), N sube a 60 niveles (además de 50), Δ baja a 10 o 12 '
              'días (además de 15) y la pérdida máxima queda en 160 o 180 USD, todas las combinaciones (48 combinaciones). Lo demás es la '
              'ganadora de H020: espera de 40 % antes de poner niveles, factor_B en 0,5, nivel de riesgo 14 y niveles al azar con el 80 % en la '
              'banda del 10 % bajo el precio y el 20 % parejo. Cada combinación corre 12 semillas (576 corridas).',
    'mecanismo': 'En H020 la mejor (3,223; 14.080 USD, peor caída de 37,9 %, 45 OA a la vez) usó A en 36 USD, 50 niveles, pérdida máxima de 160 USD y Δ de '
                 '15 días. Los promedios por A de 28, 32 y 36 USD fueron 1,56, 1,53 y 2,67: un salto entre 32 y 36 y no una pendiente, así que no '
                 'se sabe si sigue subiendo o es un escalón. Por N de 40 y 50 fueron 1,84 y 2,01, por Δ de 15 y 20 días 2,29 y 1,55 y por '
                 'pérdida máxima de 140, 160 y 180 USD 1,79, 1,97 y 2,01. El precio de MSFT va de 212 a 468 USD, así que A en 36 USD es el 17 % del precio '
                 'en 212 y el 8 % en 468, y la banda del 10 % bajo el precio mide de 21 a 47 USD, así que parte de los niveles de la banda '
                 'puede caer a menos de A del precio, donde no se compra (no se midió cuántos). Con A más grande esa parte crece y '
                 'los niveles que sirven son los de la parte pareja. Δ de 10 y 12 días pasan el borde de 15 días con A en 36 USD, que no se '
                 'probó (en H019 Δ de 10 días dio 1,55 con A de 24 a 32 USD). N de 60 pasa el borde de H020.',
    'comprobacion': 'La combinación de A en 36 USD, N de 50, pérdida máxima de 160 USD y Δ de 15 días es la ganadora de H020 otra vez (3,223, 14.080 USD, '
                    'peor caída de 37,9 %): tiene que dar parecido con 12 semillas. Cuenta como mejora una combinación con puntaje sobre 3,223 y '
                    '12 compras al año o más; las que no operan quedan como "sin operar". Mirar el promedio por A (36, 40, 44, 48): si baja '
                    'sobre 36, 36 USD era un escalón; si sigue subiendo, el borde sigue abierto. Mirar la peor caída (pesa la mitad en el '
                    'puntaje), el máximo de OA y el resultado por año (2022 en +13 USD y 2025 en +5.483 en H020). Si la ganadora queda en un '
                    'borde (A de 36 o de 48, N de 50 o de 60, Δ de 10 o de 15 días, pérdida máxima de 160 o de 180) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '50 o 60 niveles libres, más las OA abiertas (que suman a la lista); al azar dos pueden caer en el mismo precio y '
                       'queda uno', 'inicial': 50, 'rango': (2, 80), 'opciones': [50, 60]},
        'a': {'regla': 'A de 36, 40, 44 o 48 USD', 'inicial': 36.0, 'rango': (36.0, 48.0), 'opciones': [36.0, 40.0, 44.0, 48.0]},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 160 o 180 USD', 'inicial': 160.0, 'rango': (160.0, 180.0), 'opciones': [160.0, 180.0]},
        'delta_h': {'regla': 'Cada 10, 12 o 15 días', 'inicial': 360.0, 'rango': (240.0, 360.0), 'opciones': [240.0, 288.0, 360.0]},
        'd': {'regla': 'Espera de 40 % antes de poner niveles. Los niveles son al azar con el 80 % en la banda del 10 % bajo el precio y el '
                       '20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 12},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = 0.10
PESO = 0.8
ESPERA = 0.40


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.niveles and (e.maximo - e.minimo) / e.precio < ESPERA:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles)
