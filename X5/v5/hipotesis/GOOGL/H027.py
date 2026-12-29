HIPOTESIS = {
    'id': 'H027',
    'activo': 'GOOGL',
    'compara_con': 'H026',
    'cambio': 'El ancho de la banda deja de ser siempre el 10 % del precio y se prueba también fijo en USD (12, 16, 22 o 30 USD bajo el precio), con A en 3, 3,5 o 4 USD (15 combinaciones). Lo demás es la ganadora de H026: espera de 40 % antes de poner niveles, '
              '99 % de los niveles en la banda y el resto parejo, 250 niveles al azar, pérdida máxima fija de 70 USD, Δ de 7 días, factor_B en 1 y nivel de riesgo 14. Cada combinación corre 36 semillas (540 corridas).',
    'mecanismo': 'En H026 la banda de 10 % del precio mide 10,5 USD con el precio mediano de 2022 (104,9 desde el 2022-05-23) y 33,3 USD con el de 2026 (332,9); A en 3,5 USD es el 3,3 % del precio de 2022 y el 1,05 % del de 2026. En H024 A fijo en USD le ganó a A como porcentaje del precio '
                 '(4,34 y 4,25 con 3,5 y 4 USD contra 3,2 a 3,3 con 2, 2,5 y 3 %), y lo que cambiaba era 2026. El ancho de la banda se probó solo como porcentaje: 3, 5, 7 y 10 % dieron -0,447, 1,168, 1,005 y 1,252 en H007 '
                 'y 8, 10 y 12 % dieron 3,64, 3,64 y 3,36 en H021. Con 12, 16, 22 y 30 USD la banda es el 11,4, 15,3, 21,0 y 28,6 % del precio de 2022 y el 3,6, 4,8, 6,6 y 9,0 % del de 2026: las dos más angostas quedan bajo el 10 % desde 2023 o 2024 y las dos más anchas sobre ese 10 % hasta 2025. '
                 'No se sabe si una banda de 12 USD con el precio en 330 se rompe como la de 3 % de H007 (con A en 3,5 USD son 3,4 veces A) o si lo que servía era el ancho en USD; el 2026 aportó 8.245 de los 27.834 USD de H026. Es un camino de precios y la espera de 40 % parte el 2022-05-23.',
    'comprobacion': 'La combinación de banda de 10 % y A en 3,5 USD es la ganadora de H026 otra vez (5,269; 27.834 USD, peor caída de 62,6 %; el promedio de sus 28 semillas fue 5,296) y tiene que dar parecido con 36 semillas. Cuenta como mejora una combinación con puntaje sobre 5,269 y 12 compras al año o más. '
                    'Mirar el promedio por ancho (10 %, 12, 16, 22 y 30 USD) y por A, el resultado por año (2022 y 2023 contra 2025 y 2026, que es donde el ancho en USD se separa del de 10 %), la peor caída (pesa la mitad en el puntaje), el máximo de OA y las corridas quemadas. '
                    'Si la ganadora queda en un borde (12 o 30 USD, A de 3 o 4 USD) la siguiente lo pasa; si gana la banda de 10 %, el ancho en porcentaje queda como regla.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 3, 3,5 o 4 USD', 'inicial': 3.5, 'rango': (3.0, 4.0), 'opciones': [3.0, 3.5, 4.0]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 70 USD', 'inicial': 70.0, 'rango': (70.0, 70.0)},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'Ancho de la banda: "p10" es el 10 % del precio bajo el precio y "u16" es 16 USD bajo el precio; el 99 % de los niveles va en la banda y el resto parejo. Espera de 40 % antes de poner niveles (el rango visto tiene '
                       'que llegar al 40 % del precio; la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 36, 'opciones': ['p10', 'u12', 'u16', 'u22', 'u30']},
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
    valor = int(p.d[1:])
    ancho = valor / 100 * e.precio if p.d[0] == 'p' else float(valor)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo(e.precio - ancho, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles)
