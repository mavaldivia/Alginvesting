HIPOTESIS = {
    'id': 'H016',
    'activo': 'GOOGL',
    'compara_con': 'H015',
    'cambio': 'Se pasan los bordes de la ganadora de H015 (más tope de OA con el precio arriba en el rango visto): la zona de arriba pasa a '
              '10, 20 o 30 % del rango, la pérdida máxima de dentro de la zona baja a 65, 70 o 75 USD y la de fuera a 80, 85 o 90 USD. '
              'Todas las combinaciones (27 combinaciones). Nivel de riesgo en 14. Los niveles son los de H015: 250 al azar con el 80 % '
              'en la banda del 10 % bajo el precio y el 20 % parejo, regenerados cada 7 días. Cada combinación corre 20 semillas (540 '
              'corridas). A en 3 USD y factor_B en 1.',
    'mecanismo': 'En H015 la mejor (3,042; 17.412 USD, peor caída de 61,8 %) tuvo la zona de arriba más angosta que se probó (30 %) y la pérdida '
                 'máxima de fuera más baja (90 USD): con zonas de 30, 50 y 70 % el promedio fue 3,03, 3,00 y 2,99, y con pérdida '
                 'máxima de fuera de 90, 110 y 130 USD, 2,73, 2,49 y 2,12. Es decir, mientras más cerca de 75 USD (la de dentro), '
                 'mejor, y mientras más angosta la zona, mejor o igual. Ejemplo con la cuenta en 10.000 USD y nivel 14: con 75 USD el '
                 'tope de OA es floor(0,99 x 10.000 / 75) = 132 y con 90 USD es 110; con 65 USD sería 152 y con 80 USD, 123. La '
                 'pérdida máxima de 65 USD fija se rompe (L011, 0,68 de promedio), pero aquí solo vale cuando el precio está en la '
                 'zona, así que se prueba con cuidado. Las zonas de 10 y 20 % son cuando el precio está en la punta del rango, o sea '
                 'cerca del máximo visto. No se sabe si hay un óptimo adentro o si el puntaje solo sigue subiendo hacia la regla '
                 'casi fija (una zona angosta con un tope un poco más alto adentro).',
    'comprobacion': 'La combinación de zona de 30 %, pérdida máxima de dentro de 75 USD y de fuera de 90 USD es la ganadora de H015 (promedio de '
                    '3,078 por semilla con 15 semillas, 17.412 USD, peor caída de 61,8 %, puntaje 3,042) y tiene que dar lo mismo con las '
                    'mismas 15 primeras semillas. Cuenta como mejora una combinación con puntaje sobre 3,042 y 12 compras al año o más. '
                    'Mirar el promedio por zona y por pérdida máxima de fuera: si bajan hacia el borde (zona de 10, 80 USD) el óptimo '
                    'estaba más allá. Mirar peor caída y máximo de OA. Si la ganadora queda en un borde (zona de 10 o de 30 %, '
                    'pérdida máxima de dentro de 65 o de 75, de fuera de 80 o de 90) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de fuera de la zona de 80, 85 o 90 USD; dentro de la zona vale 65, 70 o 75 USD (va en la '
                                 'etiqueta d)', 'inicial': 90.0, 'rango': (65.0, 90.0), 'opciones': [80.0, 85.0, 90.0]},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'Tamaño de la zona de arriba y pérdida máxima de dentro: "arriba20_70" es el precio en el 20 % de arriba del rango '
                       'visto con 70 USD dentro de la zona. Los niveles son al azar con el 80 % en la banda del 10 % bajo el precio y '
                       'el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 20,
              'opciones': [f'arriba{u}_{z}' for u in (10, 20, 30) for z in (65, 70, 75)]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.10
PESO = 0.8


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    zona, pm_zona = p.d.split('_')
    tamano = int(zona[len('arriba'):]) / 100
    pos = _posicion(e)
    pm = p.perdida_max
    # 'arriba20': el precio está en el 20 % de arriba del rango visto (posición desde 0,80).
    if pos is not None and pos >= 1.0 - tamano:
        pm = float(pm_zona)
    if not e.actualiza:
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
