HIPOTESIS = {
    'id': 'H021',
    'activo': 'NVDA',
    'compara_con': 'H020',
    'cambio': 'Se pasa el borde de la espera de H020 con partidas más tardías: el rango visto (máximo menos mínimo) tiene que llegar al 100, 120, '
              '140 o 160 % del precio antes de poner niveles, con 35 % como control. Se cruza con A (7 u 8 USD) y Δ (1 o 2 días), todas '
              'las combinaciones (20 combinaciones). Lo demás es la ganadora de H020: pérdida máxima de 65 USD fuera del 30 % de arriba '
              'del rango visto y 45 USD dentro, factor_B en 0,7, nivel de riesgo 14 y 250 niveles al azar con el 80 % en la banda del 8 % '
              'bajo el precio y el 20 % parejo. Cada combinación corre 28 semillas (560 corridas).',
    'mecanismo': 'En H020 la mejor (3,087; 33.531 USD, peor caída de 46,3 %) usó espera de 35 %, que parte el 2022-01-24 con el precio en 22,6. '
                 'Los promedios por espera de 0, 35, 50 y 70 % fueron 2,46, 2,91, 2,72 y 2,26, y con 50 y 70 % el resultado de 2022 fue 0 '
                 '(partidas del 2022-04-21 y 2022-05-09, con el precio en 20,4 y 18,1, y probablemente no se compró en 2022; no se miró). Entre 20 y 45 % la partida '
                 'cambia solo por horas (del 2022-01-19 al 2022-01-24), así que ahí no hay más que probar; las partidas distintas que '
                 'quedan son más tarde. Con los datos de NVDA el rango visto llega al 100 % el 2022-06-29 (precio 15,4), al 120 % el '
                 '2022-09-01 (13,9), al 140 % el 2022-09-16 (12,7) y al 160 % el 2022-10-10 (11,6); el mínimo de 2022 fue 10,81 en '
                 'octubre. En AMZN (H018) y TSLA (H020) las partidas más tardías mejoraron, y en GOOGL (H018) una partida concreta '
                 'subió y sus vecinas no; cada activo es distinto. En NVDA las 37 OA que quedan abiertas al terminar 2022 se compraron '
                 'en abril de 2022, entre 21,6 y 22,1 USD, y las evita solo una partida posterior a abril. No se sabe si esperar a la '
                 'zona del mínimo del 2022 deja fuera la subida de 2023 (de 15 a 50 USD), como pasó con 50 y 70 %.',
    'comprobacion': 'La combinación de espera de 35 %, A en 7 USD y Δ de 2 días es la ganadora de H020 otra vez (promedio de 3,123 por semilla con 18 '
                    'semillas, 33.531 USD, peor caída de 46,3 %, puntaje 3,087): tiene que dar parecido con 28 semillas. Cuenta como '
                    'mejora una combinación con puntaje sobre 3,087 (la mejor de NVDA con nivel 14 o menos); sobre 3,136 es mejor que la '
                    'de H016, que usó nivel 25. Con 12 compras al año o más; las que no operan quedan como "sin operar". Mirar el '
                    'promedio por espera: si 100 a 160 % no suben sobre 35 %, esperar hasta el mínimo del 2022 no sirve en NVDA. Mirar '
                    'el resultado por año (2022 en -329 USD y 2023 en +1.549 en H020), peor caída, máximo de OA y cuántas corridas '
                    'queman la cuenta. Si el puntaje salta entre 140 y 160 % por pocos días de partida, es suerte de fecha, como en '
                    'GOOGL. Si la ganadora queda en un borde (espera de 160 %, A de 7 o de 8, Δ de 1 o de 2 días) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 7 u 8 USD', 'inicial': 7.0, 'rango': (7.0, 8.0), 'opciones': [7.0, 8.0]},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD fuera del 30 % de arriba del rango visto; dentro vale 45 USD',
                        'inicial': 65.0, 'rango': (45.0, 65.0)},
        'delta_h': {'regla': 'Cada 1 o 2 días', 'inicial': 48.0, 'rango': (24.0, 48.0), 'opciones': [24.0, 48.0]},
        'd': {'regla': 'Espera antes de poner niveles: "e120" es esperar a que el rango visto sea el 120 % del precio; "e35" es el control. '
                       'Los niveles son al azar con el 80 % en la banda del 8 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 28, 'opciones': ['e35', 'e100', 'e120', 'e140', 'e160']},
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
