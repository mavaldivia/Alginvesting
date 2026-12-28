HIPOTESIS = {
    'id': 'H023',
    'activo': 'MSFT',
    'compara_con': 'H022',
    'cambio': 'Se pasa el borde de N de la ganadora de H022 (90 niveles) y se cruza con la pérdida máxima, que fija el tope de OA: 90, 120 o 180 niveles, '
              'pérdida máxima de 140, 160 o 180 USD y Δ de 15 o 18 días (18 combinaciones). Lo demás es la ganadora de H022: espera de 40 % antes de '
              'poner niveles, A en 36 USD, factor_B en 0,5, nivel de riesgo 14 y niveles al azar con el 80 % en la banda del 10 % bajo el precio y '
              'el 20 % parejo. Cada combinación corre 32 semillas (576 corridas).',
    'mecanismo': 'En H022 90 niveles dieron 3,40 contra 2,98 de 60 (valor final de 15.083 contra 13.122 USD, peor caída de 51,7 contra 43,2 % y OA '
                 'a la vez de 67 contra 50), y 90 es el borde de lo probado. En la mejor corrida de H022 las OA llegaron al tope de OA en el 15,3 % de las '
                 'horas (el tope va de 16 a 122 OA y las OA máximas son 78), así que con más niveles el tope puede apretar más. El tope es '
                 'floor(0,99 x valor de la cuenta / pérdida máxima): con la cuenta en 11.355 USD (el percentil 75 de esa corrida) da 62, 70 y 80 OA '
                 'con 180, 160 y 140 USD de pérdida máxima. Por eso 120 y 180 niveles se cruzan con la pérdida máxima y no se miran solos. '
                 'La pérdida máxima también es el corte de pérdida de cada OA: con 140 USD se cierra antes, y no se sabe si eso sube o '
                 'baja el puntaje (en H021 160 y 180 USD dieron 2,52 y 2,45). Con A en 36 USD, Δ de 15 días ganó a 12 en H021 (3,38 contra 3,03) y en H022 (3,32 contra 3,05), y 20 días '
                 'perdió contra 15 en H020 (1,55 contra 2,29), así que 18 días queda entre medio y no se probó.',
    'comprobacion': 'La combinación de 90 niveles, pérdida máxima de 160 USD y Δ de 15 días es la ganadora de H022 otra vez (3,831; 17.029 USD, peor '
                    'caída de 53,6 %; el promedio por semilla fue 3,928): tiene que dar parecido con 32 semillas. Cuenta como mejora una combinación '
                    'con puntaje sobre 3,831 y 12 compras al año o más. Mirar el promedio por N dentro de cada pérdida máxima: si 120 y 180 suben con '
                    '140 USD y bajan con 180 USD, el tope de OA es lo que limita; si bajan en todas, 90 era el óptimo. Mirar la peor caída (pesa la '
                    'mitad en el puntaje), el máximo de OA, y el resultado por año (2022 en +15 USD). Si la ganadora queda en un borde (180 niveles, '
                    '140 o 180 USD, Δ de 15 o de 18 días) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '90, 120 o 180 niveles libres, más las OA abiertas', 'inicial': 90, 'rango': (2, 250), 'opciones': [90, 120, 180]},
        'a': {'regla': 'Siempre 36 USD', 'inicial': 36.0, 'rango': (36.0, 36.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 140, 160 o 180 USD', 'inicial': 160.0, 'rango': (140.0, 180.0), 'opciones': [140.0, 160.0, 180.0]},
        'delta_h': {'regla': 'Cada 15 o 18 días', 'inicial': 360.0, 'rango': (360.0, 432.0), 'opciones': [360.0, 432.0]},
        'd': {'regla': 'Espera de 40 % antes de poner niveles y niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo '
                       '(la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 32},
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
