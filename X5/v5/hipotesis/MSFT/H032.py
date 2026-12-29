import pandas as pd

HIPOTESIS = {
    'id': 'H032',
    'activo': 'MSFT',
    'compara_con': 'H031',
    'cambio': 'Se prueba A en 30, 33, 35, 38 o 41 USD en las seis fechas de partida de H031 (2022-02-07, 05-09, 08-01, 09-20, 12-05 y 2023-03-06), con Δ de 13 días y 18 semillas por combinación (30 combinaciones, 540 corridas). '
              'Lo demás es la ganadora de H031: factor_B en 0,5, pérdida máxima fija de 100 USD, 90 niveles al azar con el 80 % en la banda del 10 % bajo el precio y nivel de riesgo 14.',
    'mecanismo': 'En MSFT A en 35 a 36 USD subió el puntaje de golpe: en H020 A de 28, 32 y 36 USD dio 1,56, 1,53 y 2,67, y en H021 A de 36, 40, 44 y 48 USD dio 3,10, 2,76, 2,38 y 1,70, o sea un máximo angosto. '
                 'Todo eso se midió con una sola partida, la del 2022-09-20 (espera de 40 %), y en H030 y H031 el mejor Δ y el puntaje de la combinación cambiaron con la fecha de partida (de 3,95 a 5,87 entre las seis fechas). '
                 'A es el parámetro que más movió el puntaje de MSFT después de la espera, y no se sabe si el máximo en 35 USD es de esa fecha. '
                 'Con el precio en 242 USD (el de la partida del 2022-09-20) A de 35 USD es 14 % del precio y el trailing stop B de 17,5 USD (factor_B en 0,5) es 7 %. '
                 'Esta prueba mide A en cinco valores y en seis fechas y no busca una fecha mejor. Es un camino de precios y las fechas son del mismo periodo.',
    'comprobacion': 'La combinación de A en 35 USD con partida del 2022-09-20 es la ganadora de H030 y H031 otra vez (5,929; el promedio de sus 45 semillas fue 5,993) y tiene que dar parecido con 18 semillas. Cuenta como mejora una combinación con puntaje sobre 5,929 y 12 compras al año o más, aunque aquí no es el objetivo. '
                    'Mirar el promedio por A (30, 33, 35, 38 y 41 USD) sobre las seis fechas, el mínimo entre fechas de cada A y, para cada fecha, qué A queda arriba: si 35 USD gana en 4 o más de las seis fechas el máximo no es de la fecha; si cada fecha tiene su A, el máximo angosto de H020 y H021 era de la partida. '
                    'Mirar también las corridas quemadas, el valor final y la peor caída (pesa la mitad en el puntaje).',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 90 niveles libres, más las OA abiertas', 'inicial': 90, 'rango': (2, 250)},
        'a': {'regla': 'A fijo de 30, 33, 35, 38 o 41 USD', 'inicial': 35.0, 'rango': (30.0, 41.0), 'opciones': [30.0, 33.0, 35.0, 38.0, 41.0]},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 100 USD', 'inicial': 100.0, 'rango': (100.0, 100.0)},
        'delta_h': {'regla': 'Cada 13 días', 'inicial': 312.0, 'rango': (312.0, 312.0)},
        'd': {'regla': 'Fecha de partida: "f2022-09-20" es no poner niveles hasta el 2022-09-20. '
                       'Niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 18, 'opciones': ['f2022-02-07', 'f2022-05-09', 'f2022-08-01', 'f2022-09-20', 'f2022-12-05', 'f2023-03-06']},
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
