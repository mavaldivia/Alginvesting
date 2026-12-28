HIPOTESIS = {
    'id': 'H025',
    'activo': 'GOOGL',
    'compara_con': 'H024',
    'cambio': 'Se baja el nivel de riesgo de 14 a 8 (el tope de OA pasa de 0,99 a 0,78 de la cuenta) y se miran los ejes que quedaron sin mover con la fecha de partida: A en 3,5 o 4 USD, pérdida máxima fija de 70 o 75 USD, '
              'Δ de 7 o 14 días y partida el lunes 2022-05-16, 2022-05-23 o 2022-06-06 (24 combinaciones). Lo demás es la ganadora de H024: 250 niveles al azar con el 80 % en la banda del 10 % bajo el precio '
              'y el 20 % parejo, factor_B en 1. Cada combinación corre 24 semillas (576 corridas).',
    'mecanismo': 'En la mejor corrida de H024 las OA están en el tope de OA el 24,9 % de las horas (el 29,4 % sobre el 90 % del tope). El tope es floor(0,99 x cuenta / pérdida máxima) y vale en mediana 50, 80, 146, 187 y 316 en 2022 a 2026, con '
                 'un máximo de OA de 140, 128, 126, 172 y 195: el tope aprieta en los años de cuenta chica, cuando el valor mediano de la cuenta es 3.558 y 5.659 USD (2022 y 2023), y casi no en 2026 (22.394 USD). Con nivel 8 el tope '
                 'sería 39 en 2022 (3.558 USD, pérdida máxima de 70 USD) en vez de 50 y 249 en 2026 en vez de 316. En H013 y H014 subir el nivel de 10 a 14 dio 2,908 y 2,888 (lo mismo), antes de la fecha de partida y con '
                 'A en 3 USD; con la fecha de partida y la pérdida máxima de 70 USD no se ha probado bajar el tope. No se sabe si menos OA a la vez baja la caída (que pesa la mitad en el puntaje) '
                 'a cambio de menos valor final, ni si la ganadora de H024 (4,694 de promedio con 20 semillas) cambia con Δ de 14 días, que no se ha probado con la fecha de partida. Las fechas se eligieron mirando la caída de 2022, '
                 'y la fecha mueve el puntaje más que cualquier otro eje: es un solo camino de precios.',
    'comprobacion': 'La combinación de 2022-05-23, A en 3,5 USD, pérdida máxima de 70 USD y Δ de 7 días es la de H024 con nivel 8 en vez de 14 (H024: 4,643, 24.655 USD, peor caída de 56,1 %; el promedio de sus 20 semillas fue 4,694): si da '
                    'lo mismo, el tope no mueve nada con la fecha de partida; si baja, el tope alto se usaba; si sube o la caída baja con puntaje parecido, el nivel 8 es mejor. Cuenta como mejora una combinación con puntaje sobre 4,742 (la mejor, H021) y 12 compras '
                    'al año o más. Mirar el promedio por fecha, por A, por pérdida máxima y por Δ (14 días contra 7), la peor caída, el máximo de OA, las compras y las corridas quemadas. Si la ganadora queda en un borde (A de 3,5 o 4, '
                    'pérdida máxima de 70 o 75, Δ de 14 días) la siguiente lo pasa.',
    'nivel_riesgo': 8,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 3,5 o 4 USD', 'inicial': 3.5, 'rango': (3.5, 4.0), 'opciones': [3.5, 4.0]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 70 o 75 USD',
                        'inicial': 70.0, 'rango': (70.0, 75.0), 'opciones': [70.0, 75.0]},
        'delta_h': {'regla': 'Cada 7 o 14 días', 'inicial': 168.0, 'rango': (168.0, 336.0), 'opciones': [168.0, 336.0]},
        'd': {'regla': 'Fecha de partida: "f2022-05-23" es no poner niveles hasta el lunes 2022-05-23. Los niveles son al azar con el 80 % en la '
                       'banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 24,
              'opciones': ['f2022-05-16', 'f2022-05-23', 'f2022-06-06']},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.10
PESO = 0.8


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    inicio = pd.Timestamp(p.d[1:])
    pm = p.perdida_max
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < inicio:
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
