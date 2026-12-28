HIPOTESIS = {
    'id': 'H026',
    'activo': 'GOOGL',
    'compara_con': 'H025',
    'cambio': 'La partida deja de ser una fecha y pasa a ser la espera por rango visto, y se mira si partir más tarde ayuda: espera de 40, 50, 55, 60 o 70 % del precio antes de poner niveles (con el rango visto con el mínimo y el máximo de las velas, '
              'parten el 2022-05-20, 2022-09-21, 2022-09-27, 2022-10-27 y 2022-11-02), con 95 o 99 % de los niveles en la banda de 10 % y pérdida máxima fija de 70 o 75 USD (20 combinaciones). '
              'Lo demás es la ganadora de H024: A en 3,5 USD, Δ de 7 días, factor_B en 1, 250 niveles al azar, nivel de riesgo 14. Cada combinación corre 28 semillas (560 corridas).',
    'mecanismo': 'En GOOGL la fecha de partida movió el puntaje más que cualquier otro eje, y de forma irregular: en H023 los seis lunes de 2022-05-09 a 2022-06-13 dieron 4,02, 4,02, 4,43, 3,34, 3,91 y 4,02 de promedio, con el del 23 de mayo arriba y el del 30 de mayo '
                 'abajo, una semana después. Las fechas se eligieron mirando 2022, y la espera de 40 % por rango visto (H021) cae en la misma semana: parte el 2022-05-20, y la de 35 % el 2022-05-12 (con 45 % el 2022-05-24 y con 30 % el 2022-04-27). '
                 'Las fechas más tardías no se han probado: espera de 50, 55, 60 y 70 % parten el 2022-09-21, 09-27, 10-27 y 11-02, con el precio en 99,6, 97,3, 92,4 y 87,7 USD (el mínimo de 2022 es 83,8 y la mediana de 2022 es 114,0). '
                 'Tampoco se ha probado 99 % de los niveles en la banda en GOOGL (60, 80 y 95 % dieron 3,15, 3,55 y 3,54 en H021, con la banda de 10 %). No se sabe si partir en septiembre u octubre de 2022 mantiene el resultado o lo baja; si es lo primero, la fecha '
                 'de mayo no era un hallazgo y sí una de varias fechas parecidas. Es un camino de precios y los umbrales por rango visto no son lo mismo que una fecha, porque el reloj de GOOGL actualiza los niveles solo en la apertura de la sesión.',
    'comprobacion': 'La combinación de espera de 40 %, 95 % en la banda y pérdida máxima de 70 USD es la de H023 y H024 con la partida por rango visto en vez de por fecha (con fecha 2022-05-23 dio 4,694 de promedio con 20 semillas; 4,643 la guardada, 24.655 USD, peor caída de 56,1 %): '
                    'si da parecido, las dos reglas son lo mismo en esa semana. Cuenta como mejora una combinación con puntaje sobre 4,742 (la mejor, H021) y 12 compras al año o más. Mirar el promedio por espera (40, 50, 55, 60 y 70 %), por parte en la banda y por pérdida máxima, el resultado por año '
                    '(2022 y 2026), la peor caída (pesa la mitad en el puntaje), el máximo de OA y las corridas quemadas. Si el promedio baja al partir más tarde, la ventaja de 2022 es la de las semanas de mayo; si sube o queda igual, la partida más tarde es mejor y queda un camino sin sesgo por fecha. '
                    'Si la ganadora queda en un borde (espera de 40 o 70 %, 99 %, pérdida máxima de 70 USD) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 3,5 USD', 'inicial': 3.5, 'rango': (3.5, 3.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 70 o 75 USD',
                        'inicial': 70.0, 'rango': (70.0, 75.0), 'opciones': [70.0, 75.0]},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'Espera y parte de los niveles en la banda: "e50_95" es esperar a que el rango visto sea el 50 % del precio antes de poner niveles, con el 95 % de los niveles en la banda del 10 % bajo el precio y el resto parejo '
                       '(la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 28, 'opciones': ['e40_95', 'e40_99', 'e50_95', 'e50_99', 'e55_95', 'e55_99', 'e60_95', 'e60_99', 'e70_95', 'e70_99']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.10


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    espera_txt, peso_txt = p.d.split('_')
    espera = int(espera_txt[1:]) / 100
    peso = int(peso_txt) / 100
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.niveles and (e.maximo - e.minimo) / e.precio < espera:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles)
