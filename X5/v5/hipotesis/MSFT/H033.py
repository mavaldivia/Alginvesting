import pandas as pd

HIPOTESIS = {
    'id': 'H033',
    'activo': 'MSFT',
    'compara_con': 'H032',
    'cambio': 'Se prueba factor_B en 0,4, 0,5 o 0,6 y la pérdida máxima en 100, 110 o 125 USD en las seis fechas de partida de H031 (2022-02-07, 05-09, 08-01, 09-20, 12-05 y 2023-03-06), con A en 38 USD y 10 semillas por combinación (54 combinaciones, 540 corridas). '
              'Lo demás es la ganadora de H032: Δ de 13 días, 90 niveles al azar con el 80 % en la banda del 10 % bajo el precio y nivel de riesgo 14.',
    'mecanismo': 'En MSFT factor_B de 0,5 y la pérdida máxima de 100 a 110 USD salieron de pruebas con una sola partida, la del 2022-09-20 (H026 y H027): factor_B de 0,4, 0,5 y 0,6 dio 3,73, 5,26 y 4,26 y la pérdida máxima de 100 y 110 USD dio lo mismo y la de 120 USD unos 0,5 menos. '
                 'En H031 y H032 el puntaje de la combinación cambió con la fecha de partida (de 3,95 a 5,87 en H031; A de 35 a 41 USD tuvo su óptimo en fechas distintas en H032), y no se sabe si el óptimo de factor_B y de la pérdida máxima también se mueve con la fecha. '
                 'Con el precio en 242 USD (el de la partida del 2022-09-20) A de 38 USD es 15,7 % del precio y el trailing stop B (factor_B por A) mide 15,2, 19,0 y 22,8 USD con 0,4, 0,5 y 0,6, o sea 6,3, 7,9 y 9,4 %. '
                 'La pérdida máxima fija además el tope de OA, floor(0,99 x cuenta / pérdida máxima): con la cuenta en 3.000 USD son 29, 27 y 23 OA con 100, 110 y 125 USD. '
                 '100 USD es el piso de la ficha, así que si 100 gana en todas las fechas no se puede bajar más. Esta prueba mide los dos parámetros en seis fechas y no busca una fecha mejor. Es un camino de precios y las fechas son del mismo periodo.',
    'comprobacion': 'La combinación de factor_B de 0,5, pérdida máxima de 100 USD y partida del 2022-09-20 es la ganadora de H031 y H032 otra vez (6,028 con A en 38 USD en H032 y 5,929 con A en 35 USD en H031) y tiene que dar parecido con 10 semillas. Cuenta como mejora una combinación con puntaje sobre 6,028 y 12 compras al año o más, aunque aquí no es el objetivo. '
                    'Mirar el promedio por factor_B (0,4, 0,5 y 0,6) y por pérdida máxima (100, 110 y 125 USD) sobre las seis fechas, el mínimo entre fechas de cada celda y, para cada fecha, qué factor_B queda arriba: si 0,5 gana en 4 o más de las seis fechas el óptimo no es de la fecha; si cada fecha tiene su factor_B, el 0,5 de H026 y H027 era de la partida. '
                    'Mirar también las corridas quemadas, el valor final y la peor caída (pesa la mitad en el puntaje).',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 90 niveles libres, más las OA abiertas', 'inicial': 90, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 38 USD', 'inicial': 38.0, 'rango': (38.0, 38.0)},
        'factor_b': {'regla': 'factor_B fijo de 0,4, 0,5 o 0,6', 'inicial': 0.5, 'rango': (0.4, 0.6), 'opciones': [0.4, 0.5, 0.6]},
        'perdida_max': {'regla': 'Pérdida máxima fija de 100, 110 o 125 USD', 'inicial': 100.0, 'rango': (100.0, 125.0), 'opciones': [100.0, 110.0, 125.0]},
        'delta_h': {'regla': 'Cada 13 días', 'inicial': 312.0, 'rango': (312.0, 312.0)},
        'd': {'regla': 'Fecha de partida: "f2022-09-20" es no poner niveles hasta el 2022-09-20. '
                       'Niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['f2022-02-07', 'f2022-05-09', 'f2022-08-01', 'f2022-09-20', 'f2022-12-05', 'f2023-03-06']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = 0.10
PESO = 0.8


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(p.d[1:]):
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles)
