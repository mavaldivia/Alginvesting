HIPOTESIS = {
    'id': 'H032',
    'activo': 'ANT',
    'compara_con': 'H027',
    'cambio': 'La banda pareja de 3 % bajo el precio se cambia por una forma normal centrada 2 o 3 % bajo el precio, con desviación estándar de 1, 1,5 o 2 % del precio (6 combinaciones), contra la banda pareja de siempre. '
              'Lo demás es la ganadora de H027, H030 y H031: 99 % de los niveles en la forma y el resto parejo, 250 niveles al azar, A en 1,75 USD, pérdida máxima de 2.400 USD abajo y 1.200 USD con el precio en el 50 % de arriba del rango visto, Δ de 2 días, factor_B en 1, sin espera y nivel de riesgo 14. Cada combinación corre 77 semillas (539 corridas).',
    'mecanismo': 'En ANT la forma de los niveles se probó con la grilla y con bandas parejas (H008, H021, H026): la banda de 3 % bajo el precio queda como el óptimo (H026: 1,07, 1,17, 1,11 y 1,07 con 2, 3, 4 y 5 %) y una normal no se ha probado. '
                 'Una banda pareja deja el mismo peso a todos los precios de 3 % hacia abajo, pero los niveles a menos de A (1,75 USD, entre 1,2 y 2,3 % del precio, que fue de 77 a 155 USD) de la hora de actualización se descartan, así que en la práctica la banda útil es de 1,2 a 3 % hacia abajo, según el precio. '
                 'Una normal centrada 2 o 3 % bajo el precio pone más niveles cerca del centro de esa banda y menos en los bordes. '
                 'Con 99 % de los niveles en la normal, la parte pareja queda en 2,5 niveles de 250. No se sabe si la forma pareja es mejor que una que concentre; la prueba mide eso, y no se espera pasar de 1,23 por lo que pasó con las otras familias de ANT. Son 32 días y un solo camino de precios.',
    'comprobacion': 'La banda pareja de 3 % (f3) es la ganadora de H027 y H030 otra vez (1,222 y 1,218 de promedio) y tiene que dar parecido con 77 semillas. Cuenta como mejora un promedio sobre 1,333 (la grilla de H024) con 12 compras al año o más. '
                    'Mirar el promedio por desviación (1, 1,5 y 2 %) y por centro (2 y 3 %), las compras, el valor final, el máximo de OA y la peor caída (pesa la mitad). '
                    'Si la ganadora queda en un borde (1 o 2 % de desviación, 3 % de centro) la siguiente lo pasa; si gana f3, la forma pareja queda como la mejor y la normal queda descartada para ANT.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 1,75 USD', 'inicial': 1.75, 'rango': (1.75, 1.75)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a 1.200 USD',
                        'inicial': 2400.0, 'rango': (1200.0, 2400.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Forma de los niveles: "f3" es la banda pareja de 3 % bajo el precio; "n15_c20" es una normal centrada 2 % bajo el precio con desviación estándar de 1,5 % del precio. '
                       'El 99 % de los niveles va en la forma y el resto parejo; los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 77, 'opciones': ['f3', 'n10_c20', 'n10_c30', 'n15_c20', 'n15_c30', 'n20_c20', 'n20_c30']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = 0.50
PESO = 0.99
ANCHO_FIJO = 0.03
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
    if p.d == 'f3':
        parte = niv.tramo((1.0 - ANCHO_FIJO) * e.precio, e.precio)
    else:
        sigma_txt, centro_txt = p.d[1:].split('_')
        parte = niv.normal((1.0 - int(centro_txt[1:]) / 1000) * e.precio, int(sigma_txt) / 1000 * e.precio)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, parte), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles, perdida_max=pm)
