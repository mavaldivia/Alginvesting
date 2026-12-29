HIPOTESIS = {
    'id': 'H028',
    'activo': 'ANT',
    'compara_con': 'H027',
    'cambio': 'Se pasan los dos bordes de H027: A en 1,6, 1,7 o 1,8 USD (el piso de la ficha es 1,5) y el ancho de la banda en 2, 2,5 o 3 veces el ATR en % (atr_pct de X3), contra 3 % fijo (12 combinaciones). '
              'Lo demás es la ganadora de H027: 99 % de los niveles en la banda y el resto parejo, 250 niveles al azar, base de la pérdida máxima de 2.400 USD que baja a la mitad con el precio en el 50 % de arriba del rango visto, Δ de 2 días, factor_B en 1, '
              'sin espera y nivel de riesgo 14. Cada combinación corre 45 semillas (540 corridas).',
    'mecanismo': 'En H027 el ancho en 1, 1,5 y 2 veces el ATR en % dio 1,037, 1,127 y 1,205 contra 1,202 con 3 % fijo: sube con el múltiplo y a 2 veces (4,2 % de ancho en la mediana) iguala al 3 %. A de 1,75, 1,875 y 2,0625 USD dio 1,167, 1,148 y 1,113 '
                 '(con 3 % fijo: 1,222, 1,207 y 1,175), y en H025 1,5 USD dio 0,86 contra 1,12 con 1,875 USD, así que entre 1,5 y 1,75 USD hay un máximo o un borde que no se ha mirado. Con 2,5 y 3 veces el ATR en % la banda mide 5,3 y 6,4 % en la mediana '
                 '(de 3,1 a 10,5 y de 3,8 a 12,5 % entre el 5 y el 95 % de las horas, con el ATR en % de 1,25 a 4,18 %). En H026 la banda fija de 4 y 5 % dio 1,11 y 1,07 contra 1,17 con 3 %, o sea que una banda más ancha no debería subir; '
                 'lo nuevo es que la banda siga a la volatilidad cerca de su borde de arriba. Son 32 días y un solo camino de precios (de 98 baja a 80 y sube a 155): ANT lleva ocho familias sin pasar de 1,23 con niveles al azar y no se espera que esto lo mueva.',
    'comprobacion': 'La combinación de banda fija de 3 % y A en 1,75 USD es de H027 otra vez (1,222 de promedio con 45 semillas, desvío de 0,027) y tiene que dar parecido; 2 veces el ATR con 1,75 USD dio 1,230. Cuenta como mejora un promedio de combinación sobre 1,333 (la grilla de H024) '
                    'con 12 compras al año o más; sobre 1,230 solo mejora el azar de H027. Mirar el promedio y el desvío por ancho (3 % fijo y 2, 2,5 y 3 veces el ATR) y por A (1,6, 1,7 y 1,8 USD), las compras, el valor final y la peor caída (pesa la mitad). '
                    'Si la ganadora queda en un borde (3 veces el ATR, A de 1,6 USD) la siguiente lo pasa; si gana 3 % fijo, el ancho que sigue al ATR no ayuda en ANT.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 1,6, 1,7 o 1,8 USD', 'inicial': 1.7, 'rango': (1.6, 1.8), 'opciones': [1.6, 1.7, 1.8]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad (1.200 USD)',
                        'inicial': 2400.0, 'rango': (1200.0, 2400.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Ancho de la banda bajo el precio: "f3" es 3 % fijo; "k25" es 2,5 veces el ATR en % (atr_pct) de la vela de actualización. El 99 % de los niveles va en la banda y el resto parejo; '
                       'los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 45, 'opciones': ['f3', 'k20', 'k25', 'k30']},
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
