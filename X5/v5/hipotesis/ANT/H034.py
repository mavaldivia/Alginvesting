import pandas as pd

HIPOTESIS = {
    'id': 'H034',
    'activo': 'ANT',
    'compara_con': 'H027',
    'cambio': 'Se prueba la referencia de ANT (banda pareja de 3 % bajo el precio, A en 1,75 USD) con seis fechas de partida dentro de los 32 días de datos: 2026-11-17 (la de siempre), 11-20, 11-25, 12-01, 12-04 y 12-10 (6 combinaciones, 90 semillas cada una: 540 corridas). '
              'Lo demás es la ganadora de H027: 99 % de los niveles en la banda y el resto parejo, 250 niveles al azar, base de la pérdida máxima de 2.400 USD que baja a la mitad con el precio en el 50 % de arriba del rango visto, Δ de 2 días, factor_B en 1, sin espera y nivel de riesgo 14.',
    'mecanismo': 'En NVDA, GOOGL, AMZN y MSFT las referencias con USD fijos funcionaron con partidas de 2022 y se hundieron con partidas tardías; en ANT todo se midió con la sola partida del 2026-11-17 y no hay más historia (439 velas, del 2026-11-17 al 2026-12-22). '
                 'El precio de ANT va de 98 el primer día a 73,8 el 2026-11-25 (mínimo) y 158,4 el 2026-12-18 (máximo), con un cierre de 143,9 el 2026-12-22: partir el 11-20 o el 11-25 es partir cerca de la baja, y partir el 12-04 o el 12-10 es partir con el precio en 123 y 119 USD, después de la subida. '
                 'La prueba mide si la referencia aguanta partidas en medio del periodo; con menos días el valor final es menor y el puntaje baja en parte por eso, y no se puede separar. Son 32 días y un solo camino de precios, así que es de poco peso.',
    'comprobacion': 'La partida del 2026-11-17 es la de H027 otra vez (1,222 de promedio con 45 semillas y A en 1,75 USD) y tiene que dar parecido con 90 semillas. Cuenta como mejora un promedio sobre 1,333 (la grilla de H024) con 12 compras al año o más, aunque aquí no es el objetivo. '
                    'Mirar el promedio por fecha de partida (cuánto cae contra la del 11-17), el valor final, la peor caída, las compras y las corridas quemadas. '
                    'Si alguna partida da negativo o una cuenta quemada, la referencia de ANT depende de partir el primer día; si todas quedan sobre 1, no.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 1,75 USD', 'inicial': 1.75, 'rango': (1.75, 1.75)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad (1.200 USD)',
                        'inicial': 2400.0, 'rango': (1200.0, 2400.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Fecha de partida: "f2026-12-01" es no poner niveles hasta el 2026-12-01. El 99 % de los niveles va en la banda de 3 % bajo el precio y el resto parejo; '
                       'los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 90, 'opciones': ['f2026-11-17', 'f2026-11-20', 'f2026-11-25', 'f2026-12-01', 'f2026-12-04', 'f2026-12-10']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = 0.50
PESO = 0.99
ANCHO = 0.03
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
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(p.d[1:]):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles, perdida_max=pm)
