HIPOTESIS = {
    'id': 'H022',
    'activo': 'GOOGL',
    'compara_con': 'H020',
    'cambio': 'Se afinan A y la pérdida máxima mirando el promedio sobre seis fechas de partida y no una sola: los niveles parten un lunes de '
              'mayo o junio de 2022 (del 2022-05-09 al 2022-06-13, seis fechas), con A en 3, 3,5 o 4 USD, pérdida máxima de 75, 80 o 90 USD '
              'fuera del 30 % de arriba del rango visto y Δ de 7 o 10 días (108 combinaciones). Lo demás es la ganadora de H020: pérdida '
              'máxima de 75 USD dentro de la zona, factor_B en 1, nivel de riesgo 14 y 250 niveles al azar con el 80 % en la banda del 10 % '
              'bajo el precio y el 20 % parejo. Cada combinación corre 5 semillas (540 corridas).',
    'mecanismo': 'En H020 la fecha de partida movió el promedio de 3,06 a 4,39 con los mismos parámetros, y en H021 las mejores de la espera de 40 % '
                 'subieron por esa fecha y no por el reparto de los niveles. Si A y la pérdida máxima se afinan sobre una sola fecha, se '
                 'afinan sobre esa suerte. Por eso se cruzan con seis fechas y se lee el promedio por A y por pérdida máxima sobre las '
                 'seis: un parámetro bueno tiene que subir en la mayoría. Ejemplo: si A de 4 USD da más que 3,5 USD en cuatro de seis fechas, se '
                 'cree; si solo en la del 2022-05-23, es la fecha. Antes de la espera, A de 3 USD ganó a 3,5 USD (2,04 y 1,43 en H014) y con '
                 'la espera de 40 % A de 3,5 ganó a 3 USD (4,17 contra 3,96 en H018), así que el orden depende de la fecha; no se probó A de 4. '
                 'La pérdida máxima de fuera de la zona de 80, 85 y 90 USD dio 2,89, 2,86 y 2,75 en H016 y de 90, 110 y 130 USD 2,73, 2,49 y '
                 '2,12 en H015: más alta empeora de a poco; con 75 USD fuera no hay regla de zona (es fija).',
    'comprobacion': 'La combinación de la fecha 2022-05-23, A en 3,5 USD, pérdida máxima de 80 USD y Δ de 7 días es la de H020 otra vez (4,349; '
                    '23.476 USD, peor caída de 59,6 %): tiene que dar parecido, con solo 5 semillas puede variar unas décimas. Mirar los promedios '
                    'por A, por pérdida máxima y por Δ sobre las seis fechas (cada uno con 180 corridas por opción en promedio) y no la mejor '
                    'combinación, que sale de elegir entre 108 con 5 semillas cada una. Mirar también cuántas de las seis fechas ganan con cada '
                    'A y cada pérdida máxima. Cuenta como mejora un promedio sobre 3,66 (el de las diez fechas de H020) y una combinación '
                    'sobre 4,349 solo se toma como pista. Si el mejor promedio queda en un borde (A de 3 o de 4, pérdida máxima de 75 o de 90, '
                    'Δ de 7 o de 10 días) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 3, 3,5 o 4 USD', 'inicial': 3.5, 'rango': (3.0, 4.0), 'opciones': [3.0, 3.5, 4.0]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 75, 80 o 90 USD fuera del 30 % de arriba del rango visto; dentro vale 75 USD',
                        'inicial': 80.0, 'rango': (75.0, 90.0), 'opciones': [75.0, 80.0, 90.0]},
        'delta_h': {'regla': 'Cada 7 o 10 días', 'inicial': 168.0, 'rango': (168.0, 240.0), 'opciones': [168.0, 240.0]},
        'd': {'regla': 'Fecha de partida: "f2022-05-23" es no poner niveles hasta el lunes 2022-05-23. Los niveles son al azar con el 80 % en la '
                       'banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 5,
              'opciones': ['f2022-05-09', 'f2022-05-16', 'f2022-05-23', 'f2022-05-30', 'f2022-06-06', 'f2022-06-13']},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.10
PESO = 0.8
PM_ZONA = 75.0
ZONA = 0.30


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    inicio = pd.Timestamp(p.d[1:])
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en el 30 % de arriba del rango visto (posición desde 0,70).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = PM_ZONA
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
