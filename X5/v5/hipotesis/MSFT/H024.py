HIPOTESIS = {
    'id': 'H024',
    'activo': 'MSFT',
    'compara_con': 'H023',
    'cambio': 'Se afinan las tres cosas que quedaron abiertas en H023: A en 35, 36 o 37 USD, Δ de 12, 14 o 15 días y la espera, que fija la fecha de partida de '
              'los niveles: sin espera, o de 25, 40 o 55 % (36 combinaciones). Lo demás es la ganadora de H023: 90 niveles, pérdida máxima de 140 USD, '
              'factor_B en 0,5, nivel de riesgo 14 y niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo. Cada '
              'combinación corre 24 semillas (864 corridas).',
    'mecanismo': 'En H022 A de 34, 36 y 38 USD dio 3,06, 3,36 y 3,15 y 35 y 37 no se han probado: con A en 36 en un máximo angosto, esos dos dicen si es un pico o '
                 'una meseta. Δ de 15 días dio 3,32 contra 3,05 de 12 días en H022, y en H023 Δ de 18 días bajó a 1,97 desde 3,56 de 15 días; 14 días no se probó. La espera de 40 % '
                 'se fijó en H020 y no se ha movido desde entonces. En H019 la espera de 35, 40 y 45 % dio 1,68, 1,75 y 1,73 con A de 24 a 32 USD, otro régimen de A. '
                 'Calculado desde las velas (hay unas horas de diferencia con el motor), el rango visto llega a 25, 40 y 55 % del precio el 2022-02-24 '
                 '(precio de 272,0 USD), el 2022-09-19 (242,5) y el 2022-11-03 (216,2); sin espera los niveles parten el 2022-01-03. En la mejor corrida de H023 '
                 'el 2022 dio +29 USD, o sea que casi no opera la caída de ese año, y la fecha de partida podría importar poco. También podría ser que 40 % esté '
                 'elegido mirando el 2022: el mínimo visto hasta 2024 fue 211,8 USD y 55 % parte solo un 2 % sobre él. Si 55 % gana, puede ser por eso y no por '
                 'la espera; por eso se cruza con sin espera y con 25 %. No se sabe cuál de las dos lecturas es.',
    'comprobacion': 'La combinación de A en 36 USD, Δ de 15 días y espera de 40 % es la mejor de H023 otra vez (4,232; 17.990 USD, peor caída de 45,7 %): tiene '
                    'que dar parecido con 24 semillas. Cuenta como mejora una combinación con puntaje sobre 4,232 y 12 compras al año o más. Mirar el promedio por '
                    'espera: si sin espera y 25 % dan parecido a 40 %, la espera no es lo que sostiene el resultado; si 55 % queda sobre todas y '
                    '25 % y sin espera bajan mucho, cuesta separar una buena fecha de una fecha elegida mirando 2022. Mirar el promedio por A (35, 36 y 37: '
                    'si 36 sigue arriba, el máximo es angosto de verdad) y por Δ, la peor caída (pesa la mitad en el puntaje), el máximo de OA, las corridas '
                    'quemadas y el resultado de 2022. Si la ganadora queda en un borde (A de 35 o de 37, Δ de 12 o de 15, sin espera o 55 %) la siguiente '
                    'lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 90 niveles libres, más las OA abiertas', 'inicial': 90, 'rango': (2, 250)},
        'a': {'regla': 'A de 35, 36 o 37 USD', 'inicial': 36.0, 'rango': (35.0, 37.0), 'opciones': [35.0, 36.0, 37.0]},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 140 USD', 'inicial': 140.0, 'rango': (140.0, 140.0)},
        'delta_h': {'regla': 'Cada 12, 14 o 15 días', 'inicial': 360.0, 'rango': (288.0, 360.0), 'opciones': [288.0, 336.0, 360.0]},
        'd': {'regla': 'Espera antes de poner niveles: "e40" es esperar a que el rango visto llegue al 40 % del precio, "e00" es no esperar. Niveles al azar con el '
                       '80 % en la banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 24, 'opciones': ['e00', 'e25', 'e40', 'e55']},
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
