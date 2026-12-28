HIPOTESIS = {
    'id': 'H025',
    'activo': 'ANT',
    'compara_con': 'H024',
    'cambio': 'Se repite la zona de la ganadora de H024 con niveles al azar y 30 semillas por combinación, para ver cuánto de ella es de la forma y cuánto de una grilla fija: forma de '
              'niveles de 95 % en la banda de 3 % con la pérdida máxima sin bajar o a la mitad, o 80 % en la banda de 3 % con la mitad; base de 1.800 o 2.400 USD y A en 1,5, 1,875 o 2,25 USD '
              '(18 combinaciones). Lo demás es la ganadora de H024: Δ de 2 días, factor_B en 1, 250 niveles, sin espera y nivel de riesgo 14. Cada combinación corre 30 semillas (540 corridas).',
    'mecanismo': 'De H021 a H024 los niveles de ANT son una grilla fija (los mismos para una combinación) y una sola corrida por combinación: la mejor de cada hipótesis sale de elegir '
                 'entre 540 y 576 combinaciones sin ver cuánto varía. En H020 los niveles al azar con 13 semillas dieron 1,109 de promedio con desvío de 0,046 en la mejor, un 1 % bajo la grilla de '
                 'H019 (1,118). La mejor de H024 es 1,333 (4.651 USD, peor caída de 0,7 %, 250 compras), con la combinación de 95 % de los niveles en la banda de 3 %, base de 2.400 USD, a la mitad, Δ de 2 días '
                 'y A en 1,875 USD; las otras cinco mejores de H024 dan 1,325 a 1,333 con valor final de 4.628 a 4.675 USD y la combinación de H023 1,323. En H024 el A de 1,5, 1,875 y 2,25 USD dio '
                 '0,85, 0,88 y 0,92 de promedio, así que A de 1,875 como ganadora puede ser un pico de una sola grilla. No se sabe si con niveles al azar la mejor sigue sobre 1,3 o baja. '
                 'Son 32 días y un solo camino de precios: el desvío entre semillas mide la suerte de los niveles, no la del camino.',
    'comprobacion': 'La combinación de 95 % en la banda de 3 %, a la mitad, base de 2.400 USD y A en 1,875 USD es la ganadora de H024 con niveles al azar: la grilla dio 1,333 (4.651 USD, peor '
                    'caída de 0,7 %, 250 compras) y con niveles al azar el promedio de 30 semillas tiene que quedar cerca (en H020 el 1 % bajo la grilla); si queda bajo 1,2 o con desvío sobre 0,1, la '
                    'mejor de H024 era de esa grilla. Cuenta como mejora un promedio de combinación sobre 1,333 con 12 compras al año o más. Mirar el promedio y el desvío por combinación, por A y por base, '
                    'las compras, el valor final y la peor caída (pesa la mitad). Si el promedio de la ganadora queda en un borde (base de 1.800 o 2.400, A de 1,5 o 2,25) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 1,5, 1,875 o 2,25 USD (1,5 es el piso)', 'inicial': 1.875, 'rango': (1.5, 2.25), 'opciones': [1.5, 1.875, 2.25]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 1.800 o 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad o no baja (900 a 2.400 USD)',
                        'inicial': 2400.0, 'rango': (900.0, 2400.0), 'opciones': [1800.0, 2400.0]},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Forma de los niveles y cuánto baja la pérdida máxima arriba: "b3-95_2" es el 95 % de los niveles en el 3 % de abajo del precio, '
                       'el otro 5 % parejo, y la mitad de la pérdida máxima con el precio en el 50 % de arriba del rango visto; "_1" es no bajarla. Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 30, 'opciones': ['b3-95_1', 'b3-95_2', 'b3-80_2']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = 0.50


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    forma_txt, ratio_txt = p.d.split('_')
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en el 50 % de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - UMBRAL:
        pm = p.perdida_max / int(ratio_txt)
    if not e.actualiza:
        return Ajuste(perdida_max=pm)
    ancho_txt, peso_txt = forma_txt[1:].split('-')
    ancho = int(ancho_txt) / 100
    peso = int(peso_txt) / 100
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles, perdida_max=pm)
