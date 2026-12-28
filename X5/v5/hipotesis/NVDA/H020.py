HIPOTESIS = {
    'id': 'H020',
    'activo': 'NVDA',
    'compara_con': 'H019',
    'cambio': 'Los niveles no se ponen desde el primer día: se espera a que el rango visto (máximo menos mínimo) llegue al 0, 35, 50 o 70 % del '
              'precio. Se cruza con la pérdida máxima de fuera de la zona (65 o 80 USD), A (7 u 8 USD) y Δ (1 o 2 días), todas las '
              'combinaciones (32 combinaciones). Lo demás es la ganadora de H019: dentro del 30 % de arriba del rango la pérdida máxima '
              'vale 45 USD, nivel de riesgo 14, factor_B en 0,7 y 250 niveles al azar con el 80 % en la banda del 8 % bajo el precio y el '
              '20 % parejo. Cada combinación corre 18 semillas (576 corridas).',
    'mecanismo': 'En NVDA, en la corrida de H019, las 37 OA que quedan abiertas al terminar 2022 se compraron todas en abril de 2022, entre 21,6 y '
                 '22,1 USD, y se cerraron en la mitad antes y la mitad después del 2023-08-09; el precio cerró marzo en 28 y junio en 15. '
                 'El 2022 de NVDA no pasa de -270 USD, pero esas OA ocupan tope de OA durante 16 meses. Con los datos de NVDA el rango '
                 'visto llega al 35 % del precio el 2022-01-24 (precio 22,6, contra 29,9 el 3 de enero), al 50 % el 2022-04-21 (20,4) y '
                 'al 70 % el 2022-05-09 (18,1). Con espera de 50 % los niveles parten bajo 20,4 y las OA de abril compradas entre 21,6 '
                 'y 22,1 no existirían; con 35 % siguen existiendo. En H011 Δ de 1, 2 y 3 días dio 2,34, 2,53 y 2,47, así que se '
                 'prueban 1 y 2. En GOOGL (H017) y en AMZN (H017) esperar sirvió con 35 %, pero cada activo tiene su propio camino de '
                 'precios: aquí no se sabe. NVDA sube de 15 a 135 USD entre fines de 2022 y fines de 2024, y esperar deja fuera lo que sube en esos días; con '
                 'espera de 70 % los niveles parten en mayo de 2022 con el precio en 18,1. Con espera de 0 % es la ganadora de H019.',
    'comprobacion': 'La combinación de espera de 0 %, pérdida máxima de fuera de 80 USD, A en 8 USD y Δ de 1 día es la ganadora de H019 otra vez '
                    '(promedio de 3,000 por semilla con 20 semillas, 32.021 USD, peor caída de 42,9 %, puntaje 2,960): tiene que dar '
                    'parecido con 18 semillas. Cuenta como mejora una combinación con puntaje sobre 2,960 (la mejor de NVDA con nivel '
                    '14 o menos); sobre 3,136 es mejor que la de H016, que usó nivel 25. Con 12 compras al año o más; las que no operan '
                    'quedan como "sin operar". Mirar el promedio por espera (0, 35, 50, 70) y por Δ, el resultado por año '
                    '(2022 en -270 USD, 2023 en +1.332), peor caída, máximo de OA y cuántas corridas queman la cuenta. Si la ganadora '
                    'queda en un borde (espera de 70 %, pérdida máxima de fuera de 65 o de 80, A de 7 o de 8, Δ de 1 o de 2 días) la '
                    'siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 7 u 8 USD', 'inicial': 8.0, 'rango': (7.0, 8.0), 'opciones': [7.0, 8.0]},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de fuera de la zona de 65 u 80 USD; dentro del 30 % de arriba del rango visto vale 45 USD',
                        'inicial': 80.0, 'rango': (45.0, 80.0), 'opciones': [65.0, 80.0]},
        'delta_h': {'regla': 'Cada 1 o 2 días', 'inicial': 24.0, 'rango': (24.0, 48.0), 'opciones': [24.0, 48.0]},
        'd': {'regla': 'Espera antes de poner niveles: "e50" es esperar a que el rango visto sea el 50 % del precio; "e0" no espera. Los '
                       'niveles son al azar con el 80 % en la banda del 8 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 18, 'opciones': ['e0', 'e35', 'e50', 'e70']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.08
PESO = 0.8
PM_ZONA = 45.0
ZONA = 0.30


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
    # El precio está en el 30 % de arriba del rango visto (posición desde 0,70).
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
