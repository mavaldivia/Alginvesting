HIPOTESIS = {
    'id': 'H038',
    'activo': 'ANT',
    'compara_con': 'H024',
    'cambio': 'Se repite la ganadora de H024 (banda de 3 % bajo el precio con 95 % de los niveles, grilla pareja, 250 niveles, A en 1,875 USD, Δ de 2 días, pérdida máxima base de 2.400 USD que baja a la mitad con el precio en la mitad de arriba del rango visto y factor_B en 1) y se mueven sus vecinos de a poco: ancho de la banda de 2,6 a 3,4 % en pasos de 0,2 puntos, 100, 130, 160, 190, 220 o 250 niveles, A en 1,75, 1,875 o 2,25 USD, Δ de 1, 2 o 3 días y pérdida máxima base de 1.800 o 2.400 USD (540 combinaciones, sin azar). Lo demás es lo de H024: nivel de riesgo 14.',
    'mecanismo': 'En ANT, con niveles al azar y 30 semillas, la misma zona de H024 da 1,196 de promedio (4.192 USD) contra 1,333 de la grilla (4.651 USD), un 10 % menos. La duda es si la grilla de H024 es un pico de suerte (la mejor de 576 combinaciones) o si la grilla pareja rinde más que el azar de manera pareja. Antes de formular esta hipótesis se miró con una corrida por celda, con A en 1,875 USD, Δ de 2 días y pérdida máxima base de 2.400 USD: la combinación de H024 da 4.651 USD con peor caída de 0,7 %, igual que en H024; con 100 niveles el valor final va de 3.621 a 3.700 USD según el ancho de la banda (de 2,6 a 3,4 %), con 160 niveles de 3.955 a 4.077, con 220 de 4.295 a 4.466 y con 250 de 4.470 a 4.651. En cada cantidad de niveles el máximo es el ancho de 3,0 %. Con una corrida por celda cada número es un indicio y no una medida. Lo que se ve es que el valor sube parejo con la cantidad de niveles y baja parejo al alejarse de 3 % hacia los dos lados, sin saltos, y eso apunta a que la grilla no es un pico de suerte. Si es así, 250 niveles (el tope de ANT) es un borde que no se puede pasar. Son 32 días y un solo camino de precios.',
    'comprobacion': 'El control es la combinación de H024 (1,333; 4.651 USD en la comprobación previa): tiene que dar lo mismo. Cuenta como mejora una combinación con puntaje sobre 1,333 y 12 compras al año o más. Mirar el promedio por ancho de la banda y por cantidad de niveles: si el promedio sube con los niveles y el máximo queda en 3,0 %, la grilla es una meseta suave y 1,333 no es un pico de suerte; si el promedio por ancho sube hacia los dos lados o salta entre anchos vecinos, sí es un pico. Mirar también el promedio por A, por Δ y por pérdida máxima base, las compras, el valor final y la peor caída (pesa la mitad). Si la ganadora queda en un borde (A de 1,75 o 2,25, Δ de 1 o 3 días, base de 1.800 o 2.400 USD, ancho de 2,6 o 3,4 %) la siguiente lo pasa; con 250 niveles no se puede, porque es el tope.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'De 100 a 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [100, 130, 160, 190, 220, 250]},
        'a': {'regla': 'A de 1,75, 1,875 o 2,25 USD', 'inicial': 1.875, 'rango': (1.75, 2.25), 'opciones': [1.75, 1.875, 2.25]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 1.800 o 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad (900 a 1.200 USD)',
                        'inicial': 2400.0, 'rango': (900.0, 2400.0), 'opciones': [1800.0, 2400.0]},
        'delta_h': {'regla': 'Cada 1, 2 o 3 días', 'inicial': 48.0, 'rango': (24.0, 72.0), 'opciones': [24.0, 48.0, 72.0]},
        'd': {'regla': 'Ancho de la banda bajo el precio, en décimas de punto: "b30" es una banda de 3 %. El 95 % de los niveles va en la banda y el resto parejo; los niveles son una grilla pareja, sin azar',
              'azar': False, 'semilla': None, 'opciones': ['b26', 'b28', 'b30', 'b32', 'b34']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = 0.50
PESO = 0.95
RATIO_PM = 2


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
        pm = p.perdida_max / RATIO_PM
    if not e.actualiza:
        return Ajuste(perdida_max=pm)
    ancho = int(p.d[1:]) / 1000
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles, perdida_max=pm)
