HIPOTESIS = {
    'id': 'H017',
    'activo': 'AMZN',
    'compara_con': 'H016',
    'cambio': 'Los niveles no se ponen desde el primer día: se espera a que el rango visto (máximo menos mínimo) llegue al 0, 10, 20, 35 o 50 % del '
              'precio. Se cruza con la pérdida máxima de fuera de la zona (95 o 110 USD), A (6 o 8 USD) y Δ (3 o 7 días), todas las '
              'combinaciones (40 combinaciones). Lo demás es la ganadora de H016: dentro de la mitad de arriba del rango la pérdida '
              'máxima vale 85 USD, nivel de riesgo 10, factor_B en 0,35 y 250 niveles al azar con el 80 % en la banda del 10 % bajo el '
              'precio y el 20 % parejo. Cada combinación corre 15 semillas (600 corridas).',
    'mecanismo': 'En AMZN el 2022 malo viene de las 12 OA compradas el primer día cerca de 169 USD, que llenan el tope hasta 2024 (L004), y el '
                 '2022 sigue en -2.346 USD en la ganadora de H016, con peor caída de 81,8 %. Cambiar la forma de los niveles, su cantidad y '
                 'la pérdida máxima no lo movió (L004, L007, L011). Las esperas que se probaron en AMZN (50 y 65 %, con pérdida máxima '
                 'de 1.200 USD o más) no operaban o rendían poco (L005, L006), y en TSLA esperar 10 a 50 % empeoraba el puntaje porque deja '
                 'fuera lo que sube en esos días. Aquí se prueba con la pérdida máxima de hoy (85 a 110 USD). Con los datos de AMZN el '
                 'rango visto llega al 10 % del precio el 2022-01-20 (precio 155,6, contra 168,2 el 3 de enero), al 20 % el 2022-01-21 '
                 '(143,5), al 35 % el 2022-04-29 (127,2) y al 50 % el 2022-05-06 (113,7). El precio cerró marzo de 2022 en 165, así que '
                 'esperar 35 % deja fuera esa subida. No se sabe si el efecto va a ser de partir más abajo, o de partir sin las OA '
                 'del primer día. Con espera de 0 % es la ganadora de H016.',
    'comprobacion': 'La combinación de espera de 0 %, pérdida máxima de fuera de 110 USD, A en 6 USD y Δ de 3 días es la ganadora de H016 otra vez '
                    '(promedio de 2,710 por semilla con 23 semillas, 18.917 USD, peor caída de 81,8 %, puntaje 2,678): tiene que dar '
                    'parecido con 15 semillas. Cuenta como mejora una combinación con puntaje sobre 2,678 y 12 compras al año o más; las '
                    'que no operan quedan como "sin operar". Mirar el promedio por espera (0, 10, 20, 35, 50): si baja desde 0, la '
                    'espera no sirve. Mirar el resultado por año (2022 en -2.346 USD), peor caída y máximo de OA, y cuántas corridas '
                    'queman la cuenta. Si la ganadora queda en un borde (espera de 50 %, pérdida máxima de fuera de 95 o de 110, A de 6 '
                    'o de 8, Δ de 3 o de 7 días) la siguiente lo pasa.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 6 o 8 USD', 'inicial': 6.0, 'rango': (6.0, 8.0), 'opciones': [6.0, 8.0]},
        'factor_b': {'regla': 'Siempre 0,35', 'inicial': 0.35, 'rango': (0.35, 0.35)},
        'perdida_max': {'regla': 'Pérdida máxima de fuera de la zona de 95 o 110 USD; dentro de la mitad de arriba del rango visto vale 85 USD',
                        'inicial': 110.0, 'rango': (85.0, 110.0), 'opciones': [95.0, 110.0]},
        'delta_h': {'regla': 'Cada 3 o 7 días', 'inicial': 72.0, 'rango': (72.0, 168.0), 'opciones': [72.0, 168.0]},
        'd': {'regla': 'Espera antes de poner niveles: "e20" es esperar a que el rango visto sea el 20 % del precio; "e0" no espera. Los '
                       'niveles son al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 15, 'opciones': ['e0', 'e10', 'e20', 'e35', 'e50']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.10
PESO = 0.8
PM_ZONA = 85.0
ZONA = 0.50


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    espera = int(p.d[1:]) / 100
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = PM_ZONA
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < espera):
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
