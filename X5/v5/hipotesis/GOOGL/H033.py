import pandas as pd

HIPOTESIS = {
    'id': 'H033',
    'activo': 'GOOGL',
    'compara_con': 'H029',
    'cambio': 'Se prueba la referencia robusta de GOOGL con partidas tardías, con el precio ya alto: 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01, más la del 2022-05-23 como control (6 combinaciones, 90 semillas cada una, 540 corridas). '
              'Lo demás es la referencia de H030 a H032: banda de 10 % bajo el precio con 99 % de los niveles en ella y el resto parejo, 250 niveles al azar, A en 3,5 USD, pérdida máxima fija de 70 USD, Δ de 7 días, factor_B en 1 y nivel de riesgo 14.',
    'mecanismo': 'En GOOGL todo lo medido parte entre mayo y junio del 2022, con el precio en 109,6 USD el 2022-05-23, y hoy el precio es otro (mediana de 332,9 USD en 2026 y cierre de 288,8 al final de los datos); lo que se puede esperar de una partida en vivo se parece más a una partida tardía (125,9 USD el 2023-06-05, 136,6 el 2024-01-02, 181,7 el 2024-07-01, 191,0 el 2025-01-02 y 174,8 el 2025-07-01). '
                 'En NVDA (H036) A y la pérdida máxima fijas en USD con partidas tardías destruyeron la cuenta (de 3,3 a negativo) y el 3,3 era del precio de 2022, y no se ha mirado si pasa en GOOGL. '
                 'A de 3,5 USD y la pérdida máxima de 70 USD fijan además el tope de OA, floor(0,99 x cuenta / pérdida máxima): con la cuenta en 3.000 USD son 42 OA. '
                 'Esta prueba mide una fecha por partida con 90 semillas y no busca una fecha mejor; si GOOGL se hunde con las tardías, el siguiente paso es atar A y la pérdida máxima al precio. Es un camino de precios.',
    'comprobacion': 'La combinación de la partida del 2022-05-23 es la referencia p10 de H030 a H032 otra vez (5,23 de promedio por fecha en H032) y tiene que dar parecido con 90 semillas. Cuenta como mejora una combinación con puntaje sobre 6,232 y 12 compras al año o más, aunque aquí no es el objetivo. '
                    'Mirar el promedio por fecha de partida (cuánto cae contra la del 2022-05-23), el resultado de cada año, la peor caída (pesa la mitad en el puntaje), las compras, el máximo de OA y las corridas quemadas. '
                    'Si las partidas del 2024 y 2025 dan 3 o más, la referencia sirve con el precio alto; si dan menos de 1 o negativo, GOOGL queda con el mismo problema de NVDA.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 3,5 USD', 'inicial': 3.5, 'rango': (3.5, 3.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 70 USD', 'inicial': 70.0, 'rango': (70.0, 70.0)},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'Banda y fecha de partida: "b10_w99@2024-07-01" es banda de 10 % bajo el precio con 99 % de los niveles en ella y el resto parejo, sin poner niveles hasta el 2024-07-01. '
                       'Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 90, 'opciones': ['b10_w99@2022-05-23', 'b10_w99@2023-06-05', 'b10_w99@2024-01-02', 'b10_w99@2024-07-01', 'b10_w99@2025-01-02', 'b10_w99@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    regla, fecha = p.d.split('@')
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return None
    ancho_txt, peso_txt = regla.split('_')
    ancho = int(ancho_txt[1:]) / 100
    peso = int(peso_txt[1:]) / 10 ** (len(peso_txt) - 1)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles)
