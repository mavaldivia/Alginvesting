HIPOTESIS = {
    'id': 'H023',
    'activo': 'NVDA',
    'compara_con': 'H022',
    'cambio': 'Se prueba factor_B sobre 0,7, que quedó pendiente desde H017: factor_B en 0,7, 0,85 o 1 (el tope de factor_B), cruzado con A en 6, 7 u 8 USD, '
              'pérdida máxima de 65 o 80 USD fuera del 30 % de arriba del rango visto y Δ de 2 o 3 días (36 combinaciones). Lo demás es la '
              'ganadora de H022 sin la regla de A por caída de la cuenta: espera de 35 %, pérdida máxima de 45 USD dentro de la zona de arriba, '
              'nivel de riesgo 14 y 250 niveles al azar con el 80 % en la banda del 8 % bajo el precio y el 20 % parejo. Cada combinación '
              'corre 16 semillas (576 corridas).',
    'mecanismo': 'En H017 factor_B de 0,4, 0,55 y 0,7 dio 1,86, 2,43 y 2,78 con A en 8 USD (sube hacia 0,7) y quedó por probar 0,85 y 1; desde '
                 'entonces las hipótesis de NVDA fijaron 0,7. factor_B fija la distancia del trailing stop: B = factor_B x A. Ejemplo con A en '
                 '7 USD: con factor_B en 0,7 B es 4,9 USD, con 0,85 5,95 USD y con 1 7 USD; un B más ancho podría dejar correr más las subidas y '
                 'cerrar menos OA en ruido (no se midió). En la mejor de H022 hay 4.584 cierres '
                 'por trailing stop (+39.152 USD) y 118 por pérdida máxima (-5.436 USD, unos -46 por cierre), así que la pérdida máxima '
                 'también actúa como corte y no solo como tope de OA. No se sabe si un B más ancho sube el valor o solo aumenta las '
                 'OA atrapadas en las caídas de 2024 y 2025 (la mejor llega a 271 OA a la vez). En AMZN (H020) factor_B de 0,35 ganó sobre 0,5 y '
                 '0,7 con A en 10 a 14 USD, así que no se espera que valga igual en todos los activos.',
    'comprobacion': 'La combinación de factor_B en 0,7, A en 7 USD, pérdida máxima de 65 USD y Δ de 2 días es la ganadora de H022 otra vez (3,090, '
                    '33.470 USD, peor caída de 46,0 %): tiene que dar parecido con 16 semillas. Cuenta como mejora una combinación con puntaje '
                    'sobre 3,090 (la mejor de NVDA con nivel 14 o menos); sobre 3,136 es mejor que la de H016, que usó nivel 25. Con 12 compras al '
                    'año o más; las que no operan quedan como "sin operar". Mirar el promedio por factor_B (0,7, 0,85, 1): si sube con 0,85 y 1, el '
                    'borde de H017 estaba abierto; si baja, 0,7 era el óptimo. Mirar la peor caída (pesa la mitad en el puntaje), el máximo de OA y '
                    'el resultado por año (2022 en -330 USD y 2023 en +1.546 en H021). Si la ganadora queda en un borde (factor_B de 1, A de 6 '
                    'o de 8, 65 u 80 USD, Δ de 2 o de 3 días) la siguiente lo pasa; factor_B de 1 es el tope.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 6, 7 u 8 USD', 'inicial': 7.0, 'rango': (6.0, 8.0), 'opciones': [6.0, 7.0, 8.0]},
        'factor_b': {'regla': 'factor_B de 0,7, 0,85 o 1 (el tope de factor_B)', 'inicial': 0.7, 'rango': (0.7, 1.0),
                     'opciones': [0.7, 0.85, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima de 65 u 80 USD fuera del 30 % de arriba del rango visto; dentro vale 45 USD',
                        'inicial': 65.0, 'rango': (45.0, 80.0), 'opciones': [65.0, 80.0]},
        'delta_h': {'regla': 'Cada 2 o 3 días', 'inicial': 48.0, 'rango': (48.0, 72.0), 'opciones': [48.0, 72.0]},
        'd': {'regla': 'Espera de 35 % antes de poner niveles. Los niveles son al azar con el 80 % en la banda del 8 % bajo el precio y el 20 % '
                       'parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 16},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.08
PESO = 0.8
PM_ZONA = 45.0
ZONA = 0.30
ESPERA = 0.35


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
    # El precio está en el 30 % de arriba del rango visto (posición desde 0,70).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = PM_ZONA
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
