HIPOTESIS = {
    'id': 'H030',
    'activo': 'MSFT',
    'compara_con': 'H029',
    'cambio': 'Se cruza Δ de 12, 13 y 14 días (288, 312 y 336 horas) con la espera de 40, 42, 44 y 46 %, que mueven la fecha de partida de los niveles y con ella los días en que se regeneran (12 combinaciones). '
              'Lo demás es la ganadora de H029: factor_B en 0,5, pérdida máxima fija de 100 USD, A en 35 USD, 90 niveles al azar con el 80 % en la banda del 10 % bajo el precio y nivel de riesgo 14. Cada combinación corre 45 semillas (540 corridas).',
    'mecanismo': 'En H029 los promedios por Δ de 10, 12, 13, 14 y 15 días fueron 4,12, 4,79, 5,39, 5,00 y 4,65, un máximo interior en 13 días, y lo que más cambia entre los Δ es el 2026 (-661, +662, +2.481, +3.010 y +60 USD en promedio) y casi no el 2023 y el 2025. '
                 'Con el reloj de las acciones los niveles se regeneran solo en la apertura de la sesión, cada Δ días corridos desde la primera vez, así que el Δ y la fecha de partida juntos fijan en qué días cae cada regeneración. '
                 'El rango visto llega a 40, 42, 44 y 46 % del precio el 2022-09-19, el 2022-09-23, el 2022-09-27 y el 2022-10-10 (con el precio en 242,5, 237,1, 235,1 y 230,8 USD) y la primera actualización de niveles cae el 2022-09-20, el 2022-09-23, el 2022-09-28 y el 2022-10-11 con Δ de 13 días: cuatro partidas que mueven la fase hasta tres semanas. '
                 'En esa corrida de prueba la de 44 % regenera otra vez el 2022-10-11 y da lo mismo que la de 46 %, o sea que con Δ de 13 días esas dos son la misma partida. '
                 'Si el máximo en 13 días se repite con cada espera, lo que sirve es el Δ; si se mueve junto con la espera, el 13 de H029 era un efecto de la fase (en qué días caen las regeneraciones) y no de la frecuencia. '
                 'Es un camino de precios, y las esperas se miran por su fecha de partida: no se busca una espera mejor, se mide cuánto cambia el Δ óptimo con ella.',
    'comprobacion': 'La combinación de Δ de 13 días y espera de 40 % es la ganadora de H029 otra vez (5,896; 23.951 USD, peor caída de 41,9 %; el promedio de sus 36 semillas fue 5,968 con factor_B en 0,5) y tiene que dar parecido con 45 semillas. Cuenta como mejora una combinación con puntaje sobre 5,896 y 12 compras al año o más. '
                    'Mirar el promedio por Δ dentro de cada espera: si el orden 13 sobre 12 y 14 días se repite en las cuatro, es el Δ; si el mejor Δ cambia con la espera, es la fase. Mirar también el resultado de 2026 por Δ, la peor caída (pesa la mitad en el puntaje), el máximo de OA y las corridas quemadas.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 90 niveles libres, más las OA abiertas', 'inicial': 90, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 35 USD', 'inicial': 35.0, 'rango': (35.0, 35.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 100 USD', 'inicial': 100.0, 'rango': (100.0, 100.0)},
        'delta_h': {'regla': 'Cada 12, 13 o 14 días', 'inicial': 312.0, 'rango': (288.0, 336.0), 'opciones': [288.0, 312.0, 336.0]},
        'd': {'regla': 'Espera antes de poner niveles: "e42" espera a que el rango visto llegue a 42 % del precio. '
                       'Niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 45, 'opciones': ['e40', 'e42', 'e44', 'e46']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = 0.10
PESO = 0.8


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    espera = int(p.d[1:]) / 100
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.niveles and (e.maximo - e.minimo) / e.precio < espera:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles)
