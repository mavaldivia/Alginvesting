HIPOTESIS = {
    'id': 'H029',
    'activo': 'GOOGL',
    'compara_con': 'H028',
    'cambio': 'Se pasan los dos bordes de H028: el precio cuenta como cerca de su máximo visto a menos de 10, 15 o 20 % (antes 6 o 10 %) y la banda de cerca es de 4, 5 o 6 % bajo el precio (antes 6 u 8 %), con 10 % lejos como antes (9 combinaciones, una de ellas la ganadora de H028). '
              'Lo demás es la ganadora de H028: espera de 40 % antes de poner niveles, 99 % de los niveles en la banda y el resto parejo, 250 niveles al azar, A en 3,5 USD, pérdida máxima fija de 70 USD, Δ de 7 días, factor_B en 1 y nivel de riesgo 14. '
              'Cada combinación corre 60 semillas (540 corridas).',
    'mecanismo': 'En H028 los promedios por distancia de 6 y 10 % fueron 4,96 y 5,56 y por banda de cerca de 6 y 8 % fueron 5,36 y 5,16: la ganadora (10 % de distancia, banda de 6 % de cerca) quedó en el borde de los dos lados y no se sabe si más distancia o una banda más angosta suben o bajan. '
                 'Con más distancia la banda angosta rige más horas: el precio está a menos de 10, 15 y 20 % de su máximo el 41, 62, 64, 56 y 28 % de las horas (a menos de 15 %: 52, 77, 88, 67 y 55 %; a menos de 20 %: 71, 84, 98, 82 y 74 %) de 2022 a 2026, contando desde la partida del 2022-05-23. '
                 'Con 20 % la banda angosta rige casi todo 2024 (98 % de las horas) y 74 % de 2026, el año en que las bandas angostas fijas en USD de H027 se hundieron (-6.124 y -6.658 USD con 12 y 16 USD de ancho); no se sabe si la banda angosta con el precio lejos del máximo repite eso. '
                 'Con el precio mediano de 2025 (193,0 USD) y de 2026 (332,9 USD) la banda de 4, 5 y 6 % mide 7,7, 9,7 y 11,6 USD en 2025 y 13,3, 16,6 y 20,0 USD en 2026, contra A de 3,5 USD. '
                 'En H007 la banda de 5 % dio 1,168 contra 1,252 con 10 % y la de 3 % se rompió, con otra regla y otro precio. Es un camino de precios y la espera de 40 % parte el 2022-05-23; la distancia de 10 % se eligió mirando 2025 y 2026.',
    'comprobacion': 'La combinación de 10 % de distancia con banda de 6 % de cerca (m10_b06_w10) es la ganadora de H028 otra vez (5,842; 30.672 USD, peor caída de 66,0 %; el promedio de sus 60 semillas fue 5,873) y tiene que dar parecido con 60 semillas. Cuenta como mejora una combinación con puntaje sobre 5,842 y 12 compras al año o más. '
                    'Mirar el promedio por distancia (10, 15 y 20 %) y por banda de cerca (4, 5 y 6 %), el resultado por año (2025 y 2026, donde las bandas angostas se separaron), la peor caída (pesa la mitad en el puntaje), el máximo de OA y las corridas quemadas (en H028 una combinación se quemó el 3,3 % de las veces). '
                    'Si la ganadora queda en un borde (distancia de 20 % o banda de 4 %) la siguiente lo pasa; si gana la de H028, 10 % de distancia con banda de 6 % queda como regla.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 3,5 USD', 'inicial': 3.5, 'rango': (3.5, 3.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 70 USD', 'inicial': 70.0, 'rango': (70.0, 70.0)},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'Ancho de la banda según la distancia al máximo visto: "m15_b05_w10" es banda de 5 % bajo el precio si el precio está a menos de 15 % de su máximo y de 10 % si está más lejos. '
                       'El 99 % de los niveles va en la banda y el resto parejo; espera de 40 % antes de poner niveles (el rango visto tiene que llegar al 40 % del precio; la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 60, 'opciones': ['m10_b04_w10', 'm10_b05_w10', 'm10_b06_w10', 'm15_b04_w10', 'm15_b05_w10', 'm15_b06_w10', 'm20_b04_w10', 'm20_b05_w10', 'm20_b06_w10']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ESPERA = 0.40
PESO = 0.99


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.niveles and (e.maximo - e.minimo) / e.precio < ESPERA:
        return None
    dist_txt, cerca_txt, lejos_txt = p.d.split('_')
    distancia = int(dist_txt[1:]) / 100
    cerca = int(cerca_txt[1:]) / 100
    lejos = int(lejos_txt[1:]) / 100
    # Qué tan abajo está el precio del máximo visto (0 = en el máximo).
    ancho = cerca if (e.maximo - e.precio) / e.maximo <= distancia else lejos
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles)
