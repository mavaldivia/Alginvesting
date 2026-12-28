HIPOTESIS = {
    'id': 'H020',
    'activo': 'AMZN',
    'compara_con': 'H019',
    'cambio': 'Se pasan los bordes de la ganadora de H019 sin tocar la espera (queda en 100 %, que es lo más lejos que llega el rango visto de AMZN): '
              'A sube a 10, 12 o 14 USD, Δ baja a 1, 2 o 3 días y factor_B pasa a 0,35, 0,5 o 0,7, todas las combinaciones (27 combinaciones). '
              'Lo demás es la ganadora de H019: pérdida máxima de 95 USD fuera de la mitad de arriba del rango visto y 85 USD dentro, nivel de '
              'riesgo 10 y 250 niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo. Cada combinación corre 20 '
              'semillas (540 corridas).',
    'mecanismo': 'En H019 la mejor (5,089; 26.724 USD, peor caída de 53,6 %, 227 OA a la vez) usó espera de 100 %, A en 10 USD y Δ de 3 días, y '
                 'queda en el borde de A y de Δ. Con espera de 100 % el promedio por Δ de 3, 5 y 7 días fue 5,00, 4,30 y 4,23 (sube hacia '
                 'los días cortos) y por A de 8, 9 y 10 USD 4,50, 4,49 y 4,54 (casi plano con espera de 100 %; con todas las esperas juntas '
                 'dio 4,16, 4,19 y 4,34). Con la cuenta en 26.724 USD y nivel 10 el tope de OA es floor(0,85 x 26.724 / 95) = 239 y la mejor '
                 'llegó a 227, así que el tope aprieta al final. En AMZN factor_B de 0,15 a 0,35 no movió nada en H014 (1,81, 1,76 y 1,78) y 0,35 es '
                 'el valor de la ganadora, pero no se probó sobre 0,35 con espera de 100 %. A más grande pide más distancia entre el precio y cada OE, y factor_B más grande '
                 'un trailing stop más ancho (B = factor_B x A: con A en 14 USD y factor_B en 0,7 es 9,8 USD, contra 3,5 USD de 10 por 0,35). '
                 'No se sabe si con A sobre 10 USD el puntaje sigue subiendo o cae como en H017 de NVDA.',
    'comprobacion': 'La combinación de A en 10 USD, Δ de 3 días y factor_B en 0,35 es la ganadora de H019 otra vez (5,089, 26.724 USD, peor caída de '
                    '53,6 %): tiene que dar parecido con 20 semillas. Cuenta como mejora una combinación con puntaje sobre 5,089 y 12 compras '
                    'al año o más. Mirar el promedio por A (10, 12, 14), por Δ (1, 2, 3 días) y por factor_B: si el puntaje sube hacia '
                    '14 USD o 1 día, el borde sigue abierto. Mirar la peor caída (pesa la mitad en el puntaje), el máximo de OA y el '
                    'resultado por año (2023 en +2.751 USD en H019 con 2022 en 0). Si la ganadora queda en un borde (A de 10 o de 14, Δ de 1 '
                    'o de 3 días, factor_B de 0,35 o de 0,7) la siguiente lo pasa.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 10, 12 o 14 USD', 'inicial': 10.0, 'rango': (10.0, 14.0), 'opciones': [10.0, 12.0, 14.0]},
        'factor_b': {'regla': 'factor_B de 0,35, 0,5 o 0,7', 'inicial': 0.35, 'rango': (0.35, 0.7), 'opciones': [0.35, 0.5, 0.7]},
        'perdida_max': {'regla': 'Pérdida máxima de 95 USD fuera de la mitad de arriba del rango visto; dentro vale 85 USD',
                        'inicial': 95.0, 'rango': (85.0, 95.0)},
        'delta_h': {'regla': 'Cada 1, 2 o 3 días', 'inicial': 72.0, 'rango': (24.0, 72.0), 'opciones': [24.0, 48.0, 72.0]},
        'd': {'regla': 'Espera de 100 % antes de poner niveles. Los niveles son al azar con el 80 % en la banda del 10 % bajo el precio y el '
                       '20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 20},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.10
PESO = 0.8
PM_ZONA = 85.0
ZONA = 0.50
ESPERA = 1.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = PM_ZONA
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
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
