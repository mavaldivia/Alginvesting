HIPOTESIS = {
    'id': 'H028',
    'activo': 'TSLA',
    'compara_con': 'H027',
    'cambio': 'Se sube el nivel de riesgo de 8 a 14 (el tope de OA pasa de 0,78 a 0,99 de la cuenta, el máximo de la cuenta real) y se prueba con 180 o 250 niveles libres (H027 mostró que más niveles sube mucho y 180 era el borde), tramo de abajo '
              'de 50 o 60 % del rango visto, pérdida máxima de dentro de la mitad de abajo de 85 o 100 USD y pérdida máxima de fuera de 150, 200 o 250 USD (24 combinaciones). Lo demás es la ganadora de H027: A en 25 USD, factor_B en 1, Δ de 24 horas '
              'y espera de 100 % antes de poner niveles. Cada combinación corre 24 semillas (576 corridas).',
    'mecanismo': 'En H027 el nivel 8 subió el control de 8,668 (nivel 5) a 9,239, y 120 y 180 niveles dieron 6,61 y 8,56 (valor final de 12.712 y 16.382 USD): más niveles y más tope compran más. En la mejor corrida de H027 las OA están en el tope el 6,3 % de las horas y sobre el 90 % '
                 'del tope el 12,8 %; el tope mediano es 27, 29, 60, 68 y 68 en 2022 a 2026 (hasta 28, 72, 110, 161 y 162 como máximo del año) con un máximo de OA de 14, 50, 75, 65 y 1. El tope aprieta en 2023 y 2024 (cuenta de 5.220 y 8.661 USD) y en 2025 y 2026 no se usa: '
                 'la cuenta queda en 17.654 USD y el máximo de OA es 1 en 2026, porque el precio (385 USD) está sobre el tramo de abajo (el 50 % de abajo del rango visto llega hasta unos 300). Con 250 niveles libres más las OA la lista puede pasar de 250 (se entregan los 250 más '
                 'cercanos al precio). Con nivel 14 y pérdida máxima de 250 USD el tope sería 0,99 x 17.654 / 250 = 69 (contra 55 con nivel 8: 0,78 x 17.654 / 250). No se sabe si el tope más alto compra más en 2023 y 2024 o solo suma OA cerca del precio '
                 'que luego caen (la caída de 2022 sigue en -685 USD). Es un camino de precios y la espera de 100 % parte el 2022-11-08.',
    'comprobacion': 'El control es tramo de 50 %, 85 USD dentro, 250 USD fuera y 180 niveles: es la combinación de H027 con nivel 14 en vez de 8 (con nivel 8 dio 9,239 de promedio, 17.626 USD, caída promedio de 48,1 %; con nivel 5 8,668). Si da lo mismo que con nivel 8, el tope ya no limita; '
                    'si sube, el tope seguía limitando; si baja, puede ser que con más tope entren OA que luego caen, y la peor caída (pesa la mitad en el puntaje) lo dirá. Cuenta como mejora una combinación con puntaje sobre 9,198 y 12 compras al año o más. Mirar el promedio por número de niveles, por tramo, '
                    'por pérdida máxima de dentro y de fuera, la peor caída, el máximo de OA, el resultado por año y las corridas quemadas (con 150 USD fuera y nivel 14 el tope es mayor). Si la ganadora queda en un borde (250 niveles, 60 % de tramo, 150 USD fuera, 100 USD dentro) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '180 o 250 niveles libres, más las OA abiertas (que suman a la lista); si la lista pasa de 250 se entregan los 250 más cercanos al precio', 'inicial': 180, 'rango': (2, 250), 'opciones': [180, 250]},
        'a': {'regla': 'Siempre 25 USD', 'inicial': 25.0, 'rango': (25.0, 25.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 150, 200 o 250 USD fuera de la mitad de abajo del rango visto; dentro vale 85 o 100 USD (va en la etiqueta d)',
                        'inicial': 250.0, 'rango': (85.0, 250.0), 'opciones': [150.0, 200.0, 250.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Tramo de abajo y pérdida máxima de dentro: "t50_p85" es poner los niveles al azar en el 50 % de abajo del rango visto, con 85 USD de pérdida máxima mientras el precio '
                       'esté en esa mitad. Espera de 100 % antes de poner niveles (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 24, 'opciones': ['t50_p85', 't50_p100', 't60_p85', 't60_p100']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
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
    tramo_txt, pm_txt = p.d.split('_')
    tramo = int(tramo_txt[1:]) / 100
    pm_zona = float(pm_txt[1:])
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de abajo del rango visto (posición hasta 0,50).
    if pos is not None and pos <= ZONA:
        pm = pm_zona
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    forma = niv.tramo(e.minimo, e.minimo + (e.maximo - e.minimo) * tramo)
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan aparte de N: con tope alto la lista puede pasar de 250. Se entregan solo los 250 más cercanos al precio;
    # las OA que quedan fuera siguen abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
