HIPOTESIS = {
    'id': 'H030',
    'activo': 'TSLA',
    'compara_con': 'H029',
    'cambio': 'Se afina el tramo de abajo entre los dos valores que H029 separó (48, 50 o 52 % del rango visto, o sea techos de 292, 300 y 308 USD) y se vuelve a mirar A (20, 25 o 30 USD) con nivel 14 y 250 niveles (9 combinaciones). '
              'Lo demás es la ganadora de H029: techo extendido con 0,80 veces la media de 200 velas (sma_200 de X3), pérdida máxima de 85 USD dentro de la mitad de abajo del rango visto y 150 USD fuera, factor_B en 1, Δ de 24 horas y espera de 100 % antes de poner niveles. '
              'Cada combinación corre 60 semillas (540 corridas).',
    'mecanismo': 'En H029 el tramo de 45, 50 y 55 % dio 11,50, 11,96 y 8,84 (techos de 280, 300 y 320 USD con el mínimo visto en 101,2 y el máximo en 498,8): el puntaje baja 3,1 entre 50 y 55 % y 0,5 entre 45 y 50 %, así que el borde de arriba está en algún punto entre 300 y 320 USD y no se sabe '
                 'qué tan cerca está el 50 %. A se midió con nivel 5 y 180 niveles en H025 (25, 30 y 35 USD dieron 6,44, 6,19 y 5,11) y en H024 con 20 USD (6,37 contra 8,31 con 25 USD y tramo de 50 %); con nivel 14 y 250 niveles A no se ha vuelto a mover, y A decide qué niveles quedan a menos de A del precio (O0) y cuáles son OE. '
                 'El 2026 queda en +407 USD con el techo extendido y el tramo de 50 % (y +1.505 en promedio con 55 %, que pierde en 2023 a 2025), así que el techo del tramo también es lo que decide si se compra en 2026. Es un camino de precios y la espera de 100 % parte el 2022-11-08.',
    'comprobacion': 'La combinación de tramo de 50 % y A en 25 USD es la ganadora de H029 otra vez (12,183; 23.431 USD, peor caída de 52,5 %; el promedio de sus 30 semillas fue 12,315) y tiene que dar parecido con 60 semillas. Cuenta como mejora una combinación con puntaje sobre 12,183 y 12 compras al año o más. '
                    'Mirar el promedio por tramo (48, 50 y 52 %) y por A (20, 25 y 30 USD), el resultado de 2025 y 2026 por tramo, la peor caída (pesa la mitad en el puntaje), el máximo de OA y las corridas quemadas. Si la ganadora queda en un borde (tramo de 48 o 52 %, A de 20 o 30 USD) la siguiente lo pasa; '
                    'si baja por completo al pasar de 50 a 52 %, el techo está en el borde de lo que sirve y 50 % queda como la mejor.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 20, 25 o 30 USD', 'inicial': 25.0, 'rango': (20.0, 30.0), 'opciones': [20.0, 25.0, 30.0]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 150 USD fuera de la mitad de abajo del rango visto; dentro vale 85 USD',
                        'inicial': 150.0, 'rango': (85.0, 150.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Tramo de abajo y techo extendido: "t52_k80" pone los niveles al azar desde el mínimo visto hasta el mayor entre el 52 % del rango visto y 0,80 veces la media de 200 velas (sma_200). '
                       'Espera de 100 % antes de poner niveles (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 60, 'opciones': ['t48_k80', 't50_k80', 't52_k80']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.50
ESPERA = 1.0
PM_ZONA = 85.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def _media_200(e):
    """Media de 200 velas de X3; None si aún no la trae."""
    m = e.mercado.get('sma_200') if e.mercado else None
    if m is None or m != m:
        return None
    return float(m)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    tramo_txt, k_txt = p.d.split('_')
    tramo = int(tramo_txt[1:]) / 100
    k = int(k_txt[1:]) / 100
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de abajo del rango visto (posición hasta 0,50).
    if pos is not None and pos <= ZONA:
        pm = PM_ZONA
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    techo = e.minimo + (e.maximo - e.minimo) * tramo
    media = _media_200(e)
    if k > 0 and media is not None:
        techo = min(max(techo, k * media), e.maximo)
    forma = niv.tramo(e.minimo, techo)
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan aparte de N: con tope alto la lista puede pasar de 250. Se entregan solo los 250 más cercanos al precio;
    # las OA que quedan fuera siguen abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
