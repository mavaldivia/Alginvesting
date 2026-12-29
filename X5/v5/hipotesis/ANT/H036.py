import pandas as pd

HIPOTESIS = {
    'id': 'H036',
    'activo': 'ANT',
    'compara_con': 'H035',
    'cambio': 'El número de niveles baja a 6 cuando el RSI de 14 horas (rsi_14 de X3) está bajo 40, 50 o 55, o sobre 65 o 55, en la hora de actualización; si no, 250 (12 combinaciones con el control sin RSI, 45 semillas cada una: 540 corridas). Lo demás es la ganadora de H035: A en 1,75 USD, 99 % de los niveles en la banda de 3 % bajo el precio y el resto parejo, pérdida máxima base de 2.400 USD que baja a la mitad con el precio en el 50 % de arriba del rango visto, Δ de 2 días, factor_B en 1 y nivel de riesgo 14.',
    'mecanismo': 'En ANT se probó que la regla de la pérdida máxima por la posición en el rango sirve (H015 a H018), y que A y la banda atadas a la volatilidad no mejoran la referencia (H027, H033, H035). El RSI de 14 horas mide si el precio viene bajando o subiendo rápido; la idea es no tener niveles armados justo después de una baja o una subida fuerte. El RSI de ANT va de 0 a 85 (mediana 54; la mitad central de las horas entre 44 y 63; 438 velas, un solo camino de precios, 32 días). Con 6 niveles en vez de 250 casi no hay compras nuevas hasta la próxima actualización, o sea que es una pausa casi total; no se usa 0 porque la ficha pide al menos 2 niveles, y con 2 una corrida de prueba dejó 1 después de ajustar los niveles al paso de precio. En una comprobación de una semilla antes de correr, con umbrales de RSI bajo 30 a 50 y sobre 60 a 70 (una prueba previa, con otros umbrales que esta lista) el valor final fue de 4.281 a 4.292 USD contra 4.290 USD sin RSI y las compras de 187 a 210: las pausas casi no cambian el resultado con una semilla; la prueba con 45 semillas dirá si hay algo más fino. Son 32 días y un solo camino de precios, así que es de poco peso.',
    'comprobacion': 'La combinación sin RSI es la ganadora de H035 otra vez (1,240 de promedio con 108 semillas) y tiene que dar parecido con 45 semillas. Cuenta como mejora un promedio sobre 1,333 (la grilla de H024) con 12 compras al año o más. Mirar el promedio por regla de RSI, el valor final, la peor caída, las compras y las corridas quemadas. Si ninguna regla pasa de 1,25, el RSI queda descartado como palanca para ANT; con esta hipótesis ANT lleva 37 hipótesis sin pasar de 1,33 en los mismos 32 días.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas; con el RSI fuera de la zona, 6 niveles hasta la próxima actualización', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 1,75 USD', 'inicial': 1.75, 'rango': (1.75, 1.75)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad (1.200 USD)',
                        'inicial': 2400.0, 'rango': (1200.0, 2400.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'RSI de 14 horas (rsi_14 de X3): "r40_70" es dejar solo 6 niveles si el RSI está bajo 40 o sobre 70 en la hora de actualización; "r0_100" es siempre. El 99 % de los niveles va en la banda de 3 % bajo el precio y el resto parejo; '
                       'los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 45, 'opciones': ['r0_100', 'r0_65', 'r0_55', 'r40_100', 'r40_65', 'r40_55', 'r50_100', 'r50_65', 'r50_55', 'r55_100', 'r55_65', 'r55_55']},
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


def _rsi(e):
    """RSI de 14 horas de la vela anterior; None si X3 aún no lo trae."""
    v = e.mercado.get('rsi_14') if e.mercado else None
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
    bajo_txt, alto_txt = p.d[1:].split('_')
    rsi = _rsi(e)
    # Con el RSI fuera de la zona quedan solo 6 niveles (con 2 la normalización dejó 1 en una corrida y la ficha pide al menos 2) hasta la próxima actualización.
    n = p.n
    if rsi is not None and (rsi < int(bajo_txt) or rsi > int(alto_txt)):
        n = N_PAUSA
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles, perdida_max=pm)
