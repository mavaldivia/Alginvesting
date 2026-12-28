HIPOTESIS = {
    'id': 'H027',
    'activo': 'TSLA',
    'compara_con': 'H025',
    'cambio': 'Se sube el nivel de riesgo de 5 a 8 (el tope de OA pasa de 0,675 a 0,78 de la cuenta) y se mueve el tope por la pérdida máxima y el número de niveles, que con el tramo ancho no se habían tocado: tramo de abajo de 40 o 50 %, '
              'pérdida máxima de dentro de la mitad de abajo del rango visto de 75, 85 o 100 USD, pérdida máxima de fuera de 200 o 250 USD y 120 o 180 niveles libres (24 combinaciones). Lo demás es la ganadora de H025: A en 25 USD, '
              'factor_B en 1, Δ de 24 horas y espera de 100 % antes de poner niveles. Cada combinación corre 24 semillas (576 corridas).',
    'mecanismo': 'En la mejor corrida de H025 (nivel 5) las OA están en el tope de OA el 8,2 % de las horas y sobre el 90 % del tope el 16,1 %. El tope es floor(fracción x cuenta / pérdida máxima) y vale en mediana 23, 26, 50, 44 y 44 en 2022 a 2026, '
                 'con un máximo de OA de 16, 43, 63, 65 y 2: con 250 USD de pérdida máxima (el precio en la mitad de arriba del rango visto, 2025 y 2026) el tope es 44 y el máximo de OA llegó a 65, y con 85 USD (la mitad de abajo, 2022 a 2024) el tope de la corrida llegó a 130 como máximo. '
                 'Con la cuenta en 16.500 USD el tope es 44 con nivel 5 y 51 con nivel 8 si la pérdida máxima es 250 USD, y 64 si es 200 USD. En H025 el tramo de 40 y de 50 % dieron 7,57 y 7,28 y el nivel 8 con el tercio de abajo subió 0,2 (L023); '
                 'con el tramo ancho y la espera no se ha probado, ni la pérdida máxima de dentro (85 USD: bajo 85 se rompía en hipótesis anteriores) ni N (180 es lo único que se usó). Cada eje cambia el tope o la cantidad de niveles; el nivel de riesgo no es una variante de la '
                 'hipótesis, así que se compara el control con el promedio de H025 (8,668 con 20 semillas). No se sabe si subir el tope ayuda o si el precio casi no vuelve al tramo (en 2026 el resultado de H025 con el tramo de 50 % es de +121 USD de promedio); '
                 'es un camino de precios y la partida del 2022-11-08 se eligió viendo el 2022.',
    'comprobacion': 'El control es tramo de 50 %, 85 USD dentro, 250 USD fuera y 180 niveles: es la ganadora de H025 con nivel 8 en vez de 5 (H025: 8,592; 16.521 USD, peor caída de 44,6 %; el promedio de sus 20 semillas fue 8,668). Si el control con nivel 8 '
                    'da lo mismo, el nivel de riesgo no mueve nada con este tramo; si baja, puede ser que el tope más alto compre caídas que no se recuperan; si sube, puede ser que el tope bajo la limitara. Cuenta como mejora una combinación con puntaje sobre 8,592 y 12 compras al año '
                    'o más. Mirar el promedio por tramo, por pérdida máxima de dentro, de fuera y por número de niveles, la peor caída (pesa la mitad en el puntaje), el máximo de OA, el resultado por año y las corridas quemadas (con 75 USD dentro y nivel 8 hay más '
                    'OA por dólar de pérdida máxima). Si la ganadora queda en un borde (75 o 100 USD dentro, 200 USD fuera, 120 niveles) la siguiente lo pasa.',
    'nivel_riesgo': 8,
    'reglas': {
        'n': {'regla': '120 o 180 niveles libres, más las OA abiertas (que suman a la lista); si la lista pasa de 250 se entregan los 250 más cercanos al precio', 'inicial': 180, 'rango': (2, 250), 'opciones': [120, 180]},
        'a': {'regla': 'Siempre 25 USD', 'inicial': 25.0, 'rango': (25.0, 25.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 200 o 250 USD fuera de la mitad de abajo del rango visto; dentro vale 75, 85 o 100 USD (va en la etiqueta d)',
                        'inicial': 250.0, 'rango': (75.0, 250.0), 'opciones': [200.0, 250.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Tramo de abajo y pérdida máxima de dentro: "t50_p85" es poner los niveles al azar en el 50 % de abajo del rango visto, con 85 USD de pérdida máxima mientras el precio '
                       'esté en esa mitad. Espera de 100 % antes de poner niveles (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 24, 'opciones': ['t40_p75', 't40_p85', 't40_p100', 't50_p75', 't50_p85', 't50_p100']},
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
