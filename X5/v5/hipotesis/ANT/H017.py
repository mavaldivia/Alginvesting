HIPOTESIS = {
    'id': 'H017',
    'activo': 'ANT',
    'compara_con': 'H016',
    'cambio': 'Se pasan los bordes de la ganadora de H016 (más tope de OA con el precio en la mitad de arriba del rango visto): la pérdida máxima '
              'base baja a 300 y 450 USD (además de 600), cuánto baja dentro de la zona pasa de un octavo a un doceavo y un dieciseisavo, '
              'la zona de arriba es de 40, 45 o 50 % del rango (60 % se rompió en H016), A en 1,5 y 2,25 USD, factor_B en 0,5 y 1, 90 o '
              '250 niveles y regenerados cada 3, 7 o 10 días, todas las combinaciones (648 combinaciones). Nivel de riesgo en 14, '
              'grilla pareja.',
    'mecanismo': 'En H016 la mejor (1,084; 4.227 USD, peor caída de 3,4 %) quedó en el borde de la pérdida máxima base (600 USD, lo más bajo '
                 'que se probó) y de cuánto baja dentro de la zona (un octavo, lo más fuerte), con A en 1,5 USD (el piso) y Δ en 7 días '
                 '(lo más corto que se probó). Con las zonas de 40 y 50 % el promedio subió de un cuarto a un octavo (0,92, 0,93 y 0,94 '
                 'con 40 %, y 0,93, 0,94 y 0,94 con 50 %): más tope sigue sirviendo, de a poco. Ejemplo con la cuenta en 3.224 USD y '
                 'nivel 14: con base de 600 USD y un octavo (75 USD) el tope dentro de la zona es floor(0,99 x 3.224 / 75) = 42 OA; con '
                 'base de 300 USD y un dieciseisavo (18,75 USD) sería 170 OA, y fuera de la zona 10 OA en vez de 5. Una pérdida máxima '
                 'chica también cierra las posiciones antes cuando bajan, así que el tope alto puede costar más pérdidas chicas '
                 'seguidas; no se sabe dónde pasa. Son 32 días con una subida del 75 % y un solo camino de precios: la regla puede ser '
                 'ajuste a esa subida (L014 y L015). Con A el promedio fue 0,76, 0,82 y 0,76 con 1,5, 2,25 y 3 USD, y la mejor usó 1,5; '
                 'aquí se prueban solo 1,5 y 2,25. Δ de 3 días para ver si más corto sigue ayudando.',
    'comprobacion': 'La combinación de zona de 50 %, un octavo, base de 600 USD, A en 1,5, factor_B en 1, 250 niveles y Δ de 7 días es la '
                    'ganadora de H016 otra vez (1,084, 4.227 USD): tiene que dar lo mismo. Cuenta como mejora una combinación con puntaje '
                    'sobre 1,084 y 12 compras al año o más. Mirar valor final, peor caída y máximo de OA, y el promedio por base de '
                    'pérdida máxima (300, 450, 600) y por reducción (un octavo, un doceavo, un dieciseisavo): si bajan desde 600 y '
                    'desde un octavo, el borde estaba bien. Si la ganadora queda en un borde (base de 300, un dieciseisavo, zona de 40 o '
                    'de 50 %, A de 1,5, Δ de 3 días, 90 niveles) la siguiente lo pasa; factor_B de 1 y N de 250 son topes.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '90 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [90, 250]},
        'a': {'regla': 'A de 1,5 o 2,25 USD (1,5 es el piso)', 'inicial': 1.5, 'rango': (1.5, 2.25), 'opciones': [1.5, 2.25]},
        'factor_b': {'regla': 'factor_B de 0,5 o 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (0.5, 1.0), 'opciones': [0.5, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima base de 300, 450 o 600 USD; con la condición de posición cumplida baja a un octavo, '
                                 'un doceavo o un dieciseisavo (de 18,75 a 600 USD)', 'inicial': 600.0, 'rango': (18.75, 600.0),
                        'opciones': [300.0, 450.0, 600.0]},
        'delta_h': {'regla': 'Cada 3, 7 o 10 días', 'inicial': 168.0, 'rango': (72.0, 240.0), 'opciones': [72.0, 168.0, 240.0]},
        'd': {'regla': 'Zona y cuánto baja la pérdida máxima: "arriba50_12" es un doceavo de la pérdida máxima cuando el precio está en el 50 % '
                       'de arriba del rango visto',
              'azar': False, 'semilla': None,
              'opciones': [f'arriba{u}_{r}' for u in (40, 45, 50) for r in (8, 12, 16)]},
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
