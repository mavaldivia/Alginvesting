HIPOTESIS = {
    'id': 'H016',
    'activo': 'ANT',
    'compara_con': 'H015',
    'cambio': 'Se pasan los bordes de la ganadora de H015 (más tope de OA con el precio en la mitad de arriba del rango visto): cuánto baja la '
              'pérdida máxima dentro de la zona pasa de un cuarto a un sexto y un octavo, la pérdida máxima base baja a 600 y 900 USD (además '
              'de 1.200), la zona de arriba es de 40, 50 o 60 % del rango, A en 1,5, 2,25 y 3 USD, factor_B en 0,5 y 1, 90 o 250 '
              'niveles y regenerados cada 7 o 10 días, todas las combinaciones (648 combinaciones). Nivel de riesgo en 14, grilla pareja.',
    'mecanismo': 'En H015 la mejor (0,952, 3.620 USD, peor caída de 2,4 %) quedó en tres bordes a la vez: pérdida máxima base de 1.200 USD '
                 '(lo más bajo que se probó), A en 1,5 USD (el piso) y un cuarto (lo más fuerte que se probó). Con la zona de arriba de 50 % '
                 'un cuarto le ganó a la mitad (0,895 contra 0,884 de promedio) y con 30 % también (0,883 contra 0,878), así que más '
                 'tope dentro de la zona seguía sirviendo. Ejemplo con la cuenta en 3.224 USD y nivel 14: con base de 1.200 USD y un '
                 'cuarto (300 USD) el tope es floor(0,99 x 3.224 / 300) = 10 OA; con un octavo (150 USD) es 21; con base de 600 USD '
                 'y un cuarto (150 USD) también 21. Fuera de la zona la base de 600 USD da 5 OA contra 2 de la base de 1.200 USD. '
                 'No se sabe si el puntaje sigue subiendo o si el tope alto ya empieza a pagar con caída. Son 32 días con una subida '
                 'del 75 % y un solo camino de precios: la regla puede ser ajuste a esa subida (L014). A hasta 3 USD y factor_B en 0,5 '
                 'porque con tope alto las OA salen más seguido y pueden pesar más.',
    'comprobacion': 'La combinación de zona de 50 % de arriba, un cuarto, base de 1.200 USD, A en 1,5, factor_B en 1, 250 niveles y Δ de 10 días '
                    'es la ganadora de H015 otra vez (0,952, 3.620 USD): tiene que dar lo mismo. Cuenta como mejora una combinación '
                    'con puntaje sobre 0,952 y 12 compras al año o más. Mirar valor final, peor caída y máximo de OA, y el promedio '
                    'por reducción (un cuarto, un sexto, un octavo): si baja desde un cuarto, el borde estaba bien. Si la '
                    'ganadora queda en un borde (un octavo, base de 600, zona de 40 o de 60 %, A de 1,5 o de 3, 90 niveles) la siguiente '
                    'lo pasa; factor_B de 1 y N de 250 son topes.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '90 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [90, 250]},
        'a': {'regla': 'A de 1,5, 2,25 o 3 USD (1,5 es el piso)', 'inicial': 1.5, 'rango': (1.5, 3.0), 'opciones': [1.5, 2.25, 3.0]},
        'factor_b': {'regla': 'factor_B de 0,5 o 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (0.5, 1.0), 'opciones': [0.5, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima base de 600, 900 o 1.200 USD; con la condición de posición cumplida baja a un cuarto, un sexto '
                                 'o un octavo (de 75 a 1.200 USD)', 'inicial': 1200.0, 'rango': (75.0, 1200.0),
                        'opciones': [600.0, 900.0, 1200.0]},
        'delta_h': {'regla': 'Cada 7 o 10 días', 'inicial': 240.0, 'rango': (168.0, 240.0), 'opciones': [168.0, 240.0]},
        'd': {'regla': 'Zona y cuánto baja la pérdida máxima: "arriba50_6" es un sexto de la pérdida máxima cuando el precio está en el 50 % de '
                       'arriba del rango visto',
              'azar': False, 'semilla': None,
              'opciones': [f'arriba{u}_{r}' for u in (40, 50, 60) for r in (4, 6, 8)]},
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
