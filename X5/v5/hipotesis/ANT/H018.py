HIPOTESIS = {
    'id': 'H018',
    'activo': 'ANT',
    'compara_con': 'H017',
    'cambio': 'Se pasa el borde de Δ de la ganadora de H017 y se afinan A y la pérdida máxima base: Δ de 1, 2, 3, 4 y 5 días (en ANT el reloj solo '
              'regenera niveles en la apertura de cada día, así que 24 horas es cada día), pérdida máxima base de 600, 750, 900 y 1.200 USD, '
              'A en 1,5, 1,875, 2,25 y 3 USD, factor_B en 0,5 y 1, 90 o 250 niveles, y la zona de arriba de 40 o 50 % con un octavo de la '
              'pérdida máxima dentro, todas las combinaciones (640 combinaciones). Nivel de riesgo en 14, grilla pareja.',
    'mecanismo': 'En H017 la mejor (1,111; 4.337 USD, peor caída de 3,6 %) fue la de H016 con los niveles regenerados cada 3 días en vez de 7, y '
                 'quedó en el borde de Δ: con 3, 7 y 10 días el promedio fue 0,93, 0,92 y 0,89, así que más corto sigue ayudando. En '
                 'ANT el reloj solo regenera en la vela de apertura de cada día de mercado y cuenta Δ en días calendario, redondeado '
                 'hacia arriba: 24 horas es cada día, 48 cada 2 días y 72 cada 3; 36 horas ya es igual a 48, por eso no se prueba. El '
                 'mínimo es 1 día. Con Δ de 1 día los niveles se regeneran todas las aperturas y cada regeneración mueve las OE sin '
                 'tocar las OA; no se sabe si eso ayuda o solo agrega ruido en 32 días. La pérdida máxima base de 300, 450 y 600 USD dio '
                 '0,85, 0,93 y 0,96 (más abajo de 600 empeora) y la reducción dentro de la zona (un octavo a un dieciseisavo) no '
                 'cambió nada, así que aquí va fija en un octavo. Ejemplo con la cuenta en 3.224 USD y nivel 14: con base de 600 USD y '
                 'un octavo (75 USD) el tope dentro de la zona es floor(0,99 x 3.224 / 75) = 42 OA; con base de 900 USD (112,5 USD) '
                 '28 y con 1.200 USD (150 USD) 21. Son 32 días con una subida del 75 % y un solo camino de precios: el valor de los '
                 'números de H015 a H017 (0,95, 1,08, 1,11) puede ser ajuste a esa subida.',
    'comprobacion': 'La combinación de Δ de 3 días, base de 600 USD, un octavo, zona de 50 %, A en 1,5, factor_B en 1 y 250 niveles es la '
                    'ganadora de H017 otra vez (1,111, 4.337 USD): tiene que dar lo mismo. Cuenta como mejora una combinación con puntaje '
                    'sobre 1,111 y 12 compras al año o más. Mirar el promedio por Δ (1, 2, 3, 4, 5 días): si sube hacia 1 día, el '
                    'borde sigue abierto y 24 horas es lo más corto que se puede; si baja desde 3, el óptimo estaba adentro. Mirar valor '
                    'final, peor caída y máximo de OA. Si la ganadora queda en un borde (Δ de 1 o de 5 días, base de 600 o de 1.200, A de '
                    '1,5 o de 3, 90 niveles) la siguiente lo pasa; factor_B de 1 y N de 250 son topes.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '90 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [90, 250]},
        'a': {'regla': 'A de 1,5, 1,875, 2,25 o 3 USD (1,5 es el piso)', 'inicial': 1.5, 'rango': (1.5, 3.0),
              'opciones': [1.5, 1.875, 2.25, 3.0]},
        'factor_b': {'regla': 'factor_B de 0,5 o 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (0.5, 1.0), 'opciones': [0.5, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima base de 600, 750, 900 o 1.200 USD; con la condición de posición cumplida baja a un octavo '
                                 '(de 75 a 150 USD)', 'inicial': 600.0, 'rango': (75.0, 1200.0),
                        'opciones': [600.0, 750.0, 900.0, 1200.0]},
        'delta_h': {'regla': 'Cada 1, 2, 3, 4 o 5 días', 'inicial': 72.0, 'rango': (24.0, 120.0),
                    'opciones': [24.0, 48.0, 72.0, 96.0, 120.0]},
        'd': {'regla': 'Zona y cuánto baja la pérdida máxima: "arriba50_8" es un octavo de la pérdida máxima cuando el precio está en el 50 % '
                       'de arriba del rango visto',
              'azar': False, 'semilla': None, 'opciones': ['arriba40_8', 'arriba50_8']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    cabeza, ratio = p.d.split('_')
    umbral = int(cabeza[len('arriba'):]) / 100
    pos = _posicion(e)
    pm = p.perdida_max
    # 'arriba50': el precio está en el 50 % de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - umbral:
        pm = p.perdida_max / int(ratio)
    if e.actualiza:
        return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles, perdida_max=pm)
    return Ajuste(perdida_max=pm)
