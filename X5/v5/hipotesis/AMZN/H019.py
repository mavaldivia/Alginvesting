HIPOTESIS = {
    'id': 'H019',
    'activo': 'AMZN',
    'compara_con': 'H018',
    'cambio': 'Se pasa el borde de la espera de H018: el rango visto (máximo menos mínimo) tiene que llegar al 70, 80, 90 o 100 % del precio antes de '
              'poner niveles. Se cruza con Δ de 3, 5 o 7 días y A en 8, 9 o 10 USD, todas las combinaciones (36 combinaciones). Lo demás es '
              'la ganadora de H018: pérdida máxima de 95 USD fuera de la mitad de arriba del rango visto y 85 USD dentro, factor_B en '
              '0,35, nivel de riesgo 10 y 250 niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo. Cada '
              'combinación corre 16 semillas (576 corridas).',
    'mecanismo': 'En H018 la mejor (4,350; 23.510 USD, peor caída de 52,8 %) usó espera de 70 %, que parte el 2022-10-28 con el precio en 96,5. Los '
                 'promedios por espera de 25, 35, 45, 60 y 70 % fueron 1,13, 2,60, 0,61, 2,10 y 3,87, con 0 % de corridas quemadas solo con '
                 '70 %; y el 2022 quedó en -280 USD de promedio contra -1.435 a -2.254 con las otras esperas. Con los datos de AMZN el rango '
                 'visto llega al 80 % el 2022-11-02 (precio 94,7), al 90 % el 2022-11-03 (89,3) y al 100 % el 2022-12-19 (85,3), con el '
                 'mínimo del año en 83 USD. Entre 70 y 90 % la partida cambia solo por cinco días, y con Δ de varios días 80 y 90 % pueden '
                 'empezar en la misma actualización y dar lo mismo (como pasó con 35 y 50 % en H017; no se verificó). Con 100 % se parte casi '
                 'en el mínimo del año y no se sabe si deja fuera la subida de 2023, como pasó en NVDA con 100 a 140 %. Es una sola caída y un '
                 'solo camino de precios: elegir la fecha de partida mirando 2022 tiene sesgo, y en GOOGL una partida concreta subió y sus '
                 'vecinas no. Si el efecto es de verdad, 80 y 90 % tienen que parecerse a 70 % y no romperse. A en 10 USD pasa el borde de '
                 'H018, donde 7, 8 y 9 USD daban 3,65, 3,99 y 3,97.',
    'comprobacion': 'La combinación de espera de 70 %, A en 8 USD y Δ de 5 días es la ganadora de H018 otra vez (4,350, 23.510 USD, peor caída de '
                    '52,8 %): tiene que dar parecido con 16 semillas. Cuenta como mejora una combinación con puntaje sobre 4,350 y 12 '
                    'compras al año o más. Mirar el promedio por espera (70, 80, 90, 100): si 80 y 90 % quedan cerca de 70 %, la regla es '
                    'partir tras casi toda la caída; si caen, la fecha del 2022-10-28 era suerte. Mirar el resultado por año (2022 en '
                    '-280 USD y 2023 en H018), peor caída, máximo de OA y cuántas corridas queman la cuenta. Si la ganadora queda en un '
                    'borde (espera de 100 %, Δ de 3 o de 7 días, A de 8 o de 10) la siguiente lo pasa.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 8, 9 o 10 USD', 'inicial': 8.0, 'rango': (8.0, 10.0), 'opciones': [8.0, 9.0, 10.0]},
        'factor_b': {'regla': 'Siempre 0,35', 'inicial': 0.35, 'rango': (0.35, 0.35)},
        'perdida_max': {'regla': 'Pérdida máxima de 95 USD fuera de la mitad de arriba del rango visto; dentro vale 85 USD',
                        'inicial': 95.0, 'rango': (85.0, 95.0)},
        'delta_h': {'regla': 'Cada 3, 5 o 7 días', 'inicial': 120.0, 'rango': (72.0, 168.0), 'opciones': [72.0, 120.0, 168.0]},
        'd': {'regla': 'Espera antes de poner niveles: "e80" es esperar a que el rango visto sea el 80 % del precio. Los niveles son al azar '
                       'con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 16, 'opciones': ['e70', 'e80', 'e90', 'e100']},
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
