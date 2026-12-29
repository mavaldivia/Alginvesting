import pandas as pd

HIPOTESIS = {
    'id': 'H037',
    'activo': 'ANT',
    'compara_con': 'H036',
    'cambio': 'Se prueba dejar solo 6 niveles hasta la próxima actualización cuando el precio está más de 4, 7, 10 o 14 % bajo su máximo de 50 horas (drawdown_50 de X3), contra no pausar nunca (5 combinaciones, 108 semillas cada una: 540 corridas). Lo demás es lo de H036: 250 niveles al azar con el 99 % en la banda de 3 % bajo el precio, A en 1,75 USD, factor_B en 1, pérdida máxima base de 2.400 USD (1.200 con el precio en el 50 % de arriba del rango visto) y Δ de 2 días.',
    'mecanismo': 'En H036 pausar con el RSI de 14 horas bajo un piso no cambió nada y sobre 55 bajó el puntaje; la memoria de ANT dice que ya van 36 hipótesis sobre los mismos 32 días (439 velas de hora) sin pasar de 1,33. Esta prueba usa otra variable, la caída desde el máximo de 50 horas, que no se había mirado: en ANT va de 0 a -26 % (mediana de -3,2 %, un cuarto de las horas bajo -7,3 %). Antes de formular esta hipótesis se miró en cuatro semillas (0 a 3, valor final con peor caída de 0,7 % en todas): sin pausa 4.290, 4.425, 4.282 y 4.271 USD; con 4 % 4.278, 4.426, 4.268 y 4.258; con 7 % 4.285, 4.420, 4.277 y 4.268; con 10 y 14 % lo mismo que sin pausa. Con cuatro semillas esto es un indicio: la pausa no cambia el valor final más de 13 USD, y con 10 y 14 % da lo mismo que sin pausa. El precio está más de 10 % bajo su máximo de 50 horas en 13,6 % de las horas y más de 14 % en 10,8 %, así que no es que la pausa no pueda activarse; no se sabe por qué no cuenta. Una lectura posible, no medida, es que con Δ de 2 días hay unas 16 actualizaciones en los 32 días y las primeras caen antes de que exista drawdown_50 (necesita 50 horas de historia). No hay forma de separar más con 439 velas: es un camino de precios y con 108 semillas se mide el error entre semillas y no otra partida.',
    'comprobacion': 'La referencia es la combinación sin pausa (c0), la misma de H034 y H036 (1,226 y 1,232), y 1,333 la mejor de ANT, H024. Cuenta como mejora una combinación con puntaje sobre 1,333 y 12 compras al año o más. Mirar el promedio por umbral (0, 4, 7, 10 y 14 %), el valor final, la peor caída, las corridas quemadas y las compras. Si todas dan lo mismo que sin pausa (a menos de 0,01 de puntaje), la caída desde el máximo queda descartada como variable de pausa para ANT, igual que el RSI.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas; con el precio más de un umbral bajo su máximo de 50 horas, 6 niveles hasta la próxima actualización', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 1,75 USD', 'inicial': 1.75, 'rango': (1.75, 1.75)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad (1.200 USD)',
                        'inicial': 2400.0, 'rango': (1200.0, 2400.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Caída desde el máximo de 50 horas (drawdown_50 de X3): "c8" es dejar solo 6 niveles si el precio está más de 8 % bajo ese máximo en la hora de actualización; "c0" es no pausar nunca. El 99 % de los niveles va en la banda de 3 % bajo el precio y el resto parejo; '
                       'los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 108, 'opciones': ['c0', 'c4', 'c7', 'c10', 'c14']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = 0.50
PESO = 0.99
ANCHO_FIJO = 0.03
RATIO_PM = 2
N_PAUSA = 6


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def _caida_50(e):
    """Caída desde el máximo de 50 horas (drawdown_50 de X3, negativo) de la vela anterior; None si aún no existe."""
    v = e.mercado.get('drawdown_50') if e.mercado else None
    if v is None or v != v:
        return None
    return float(v)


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
    ancho = ANCHO_FIJO
    umbral = int(p.d[1:]) / 100
    caida = _caida_50(e)
    # Con el precio más de `umbral` bajo su máximo de 50 horas quedan solo 6 niveles (con 2 la normalización dejó 1 en una corrida y la ficha pide al menos 2) hasta la próxima actualización.
    n = p.n
    if umbral > 0 and caida is not None and caida < -umbral:
        n = N_PAUSA
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles, perdida_max=pm)
