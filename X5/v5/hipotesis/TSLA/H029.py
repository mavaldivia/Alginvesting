HIPOTESIS = {
    'id': 'H029',
    'activo': 'TSLA',
    'compara_con': 'H028',
    'cambio': 'Se mira qué hacer con el capital parado cuando el precio queda sobre el tramo de abajo: el techo del tramo pasa a ser el mayor entre el tramo del rango visto y 0,80 o 0,90 veces la media de 200 velas (sma_200 de X3), o no cambia (k0). '
              'Se prueba además con tramo de 45, 50 o 55 % del rango visto y con pérdida máxima de fuera de la mitad de abajo de 85 o 150 USD (18 combinaciones). Lo demás es la ganadora de H028: nivel de riesgo 14, 250 niveles al azar, 85 USD dentro de la mitad de abajo, '
              'A en 25 USD, factor_B en 1, Δ de 24 horas y espera de 100 % antes de poner niveles. Cada combinación corre 30 semillas (540 corridas).',
    'mecanismo': 'En H028 el 2026 dio +61 USD y el 2025 +6.946: el techo del tramo de 50 % es unos 300 USD (el máximo visto es 498,8 y el mínimo 101,2) y el precio mediano de 2026 es 385, así que el precio está sobre el tramo el 100 % de las horas de 2026 (79 % de 2025). '
                 'Con la media de 200 velas, el precio queda bajo 0,90 de esa media el 3,7 % de las horas de 2026 y el 10,8 % de 2025. Con k de 0,80 y 0,90 el techo extendido deja niveles usables (sobre el tramo y a más de A, 25 USD, bajo el precio) el 62 y el 68 % de las horas de 2026, '
                 'con 26 y 51 USD de ancho medio sobre el tramo, y el 42 y el 41 % de las de 2025 (43 y 68 USD). En H026 una banda pegada al precio dio -940 y -1.714 USD en 2026 (con 30 y 60 % de peso, contra +54 sin banda), pero era una banda de 10 y 20 % bajo el precio y aquí '
                 'el techo queda 10 y 20 % bajo la media de 200 velas. No se sabe si esos niveles compran caídas que se recuperan o si caen como los de la banda; con pérdida máxima de fuera de 150 USD el tope de OA de esas compras es menor que con 85 USD '
                 '(0,99 x cuenta / pérdida máxima: con la cuenta en 23.000 USD, 152 contra 267). Tramo de 60 % bajó mucho en H028 (6,96 contra 10,65 con 50 %) y 45 y 55 % no se han probado con nivel 14. Es un camino de precios y la espera de 100 % parte el 2022-11-08.',
    'comprobacion': 'El control es tramo de 50 %, k0 y 150 USD fuera: es la ganadora de H028 otra vez (12,086; 23.238 USD, peor caída de 56,9 %; el promedio de sus 24 semillas fue 12,222) y tiene que dar parecido con 30 semillas. Cuenta como mejora una combinación con puntaje sobre 12,086 y 12 compras al año o más. '
                    'Mirar el resultado de 2025 y 2026 por k (si k de 0,80 o 0,90 sube el 2026 sobre +61 USD y a qué costo en peor caída, que pesa la mitad en el puntaje), el promedio por tramo (45, 50 y 55 %) y por pérdida máxima de fuera (85 y 150 USD), el máximo de OA y las corridas quemadas. '
                    'Si la ganadora queda en un borde (tramo de 45 o 55 %, k de 0,90, 85 USD fuera) la siguiente lo pasa; si k0 gana, el techo del rango visto es mejor que el de la media y el capital parado de 2026 se queda así.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 25 USD', 'inicial': 25.0, 'rango': (25.0, 25.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 85 o 150 USD fuera de la mitad de abajo del rango visto; dentro vale 85 USD',
                        'inicial': 150.0, 'rango': (85.0, 150.0), 'opciones': [85.0, 150.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Tramo de abajo y techo extendido: "t50_k80" pone los niveles al azar desde el mínimo visto hasta el mayor entre el 50 % del rango visto y 0,80 veces la media de 200 velas (sma_200); "k0" no extiende el techo. '
                       'Espera de 100 % antes de poner niveles (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 30, 'opciones': ['t45_k0', 't45_k80', 't45_k90', 't50_k0', 't50_k80', 't50_k90', 't55_k0', 't55_k80', 't55_k90']},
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
