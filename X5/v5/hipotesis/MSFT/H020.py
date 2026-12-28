HIPOTESIS = {
    'id': 'H020',
    'activo': 'MSFT',
    'compara_con': 'H019',
    'cambio': 'Se pasan los bordes de la ganadora de H019: la pérdida máxima baja a 140 o 160 USD (además de 180), A sube a 32 o 36 USD (además de 28), '
              'Δ sube a 20 días (además de 15) y N sube a 50 niveles (además de 40), todas las combinaciones (36 combinaciones). Lo demás es la '
              'ganadora de H019: espera de 40 % antes de poner niveles, factor_B en 0,5, nivel de riesgo 14 y niveles al azar con el 80 % en la '
              'banda del 10 % bajo el precio y el 20 % parejo. Cada combinación corre 15 semillas (540 corridas).',
    'mecanismo': 'En H019 la mejor (2,091; 10.145 USD, peor caída de 45,2 %, 34 OA a la vez) usó A en 28 USD, Δ de 15 días, espera de 45 % y pérdida '
                 'máxima de 180 USD. Los promedios por Δ de 7, 10 y 15 días fueron 1,63, 1,55 y 1,98 (Δ de 15 días es el borde y el único que '
                 'sube) y por A de 24, 28 y 32 USD 1,69, 1,79 y 1,67. La pérdida máxima de 180, 200 y 220 USD dio 1,18, 1,11 y 1,03 en H017 y 180 '
                 'USD era el borde de lo probado. En MSFT la pérdida máxima solo actúa como tope de OA: todos los cierres de H018 fueron por '
                 'trailing stop. Ejemplo: con la cuenta en 3.000 USD y nivel 14 el tope es floor(0,99 x 3.000 / 180) = 16 OA y con 140 USD '
                 '21; con la cuenta en 10.145 USD son 55 y 71, y la mejor llegó a 34, así que el tope solo aprieta los primeros años, '
                 'cuando la cuenta es chica. No se sabe si más tope en esos años sube el puntaje o solo agrega caída: en H016 y H017 más tope '
                 'subió el valor y la caída juntos. Δ de 20 días pasa el borde de H019 y no se sabe si sigue subiendo; en H018 con Δ de 30 '
                 'días la espera cambiaba poco. A en 36 USD y N en 50 pasan los bordes de H017 y H019.',
    'comprobacion': 'La combinación de pérdida máxima de 180 USD, A en 28 USD, Δ de 15 días y N de 40 con espera de 40 % es parecida a la ganadora de '
                    'H019 (espera de 45 %, 2,091, 10.145 USD, peor caída de 45,2 %; el promedio con espera de 40 % fue 1,75 contra 1,73 con 45 '
                    '%): tiene que dar parecido con 15 semillas. Cuenta como mejora una combinación con puntaje sobre 2,091 y 12 compras al año '
                    'o más. Mirar el promedio por pérdida máxima (140, 160, 180): si baja la pérdida máxima y sube el puntaje, el tope de '
                    'los primeros años importa; mirar también el resultado por año (2022 en +31 USD, 2023 en +1.524), la peor caída (pesa la '
                    'mitad en el puntaje) y el máximo de OA. Si la ganadora queda en un borde (pérdida máxima de 140, A de 36, Δ de 20 días, N '
                    'de 50) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '40 o 50 niveles libres, más las OA abiertas (que suman a la lista); al azar dos pueden caer en el mismo precio y '
                       'queda uno', 'inicial': 40, 'rango': (2, 60), 'opciones': [40, 50]},
        'a': {'regla': 'A de 28, 32 o 36 USD', 'inicial': 28.0, 'rango': (28.0, 36.0), 'opciones': [28.0, 32.0, 36.0]},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 140, 160 o 180 USD', 'inicial': 180.0, 'rango': (140.0, 180.0),
                        'opciones': [140.0, 160.0, 180.0]},
        'delta_h': {'regla': 'Cada 15 o 20 días', 'inicial': 360.0, 'rango': (360.0, 480.0), 'opciones': [360.0, 480.0]},
        'd': {'regla': 'Espera de 40 % antes de poner niveles. Los niveles son al azar con el 80 % en la banda del 10 % bajo el precio y el '
                       '20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 15},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = 0.10
PESO = 0.8
ESPERA = 0.40


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.niveles and (e.maximo - e.minimo) / e.precio < ESPERA:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles)
