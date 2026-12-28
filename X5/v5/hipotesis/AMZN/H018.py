HIPOTESIS = {
    'id': 'H018',
    'activo': 'AMZN',
    'compara_con': 'H017',
    'cambio': 'Se afina la espera de la ganadora de H017 y se cruza con Δ y A: el rango visto tiene que llegar al 25, 35, 45, 60 o 70 % del precio '
              'antes de poner niveles, Δ de 3, 5, 7 o 10 días y A en 7, 8 o 9 USD, todas las combinaciones (60 combinaciones). Lo demás es '
              'la ganadora de H017: pérdida máxima de 95 USD fuera de la mitad de arriba del rango visto y 85 USD dentro, factor_B en '
              '0,35, nivel de riesgo 10 y 250 niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo. Cada '
              'combinación corre 12 semillas (720 corridas).',
    'mecanismo': 'En H017 la mejor (3,952; 22.248 USD, peor caída de 57,7 %) usó espera de 35 %, A en 8 USD, Δ de 7 días y pérdida máxima de 95 '
                 'USD. Con Δ de 3 días la espera de 35 % sube el puntaje en los dos A (3,36 contra 2,72 con A en 6 y 3,24 contra 2,59 con A '
                 'en 8, sin esperar), pero con Δ de 7 días el cuadro es irregular: con A en 6 USD los casos de 35 y 50 % se rompen (0,28) y '
                 'con A en 8 USD dan lo mismo (3,99 y 3,99). Con los datos de AMZN el rango visto llega al 25 % del precio el '
                 '2022-01-24 (precio 137,4), al 30, 35 y 40 % el mismo 2022-04-29 (131,5, 127,2 y 122,6, en pocas horas), al 45 % el '
                 '2022-05-05 (117,7), al 50 % el 2022-05-06 (113,7), al 60 % el 2022-05-11 (106,9) y al 70 % el 2022-10-28 (96,5): hay '
                 'solo unas pocas fechas de partida distintas, y por eso se prueba 25, 35, 45, 60 y 70, una por fecha. La ganadora de H017 '
                 'compra por primera vez el 2022-05-18, y las 39 OA que quedan abiertas al terminar 2022 se compraron en agosto, entre '
                 '135,3 y 138,9 USD (cierre en mitad antes y mitad después del 2023-08-04). No se sabe si el cuadro irregular de Δ de 7 '
                 'días es del mercado de esa semana o de la combinación, así que se cruza la espera con Δ de 3, 5, 7 y 10 días y con A '
                 'en 7, 8 y 9 USD. Con espera de 25 % empieza en enero y debería parecerse a no esperar.',
    'comprobacion': 'La combinación de espera de 35 %, A en 8 USD, Δ de 7 días y pérdida máxima de 95 USD es la ganadora de H017 otra vez (promedio de '
                    '4,000 por semilla con 15 semillas, 22.248 USD, peor caída de 57,7 %, puntaje 3,952): tiene que dar parecido con 12 '
                    'semillas. Cuenta como mejora una combinación con puntaje sobre 3,952 y 12 compras al año o más. Mirar el promedio por '
                    'espera y por Δ: si el efecto de 35 % existe, con Δ de 3, 5, 7 y 10 días tiene que subir sobre 25 % en la mayoría. '
                    'Mirar el resultado por año (2022 en -1.204 USD), peor caída, máximo de OA y cuántas corridas queman la cuenta. Si la '
                    'ganadora queda en un borde (espera de 25 o de 70 %, Δ de 3 o de 10 días, A de 7 o de 9) la siguiente lo pasa.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 7, 8 o 9 USD', 'inicial': 8.0, 'rango': (7.0, 9.0), 'opciones': [7.0, 8.0, 9.0]},
        'factor_b': {'regla': 'Siempre 0,35', 'inicial': 0.35, 'rango': (0.35, 0.35)},
        'perdida_max': {'regla': 'Pérdida máxima de 95 USD fuera de la mitad de arriba del rango visto; dentro vale 85 USD',
                        'inicial': 95.0, 'rango': (85.0, 95.0)},
        'delta_h': {'regla': 'Cada 3, 5, 7 o 10 días', 'inicial': 168.0, 'rango': (72.0, 240.0), 'opciones': [72.0, 120.0, 168.0, 240.0]},
        'd': {'regla': 'Espera antes de poner niveles: "e35" es esperar a que el rango visto sea el 35 % del precio. Los niveles son al azar '
                       'con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 12, 'opciones': ['e25', 'e35', 'e45', 'e60', 'e70']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.10
PESO = 0.8
PM_ZONA = 85.0
ZONA = 0.50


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
    # El precio está en la mitad de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = PM_ZONA
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < espera):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
