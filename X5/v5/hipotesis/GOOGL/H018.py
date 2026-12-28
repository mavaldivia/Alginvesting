HIPOTESIS = {
    'id': 'H018',
    'activo': 'GOOGL',
    'compara_con': 'H017',
    'cambio': 'Se afina la espera de la ganadora de H017 y se prueban partidas más tarde: el rango visto tiene que llegar al 30, 35, 40, 45, 60 o 70 % '
              'del precio antes de poner niveles, Δ de 7, 10 o 14 días y A en 3 o 3,5 USD, todas las combinaciones (36 combinaciones). Lo '
              'demás es la ganadora de H017: pérdida máxima de 80 USD fuera del 30 % de arriba del rango visto y 75 USD dentro, factor_B '
              'en 1, nivel de riesgo 14 y 250 niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo. Cada '
              'combinación corre 15 semillas (540 corridas).',
    'mecanismo': 'En H017 la mejor (3,250; 18.469 USD, peor caída de 53,3 %) usó espera de 35 %, A en 3,5 USD, Δ de 10 días y pérdida máxima de '
                 '80 USD. Los promedios por espera fueron 2,55, 1,24, 0,64, 3,11 y 1,96 con 0, 10, 20, 35 y 50 %; 35 % no quemó ninguna '
                 'corrida y 10, 20 y 50 % quemaron el 30, 68 y 20 %. Con 35 % el 2022 quedó en -994 USD de promedio contra -1.658 sin '
                 'esperar. Con los datos de GOOGL el rango visto llega al 30 % del precio el 2022-04-27 (precio 115,3), al 35 % el '
                 '2022-05-12 (111,8), al 40 % el 2022-05-20 (106,2), al 45 % el 2022-05-24 (103,8), al 50 % el 2022-09-21 (99,6), al '
                 '60 % el 2022-10-27 (92,4) y al 70 % el 2022-11-02 (87,7): 35, 40 y 45 % son casi la misma partida (mayo) y 60 y 70 %, '
                 'cerca del piso del 2022 (el precio de GOOGL cerró noviembre en 100 y diciembre en 88). La ganadora de H017 compra por '
                 'primera vez el 2022-05-18; las 53 OA que quedan abiertas al terminar 2022 se compraron en agosto, entre 115,1 y 118,5 '
                 'USD (cierre la mitad antes y la mitad después del 2023-05-19). Con 50 % quemó el 20 %, así que partir tarde no está '
                 'garantizado en GOOGL: se prueban los vecinos de 35 %, 60 y 70 % y Δ de 14 días porque con Δ de 10 días la espera '
                 'compensaba lo que se pierde por regenerar menos seguido (3,15 y 3,36 contra 2,23 y 1,94 sin esperar).',
    'comprobacion': 'La combinación de espera de 35 %, A en 3,5 USD, Δ de 10 días y pérdida máxima de 80 USD es la ganadora de H017 otra vez (promedio '
                    'de 3,370 por semilla con 14 semillas, 18.469 USD, peor caída de 53,3 %, puntaje 3,250): tiene que dar parecido con '
                    '15 semillas. Cuenta como mejora una combinación con puntaje sobre 3,250 y 12 compras al año o más. Mirar el promedio '
                    'por espera, por Δ y por A, y cuántas corridas queman la cuenta: si 60 y 70 % no queman y suben sobre 35 %, partir '
                    'cerca del piso de 2022 sirve en GOOGL como en el otro caso medido; si queman, no. Mirar el resultado por año '
                    '(2022 en -858 USD), peor caída y máximo de OA. Si la ganadora queda en un borde (espera de 30 o de 70 %, Δ de 7 o '
                    'de 14 días, A de 3 o de 3,5) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 3 o 3,5 USD', 'inicial': 3.5, 'rango': (3.0, 3.5), 'opciones': [3.0, 3.5]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 80 USD fuera del 30 % de arriba del rango visto; dentro vale 75 USD',
                        'inicial': 80.0, 'rango': (75.0, 80.0)},
        'delta_h': {'regla': 'Cada 7, 10 o 14 días', 'inicial': 240.0, 'rango': (168.0, 336.0), 'opciones': [168.0, 240.0, 336.0]},
        'd': {'regla': 'Espera antes de poner niveles: "e35" es esperar a que el rango visto sea el 35 % del precio. Los niveles son al azar '
                       'con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 15, 'opciones': ['e30', 'e35', 'e40', 'e45', 'e60', 'e70']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.10
PESO = 0.8
PM_ZONA = 75.0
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
