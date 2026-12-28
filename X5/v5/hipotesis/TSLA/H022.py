HIPOTESIS = {
    'id': 'H022',
    'activo': 'TSLA',
    'compara_con': 'H020',
    'cambio': 'Se vuelve a mover el nivel de riesgo, ahora con la espera de 100 %: pasa de 0 a 5, o sea un tope de OA de 0,675 en vez de 0,5 veces la cuenta. '
              'Se cruza con la pérdida máxima de dentro de la mitad de abajo del rango visto (85 o 95 USD), A en 20 o 25 USD y factor_B en 0,7, '
              '0,85 o 1 (12 combinaciones). Lo demás es la ganadora de H020: espera de 100 % antes de poner niveles, pérdida máxima de 250 USD '
              'fuera de la zona, Δ de 24 horas y 180 niveles al azar en el tercio de abajo del rango visto. Cada combinación corre 45 '
              'semillas (540 corridas).',
    'mecanismo': 'En H019 el nivel de riesgo en 7 con espera de 0 % no mejoró (3,274 contra 3,315, con 22,5 % de las corridas quemadas), pero esas '
                 'corridas compraban en las tres tandas de 2022 que la espera de 100 % evita (H020). Con la espera de 100 % la mejor de H021 '
                 '(5,142; 10.478 USD) tiene su peor caída (42,3 %) del 2022-12-09 al 2023-01-06: la cuenta pasa de 3.170 a 1.828 USD con 17 '
                 'OA abiertas y el precio de 182 a 103, y todos sus cierres son por trailing stop (210 cierres, +7.478 USD), o sea que la '
                 'pérdida máxima de 85 USD dentro de la zona no corta nada (el precio bajó 79 USD desde el pico). En esa caída el tope de OA '
                 'era de 10 con la cuenta en 1.828 USD. Ejemplo: con la cuenta en 3.000 USD y pérdida máxima de 85 USD el tope es floor(0,5 x '
                 '3.000 / 85) = 17 OA con nivel 0 y floor(0,675 x 3.000 / 85) = 23 con nivel 5. Más tope en los primeros meses significa '
                 'más OA en la caída de diciembre de 2022, y no se sabe si la ganancia posterior (2023 en +3.060 USD) compensa. En H020 85 USD '
                 'dentro de la zona (más tope) dio 5,26 y 95 USD 4,96 con espera de 100 %: más tope fue algo mejor.',
    'comprobacion': 'La combinación de nivel 5, 85 USD, A en 20 USD y factor_B en 0,85 se compara contra la ganadora de H020 con nivel 0 (5,149, 10.219 USD, '
                    'peor caída de 43,6 %): si el puntaje sube, más tope ayuda con la espera de 100 %; si baja y las corridas quemadas suben '
                    'sobre 0 %, el tope de nivel 0 era lo que protegía la cuenta. Cuenta como mejora una combinación con puntaje sobre 5,149 y 12 '
                    'compras al año o más. Mirar el promedio por factor_B (0,7, 0,85, 1), por A y por pérdida máxima de dentro, el resultado por año '
                    '(2022 en -806 USD en H020, 2023 en +2.817), la peor caída (pesa la mitad en el puntaje) y el máximo de OA. Si la ganadora '
                    'queda en un borde (factor_B de 0,7 o de 1, A de 20 o de 25, 85 o 95 USD) la siguiente lo pasa; factor_B de 1 es el tope.',
    'nivel_riesgo': 5,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 180, 'rango': (2, 250)},
        'a': {'regla': 'A de 20 o 25 USD', 'inicial': 20.0, 'rango': (20.0, 25.0), 'opciones': [20.0, 25.0]},
        'factor_b': {'regla': 'factor_B de 0,7, 0,85 o 1 (el tope de factor_B)', 'inicial': 0.85, 'rango': (0.7, 1.0), 'opciones': [0.7, 0.85, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima de 250 USD fuera de la mitad de abajo del rango visto; dentro vale 85 o 95 USD (va en la etiqueta d)',
                        'inicial': 250.0, 'rango': (85.0, 250.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Pérdida máxima de dentro de la zona: "z85" es 85 USD con el precio en la mitad de abajo del rango visto. Espera de 100 % '
                       'antes de poner niveles y niveles al azar en el tercio de abajo del rango visto (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 45, 'opciones': ['z85', 'z95']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ZONA = 0.50
ESPERA = 1.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de abajo del rango visto (posición hasta 0,50).
    if pos is not None and pos <= ZONA:
        pm = float(p.d[1:])
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    forma = niv.tramo(e.minimo, e.minimo + (e.maximo - e.minimo) / 3.0)
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles, perdida_max=pm)
