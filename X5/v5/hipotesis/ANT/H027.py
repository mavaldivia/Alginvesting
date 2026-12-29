HIPOTESIS = {
    'id': 'H027',
    'activo': 'ANT',
    'compara_con': 'H026',
    'cambio': 'El ancho de la banda bajo el precio deja de ser fijo en 3 % y pasa a seguir la volatilidad: 1, 1,5 o 2 veces el ATR en % de la hora de actualización (atr_pct de X3), contra 3 % fijo, con A en 1,75, 1,875 o 2,0625 USD (12 combinaciones). '
              'Lo demás es la ganadora de H026: 99 % de los niveles en la banda y el resto parejo, 250 niveles al azar, base de la pérdida máxima de 2.400 USD que baja a la mitad con el precio en el 50 % de arriba del rango visto, Δ de 2 días, factor_B en 1, '
              'sin espera y nivel de riesgo 14. Cada combinación corre 45 semillas (540 corridas).',
    'mecanismo': 'En H026 la banda de 2, 3, 4 y 5 % dio 1,07, 1,17, 1,11 y 1,07 con niveles al azar: 3 % queda arriba, y es la misma para las 439 horas aunque la volatilidad cambie. El ATR en % de ANT (atr_pct) va de 1,25 % (el 5 % de las horas más bajas) a 4,18 % (el 5 % más alto) '
                 'y su mediana es 2,12 %: con 1, 1,5 y 2 veces ese valor la banda mide 2,1, 3,2 y 4,2 % en la mediana y entre 1,3 y 4,2, 1,9 y 6,3 y 2,5 y 8,4 % entre el 5 y el 95 % de las horas. Con 1,5 veces el ATR la banda queda en torno a los 3 % de H026 en promedio, '
                 'pero más angosta en las horas calmas y más ancha en las agitadas. No se sabe si el 3 % funciona porque coincide con la volatilidad típica de ANT o porque es una distancia útil en cualquier hora. A en 1,75 USD no se ha probado (en H026 1,875, 2,0625 y 2,25 dieron 1,135, 1,103 y 1,083). '
                 'Son 32 días y un solo camino de precios (de 98 baja a 80 y sube a 155); con 12 combinaciones y 45 semillas elegir la mejor pesa menos que en las hipótesis de 576 grillas, pero 32 días siguen siendo pocos.',
    'comprobacion': 'La combinación de banda fija de 3 % y A en 1,875 USD es la ganadora de H026 otra vez (1,205 de promedio con 24 semillas; 4.216 USD, peor caída de 0,7 %, 198 compras) y tiene que dar parecido con 45 semillas. Cuenta como mejora un promedio de combinación sobre 1,333 (la grilla de H024) '
                    'con 12 compras al año o más; sobre 1,205 solo mejora el azar. Mirar el promedio y el desvío por ancho (3 % fijo y 1, 1,5 y 2 veces el ATR) y por A, las compras, el valor final y la peor caída (pesa la mitad). '
                    'Si la ganadora queda en un borde (1 o 2 veces el ATR, A de 1,75 o 2,0625 USD) la siguiente lo pasa; si gana el 3 % fijo, el ancho seguir a la volatilidad no ayuda en ANT.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 1,75, 1,875 o 2,0625 USD', 'inicial': 1.875, 'rango': (1.75, 2.0625), 'opciones': [1.75, 1.875, 2.0625]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad (1.200 USD)',
                        'inicial': 2400.0, 'rango': (1200.0, 2400.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Ancho de la banda bajo el precio: "f3" es 3 % fijo; "k15" es 1,5 veces el ATR en % (atr_pct) de la vela de actualización. El 99 % de los niveles va en la banda y el resto parejo; '
                       'los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 45, 'opciones': ['f3', 'k10', 'k15', 'k20']},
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
