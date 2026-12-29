HIPOTESIS = {
    'id': 'H028',
    'activo': 'AMZN',
    'compara_con': 'H027',
    'cambio': 'A deja de ser fijo en 15 USD y se prueba como 9, 11 o 13 veces el ATR de 14 horas (atr_14 de X3) de la hora de actualización, con piso de 8 USD y tope de 30 USD, contra 15 USD fijos; se cruza con la banda de 6, 7 u 8 % bajo el precio (12 combinaciones). '
              'Lo demás es la ganadora de H027: 99,5 % de los niveles en la banda y el resto parejo, 250 niveles al azar, pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto y 74 USD dentro, factor_B en 0,1, Δ de 3 días, espera de 100 % antes de poner niveles '
              'y nivel de riesgo 14. Cada combinación corre 45 semillas (540 corridas).',
    'mecanismo': 'En H027 A de 13, 14 y 15 USD dio 9,01, 8,97 y 9,28 (con banda de 7 %: 9,28, 9,38 y 9,65), y por año el cambio va en sentidos opuestos: de 13 a 15 USD el 2023 baja de +6.590 a +5.499 USD y el 2026 sube de +14.607 a +16.082. '
                 'El ATR de 14 horas mediano de AMZN es 0,95 en 2023, 1,32 en 2022, 1,19 en 2024, 1,54 en 2025 y 1,82 en 2026, y 15 USD son 15,8 veces el ATR en 2023 y 8,2 en 2026; con 9, 11 y 13 veces el ATR, A mide 8,5, 10,4 y 12,3 USD en 2023 y 16,4, 20,0 y 23,7 en 2026, '
                 'o sea que baja en el año en que A menor gana y sube en el año en que A mayor gana. En GOOGL A que sigue al precio o al ATR perdió contra A fijo y en MSFT A como porcentaje del precio también, pero en AMZN no se ha probado, y en AMZN A es 13,1 % del precio de 2022 y 6,0 % del de 2026 (precio mediano de 114,4 y 250,7 USD). '
                 'No se sabe si el efecto por año viene del precio, de la volatilidad o es un camino de precios; el piso y el tope (8 y 30 USD) son del diseño y no de una medida. La banda de 7 % fue la mejor en H027 (9,44 contra 9,13 y 8,69 con 8 y 9 %) y 6 % con 99,5 % no se ha probado.',
    'comprobacion': 'La combinación de banda de 7 % y A en 15 USD fijos es la ganadora de H027 otra vez (9,657; 46.459 USD, peor caída de 56,3 %; el promedio de sus 22 semillas fue 9,729) y tiene que dar parecido con 45 semillas. Cuenta como mejora una combinación con puntaje sobre 9,657 y 12 compras al año o más. '
                    'Mirar el promedio por regla de A (15 USD fijos y 9, 11 y 13 veces el ATR) y por banda, el resultado por año (2023 y 2026, donde A fijo se divide), la peor caída (pesa la mitad en el puntaje), el máximo de OA y las corridas quemadas. '
                    'Si la ganadora queda en un borde (9 o 13 veces el ATR, banda de 6 u 8 %) la siguiente lo pasa; si gana 15 USD fijos, A que sigue al ATR no ayuda en AMZN.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A fijo en 15 USD o k veces el ATR de 14 horas de la hora de actualización (k de 9, 11 o 13), entre 8 y 30 USD (va en la etiqueta d)',
              'inicial': 15.0, 'rango': (8.0, 30.0)},
        'factor_b': {'regla': 'Siempre 0,1', 'inicial': 0.1, 'rango': (0.1, 0.1)},
        'perdida_max': {'regla': 'Pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto; dentro vale 74 USD',
                        'inicial': 85.0, 'rango': (74.0, 85.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Banda de los niveles y regla de A: "b7_k11" es el 99,5 % de los niveles en el 7 % de abajo del precio y A igual a 11 veces el ATR de 14 horas; "b7_f15" deja A fijo en 15 USD. '
                       'Espera de 100 % antes de poner niveles (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 45, 'opciones': ['b6_f15', 'b6_k9', 'b6_k11', 'b6_k13', 'b7_f15', 'b7_k9', 'b7_k11', 'b7_k13', 'b8_f15', 'b8_k9', 'b8_k11', 'b8_k13']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.50
ESPERA = 1.0
PM_ZONA = 74.0
PESO = 0.995
A_FIJO = 15.0
A_MIN = 8.0
A_MAX = 30.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def _atr(e):
    """ATR de 14 horas de X3 (atr_14), en USD; None si aún no la trae."""
    v = e.mercado.get('atr_14') if e.mercado else None
    if v is None or v != v:
        return None
    return float(v)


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
    ancho_txt, a_txt = p.d.split('_')
    ancho = int(ancho_txt[1:]) / 100
    a = A_FIJO
    atr = _atr(e)
    if a_txt[0] == 'k' and atr is not None:
        a = min(max(int(a_txt[1:]) * atr, A_MIN), A_MAX)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, a=a, perdida_max=pm)
