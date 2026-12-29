import pandas as pd

HIPOTESIS = {
    'id': 'H036',
    'activo': 'NVDA',
    'compara_con': 'H034',
    'cambio': 'Se prueba la ganadora de H034 con partidas tardías, con el precio ya sobre 49 USD: 2023-09-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01, más la de siempre (2022-01-24) como control, y con la pérdida máxima de fuera de la zona en 65, 100 o 150 USD (la de dentro vale 0,615 de la de fuera: 40, 61,5 y 92,3 USD). Son 18 combinaciones con 30 semillas (540 corridas). '
              'Lo demás es la ganadora de H032 y H034: A en 6 USD, 80 % de los niveles en la banda de 6 % bajo el precio y el resto parejo, 250 niveles al azar, factor_B en 0,7, zona de 30 % de arriba del rango visto, espera de 35 %, Δ de 2 días y nivel de riesgo 14.',
    'mecanismo': 'En NVDA todo lo medido parte con el precio entre 12 y 23 USD (2022); hoy el precio ronda los 200 USD (197,8 de mediana en 2026), así que lo que se puede esperar de una partida en vivo se parece más a una partida tardía que al 3,3. '
                 'En una comprobación de una semilla antes de correr, con la combinación de hoy (A en 6 USD, 65 y 40 USD), el valor final es de 36.015 USD con la partida del 2022-01-24 (precio de 22,9 USD), 30.696 con la del 2024-01-02 (49,0 USD) y de 2.131 con la del 2023-09-01 (49,2 USD; con otra semilla 27.637), y baja a 624 USD con la del 2024-07-01 (121,5 USD, 71 compras), 1.004 con la del 2025-01-02 (136,4 USD, 71 compras) y 2.800 con la del 2025-07-01 (156,5 USD): con el precio alto la cuenta casi se destruye. '
                 'A de 6 USD es 26 % del precio con 22,9 USD, 12 % con 49 USD y 4 % con 156,5 USD, y la pérdida máxima fija además el tope de OA, floor(0,99 x cuenta / pérdida máxima): con la cuenta en 3.000 USD son 45, 29 y 19 OA con 65, 100 y 150 USD. '
                 'Una lectura posible, no medida OA por OA, es que con el precio alto una pérdida máxima de 65 USD cierra las OA con pérdida en una baja corta y que 45 OA a la vez gastan la cuenta; con 100 o 150 USD son menos OA y cada una aguanta más. No se sabe si la pérdida máxima fija en USD es lo que falla o si lo que falla es A fijo en USD, que aquí no se mueve. '
                 'Es un camino de precios y las fechas son del mismo periodo.',
    'comprobacion': 'La combinación de 65 USD con partida del 2022-01-24 es la ganadora de H032 y H034 otra vez (3,324 y 3,342 de promedio con 60 semillas; 3,343 con 30 en H035) y tiene que dar parecido con 30 semillas. Cuenta como mejora una combinación con puntaje sobre 3,324 y 12 compras al año o más, aunque aquí no es el objetivo. '
                    'Mirar el promedio por fecha de partida (cuánto cae contra la del 2022-01-24) y por pérdida máxima (65, 100 y 150 USD), el mínimo entre fechas de cada una, las corridas quemadas, el valor final y la peor caída (pesa la mitad en el puntaje). '
                    'Si 100 o 150 USD suben el promedio de las partidas tardías sin bajar la del 2022, la pérdida máxima en USD es lo que había que mover; si las partidas tardías siguen destruidas con todas, hay que mover A o la forma de los niveles con el precio.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65, 100 o 150 USD fuera de la zona de 30 % de arriba del rango visto; dentro vale 0,615 de ese valor',
                        'inicial': 65.0, 'rango': (40.0, 150.0), 'opciones': [65.0, 100.0, 150.0]},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Fecha de partida: "f2024-07-01" es no poner niveles hasta el 2024-07-01, además de la espera de 35 % del rango visto. '
                       'Niveles al azar con el 80 % en la banda del 6 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 30, 'opciones': ['f2022-01-24', 'f2023-09-01', 'f2024-01-02', 'f2024-07-01', 'f2025-01-02', 'f2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO = 0.8
ANCHO = 0.06
ZONA = 0.30
PM_ZONA_REL = 40.0 / 65.0
ESPERA = 0.35


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    pm = p.perdida_max * PM_ZONA_REL if (pos is not None and pos >= 1.0 - ZONA) else p.perdida_max
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando aunque el rango visto
    # baje del umbral porque el precio subió.
    if not e.actualiza or e.ts < pd.Timestamp(p.d[1:]) or (not e.niveles and ancho_rango < ESPERA):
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
