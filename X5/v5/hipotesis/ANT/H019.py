HIPOTESIS = {
    'id': 'H019',
    'activo': 'ANT',
    'compara_con': 'H018',
    'cambio': 'Los niveles no se ponen desde el primer día: se espera a que el rango visto (máximo menos mínimo) llegue al 0, 10, 30, 45 o 55 % del '
              'precio. Se cruza con la zona de arriba (40 o 50 % del rango, con un octavo de la pérdida máxima dentro), Δ de 2, 3 o 4 '
              'días, A en 1,5, 1,875 y 2,25 USD, pérdida máxima base de 600 o 900 USD, factor_B en 0,5 y 1 y 90 o 250 niveles, todas las '
              'combinaciones (720 combinaciones). Nivel de riesgo en 14, grilla pareja.',
    'mecanismo': 'En ANT la mejor de H018 (1,111; 4.337 USD, peor caída de 3,6 %) compró 35 OA los dos primeros días (25 el 2026-11-18 y 10 el '
                 '2026-11-19, con el precio cerca de 100), no compró nada hasta el 2026-11-30, y de ahí en adelante compró casi todos los '
                 'días. El precio cayó de 98 a 75,6 el 2026-11-24 y después subió a 155 (semana del 2026-12-20). Con los datos de ANT el rango '
                 'visto llega al 10 % del precio el 2026-11-19 (precio 104,6), al 30 % el 2026-11-20 (87,5), al 40, 45 y 50 % el '
                 '2026-11-24 (83,8, 77,8 y 77,4, el mismo día) y al 55 % el 2026-12-21 (150,8, ya con la subida). Son solo cinco '
                 'partidas distintas, y por eso se prueba 0, 10, 30, 45 y 55 %. En AMZN y TSLA una partida tardía evitó las OA compradas '
                 'en la caída y mejoró el puntaje; en GOOGL una partida concreta subió y las vecinas no. ANT son 32 días con una '
                 'caída de 23 % y una subida de 105 % desde el mínimo y un solo camino de precios: partir el 2026-11-24 deja fuera '
                 'solo la caída y es elegir la fecha mirando ese camino. Con 55 % parte el 2026-12-21, cuando casi toda la subida '
                 'ya pasó, y se espera que baje. Con espera de 0 % es la ganadora de H018 si Δ es de 3 días.',
    'comprobacion': 'La combinación de espera de 0 %, zona de 50 %, Δ de 3 días, base de 600 USD, A en 1,5 USD, factor_B en 1 y 250 niveles es la '
                    'ganadora de H018 otra vez (1,111, 4.337 USD, peor caída de 3,6 %): tiene que dar lo mismo. Cuenta como mejora una '
                    'combinación con puntaje sobre 1,111 y 12 compras al año o más; las que no operan quedan como "sin operar". Mirar el '
                    'promedio por espera: si 45 % sube mucho y 55 % baja, solo cuenta la fecha del mínimo y la regla no se puede '
                    'confiar con 32 días. Mirar valor final, peor caída y máximo de OA. Si la ganadora queda en un borde (espera de '
                    '55 %, Δ de 2 o de 4 días, A de 1,5 o de 2,25, base de 600 o de 900, 90 niveles) la siguiente lo pasa; factor_B de 1 y '
                    'N de 250 son topes.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '90 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [90, 250]},
        'a': {'regla': 'A de 1,5, 1,875 o 2,25 USD (1,5 es el piso)', 'inicial': 1.5, 'rango': (1.5, 2.25), 'opciones': [1.5, 1.875, 2.25]},
        'factor_b': {'regla': 'factor_B de 0,5 o 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (0.5, 1.0), 'opciones': [0.5, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima base de 600 o 900 USD; con la condición de posición cumplida baja a un octavo (75 a 112,5 USD)',
                        'inicial': 600.0, 'rango': (75.0, 900.0), 'opciones': [600.0, 900.0]},
        'delta_h': {'regla': 'Cada 2, 3 o 4 días', 'inicial': 72.0, 'rango': (48.0, 96.0), 'opciones': [48.0, 72.0, 96.0]},
        'd': {'regla': 'Espera antes de poner niveles y zona: "e45_50" es esperar a que el rango visto sea el 45 % del precio, y un octavo de la '
                       'pérdida máxima cuando el precio está en el 50 % de arriba del rango visto',
              'azar': False, 'semilla': None,
              'opciones': [f'e{w}_{z}' for w in (0, 10, 30, 45, 55) for z in (40, 50)]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

RATIO = 8


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    espera_txt, zona_txt = p.d.split('_')
    espera = int(espera_txt[1:]) / 100
    umbral = int(zona_txt) / 100
    pos = _posicion(e)
    pm = p.perdida_max
    # 'e45_50': el precio está en el 50 % de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - umbral:
        pm = p.perdida_max / RATIO
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < espera):
        return Ajuste(perdida_max=pm)
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles, perdida_max=pm)
