HIPOTESIS = {
    'id': 'H031',
    'activo': 'ANT',
    'compara_con': 'H027',
    'cambio': 'Se prueba factor_B en 0,3, 0,5, 0,7 o 1 (el trailing stop B = factor_B x A, de 0,5 a 1,75 USD con A en 1,75 USD) y la parte de los niveles que va en la banda de 3 % en 95, 99 o 99,9 % (12 combinaciones). '
              'Lo demás es la ganadora de H027 y H030: 250 niveles al azar, A en 1,75 USD, pérdida máxima de 2.400 USD abajo y 1.200 USD con el precio en el 50 % de arriba del rango visto, Δ de 2 días, sin espera y nivel de riesgo 14. Cada combinación corre 45 semillas (540 corridas).',
    'mecanismo': 'En ANT factor_B se movió solo en H011, con la grilla y otra regla de tope: de 0,2 a 1 cambió el promedio en menos de 0,01. Desde entonces quedó fijo en 1, el máximo permitido; con A en 1,75 USD el trailing stop es de 1,75 USD, entre 1,1 y 2,2 % del precio (de 155 a 80 USD en estos 32 días). '
                 'Con la banda de 3 %, los niveles al azar y el tope de zona de hoy no se probó otro factor_B. La parte de los niveles en la banda se probó en H026 con niveles al azar (95 y 99 %: 1,100 y 1,113) y 99,9 % no. '
                 'Un trailing stop más chico cierra antes las OA con ganancia y libera el tope de OA para comprar de nuevo; uno más grande las deja correr. En 32 días, con un fondo de 98 a 80 y un alza a 155, no se sabe cuál conviene. '
                 'Con 99,9 % la parte pareja casi desaparece (0,25 niveles de 250). '
                 'Son 32 días y un solo camino de precios; por lo que pasó con las otras palancas de ANT no se espera pasar de 1,23, y la prueba mide si factor_B o el reparto mueven algo sobre el ruido.',
    'comprobacion': 'La combinación de factor_B en 1 y 99 % es la ganadora de H027 y H030 otra vez (1,228 y 1,218 de promedio con 45 y 36 semillas) y tiene que dar parecido con 45 semillas. Cuenta como mejora un promedio sobre 1,333 (la grilla de H024) con 12 compras al año o más. '
                    'Mirar el promedio por factor_B (0,3, 0,5, 0,7 y 1) y por parte en la banda (95, 99 y 99,9 %), las compras, el valor final, el máximo de OA y la peor caída (pesa la mitad). '
                    'Si la ganadora queda en 0,3 en factor_B o en 95 o 99,9 % en la banda la siguiente pasa ese borde; factor_B en 1 es el máximo permitido y no se pasa. Si gana la de siempre, factor_B y el reparto quedan fuera de lo que mueve ANT.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 1,75 USD', 'inicial': 1.75, 'rango': (1.75, 1.75)},
        'factor_b': {'regla': 'factor_B de 0,3, 0,5, 0,7 o 1', 'inicial': 1.0, 'rango': (0.3, 1.0), 'opciones': [0.3, 0.5, 0.7, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima de 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a 1.200 USD',
                        'inicial': 2400.0, 'rango': (1200.0, 2400.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Parte de los niveles en la banda de 3 % bajo el precio: "w95" es 95 %, "w999" es 99,9 %, y el resto parejo. '
                       'Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 45, 'opciones': ['w95', 'w99', 'w999']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = 0.50
ANCHO = 0.03
PM_ARRIBA = 1200.0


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
    # El precio está en el 50 % de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - UMBRAL:
        pm = PM_ARRIBA
    if not e.actualiza:
        return Ajuste(perdida_max=pm)
    peso = int(p.d[1:]) / 10 ** (len(p.d) - 1)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles, perdida_max=pm)
