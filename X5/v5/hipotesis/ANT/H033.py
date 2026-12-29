HIPOTESIS = {
    'id': 'H033',
    'activo': 'ANT',
    'compara_con': 'H027',
    'cambio': 'El ancho de la banda bajo el precio sigue la volatilidad con múltiplos mayores: 2,5, 3, 3,5 o 4 veces el ATR en % de la hora de actualización (atr_pct de X3), contra 3 % fijo (5 combinaciones, 108 semillas cada una: 540 corridas). '
              'Lo demás es la ganadora de H027: A en 1,75 USD, 99 % de los niveles en la banda y el resto parejo, 250 niveles al azar, base de la pérdida máxima de 2.400 USD que baja a la mitad con el precio en el 50 % de arriba del rango visto, Δ de 2 días, factor_B en 1, sin espera y nivel de riesgo 14.',
    'mecanismo': 'En H027 el ancho de 1, 1,5 y 2 veces el ATR dio 1,037, 1,127 y 1,205 (3 % fijo, 1,202), o sea que sube con el múltiplo, y 2 veces el ATR quedó en el borde de lo probado. '
                 'El ATR en % de ANT va de 1,25 a 4,18 % entre el 5 y el 95 % de las horas, con mediana de 2,12 %: con 2,5, 3, 3,5 y 4 veces la banda mide 5,3, 6,4, 7,4 y 8,5 % en la mediana. '
                 'Con bandas fijas, 4 y 5 % dieron 1,11 y 1,07 contra 1,17 de 3 % (H026), así que una banda más ancha en promedio no debería subir; la prueba mide si la banda ancha que se ajusta a la volatilidad (angosta en las horas calmas) se comporta distinto de una ancha fija. '
                 'No se sabe si 3 % es un máximo o si coincide con 2 veces el ATR; esta prueba cierra ese borde. Son 32 días y un solo camino de precios.',
    'comprobacion': 'La banda fija de 3 % (f3) es la ganadora de H027 otra vez (1,222 de promedio con 45 semillas y A en 1,75 USD) y tiene que dar parecido con 108 semillas. Cuenta como mejora un promedio sobre 1,333 (la grilla de H024) con 12 compras al año o más; sobre 1,23 solo mejora el azar. '
                    'Mirar el promedio por múltiplo (2,5, 3, 3,5 y 4 veces el ATR), las compras, el valor final y la peor caída (pesa la mitad). '
                    'Si el promedio baja con cada múltiplo desde 2,5, 2 veces el ATR queda como el máximo de la familia del ATR y no hay más borde por probar.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 1,75 USD', 'inicial': 1.75, 'rango': (1.75, 1.75)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad (1.200 USD)',
                        'inicial': 2400.0, 'rango': (1200.0, 2400.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Ancho de la banda bajo el precio: "f3" es 3 % fijo; "k30" es 3 veces el ATR en % (atr_pct) de la vela de actualización. El 99 % de los niveles va en la banda y el resto parejo; '
                       'los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 108, 'opciones': ['f3', 'k25', 'k30', 'k35', 'k40']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = 0.50
PESO = 0.99
ANCHO_FIJO = 0.03
RATIO_PM = 2


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def _atr_pct(e):
    """ATR en % del precio de X3 (atr_pct); None si aún no la trae."""
    v = e.mercado.get('atr_pct') if e.mercado else None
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
    atr = _atr_pct(e)
    if p.d != 'f3' and atr is not None:
        ancho = int(p.d[1:]) / 10 * atr
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles, perdida_max=pm)
