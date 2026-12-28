HIPOTESIS = {
    'id': 'H021',
    'activo': 'TSLA',
    'compara_con': 'H020',
    'cambio': 'Se pasa el borde de la espera de H020 con partidas más tardías, y se cruza con Δ y A que H020 no movió: el rango visto (máximo menos '
              'mínimo) tiene que llegar al 100, 120, 140, 150, 170 o 200 % del precio antes de poner niveles, Δ de 1, 2 o 3 días y A en 15, 20 '
              'o 25 USD, todas las combinaciones (54 combinaciones). Lo demás es la ganadora de H020: zona de abajo de 50 % del rango '
              'con pérdida máxima de 85 USD dentro y de 250 USD fuera, factor_B en 0,85, nivel de riesgo 0 y 180 niveles al azar en el '
              'tercio de abajo del rango visto. Cada combinación corre 12 semillas (648 corridas).',
    'mecanismo': 'En H020 la mejor (5,149; 10.219 USD, peor caída de 43,6 %) usó espera de 100 %, 85 USD dentro de la zona de abajo, A en 20 USD y Δ '
                 'de 24 horas. Los promedios por espera de 0, 20, 35, 60, 80 y 100 % fueron 3,33, 2,85, 3,25, 3,04, 3,11 y 5,11: solo 100 % '
                 'mejoró, y la primera actualización de esa combinación es del 2022-11-08 (el rango llega al 100 % el 2022-10-24, pero los '
                 'niveles parten el 2022-11-08; no se miró por qué no antes), con la primera compra el 2022-11-18. Con los datos de '
                 'TSLA el rango visto llega al 120 % el 2022-11-09 (precio 179,1), al 140 % el 2022-11-21 (167,8), al 150 % el 2022-12-13 '
                 '(159,7), al 170 % el 2022-12-19 (148,1) y al 200 % el 2022-12-22 (133,3); TSLA cierra 2022 en 123 USD. Son partidas '
                 'distintas entre noviembre y diciembre. No se sabe si la mejora de 100 % '
                 'viene de evitar las tandas de 2022 o de la fecha, y con 150 a 200 % se parte casi en el piso y tal vez se pierde el '
                 'rebote. Δ de 2 y 3 días y A de 15 y 25 USD no se probaron con espera.',
    'comprobacion': 'La combinación de espera de 100 %, A en 20 USD y Δ de 1 día es la ganadora de H020 otra vez (promedio de 5,260 por semilla con 24 '
                    'semillas, 10.219 USD, peor caída de 43,6 %, puntaje 5,149): tiene que dar parecido con 12 semillas. Cuenta como '
                    'mejora una combinación con puntaje sobre 5,149 y 12 compras al año o más. Mirar el promedio por espera: si 120 a 200 % no '
                    'suben sobre 100 %, partir antes del piso de 2022 es lo que sirve; si suben, el límite está más tarde. Mirar el '
                    'resultado por año (2022 en -806 USD y 2023 en +2.817 en H020), peor caída, máximo de OA y cuántas corridas queman la '
                    'cuenta. Si el puntaje salta entre dos esperas de partidas cercanas (por ejemplo 120 y 140 %), es suerte de fecha, como en '
                    'GOOGL. Si la ganadora queda en un borde (espera de 200 %, Δ de 1 o de 3 días, A de 15 o de 25) la siguiente lo pasa.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 180, 'rango': (2, 250)},
        'a': {'regla': 'A de 15, 20 o 25 USD', 'inicial': 20.0, 'rango': (15.0, 25.0), 'opciones': [15.0, 20.0, 25.0]},
        'factor_b': {'regla': 'Siempre 0,85', 'inicial': 0.85, 'rango': (0.85, 0.85)},
        'perdida_max': {'regla': 'Pérdida máxima de 250 USD fuera de la mitad de abajo del rango visto; dentro vale 85 USD',
                        'inicial': 250.0, 'rango': (85.0, 250.0)},
        'delta_h': {'regla': 'Cada 1, 2 o 3 días', 'inicial': 24.0, 'rango': (24.0, 72.0), 'opciones': [24.0, 48.0, 72.0]},
        'd': {'regla': 'Espera antes de poner niveles: "e140" es esperar a que el rango visto sea el 140 % del precio. Los niveles son al azar en '
                       'el tercio de abajo del rango visto (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 12, 'opciones': ['e100', 'e120', 'e140', 'e150', 'e170', 'e200']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ZONA = 0.50
PM_ZONA = 85.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    espera = int(p.d[1:]) / 100
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de abajo del rango visto (posición hasta 0,50).
    if pos is not None and pos <= ZONA:
        pm = PM_ZONA
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < espera):
        return Ajuste(perdida_max=pm)
    forma = niv.tramo(e.minimo, e.minimo + (e.maximo - e.minimo) / 3.0)
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles, perdida_max=pm)
