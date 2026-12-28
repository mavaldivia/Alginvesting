HIPOTESIS = {
    'id': 'H019',
    'activo': 'TSLA',
    'compara_con': 'H018',
    'cambio': 'Se separa el tope de OA de la distancia del stop con el nivel de riesgo en 7 (antes 0): la pérdida máxima de dentro de la zona de abajo '
              'sube a 110, 140 o 170 USD y la de fuera a 250, 330 o 420 USD, y con el nivel más alto el tope de OA queda parecido al de H018. '
              'La zona de abajo es de 40, 50 o 60 % del rango. Todas las combinaciones (27 combinaciones). Los niveles son los de H018: 180 '
              'al azar en el tercio de abajo del rango visto, regenerados cada 24 horas. Cada combinación corre 24 semillas (648 '
              'corridas). A en 20 USD y factor_B en 0,85.',
    'mecanismo': 'En TSLA la pérdida máxima hace dos cosas a la vez: fija a cuántos USD de pérdida se cierra una posición y fija el tope de OA '
                 '(0,5 + 0,035 x nivel, por la cuenta, dividido por la pérdida máxima). En L004 bajarla empeoraba el puntaje en los cinco '
                 'valores probados, porque cortar antes saca posiciones que después se recuperan, y en L008 subirla bajaba las compras y '
                 'la caída, o sea que mejoraba por comprar menos. Hasta ahora no se separaron en TSLA. Con el nivel de riesgo sí se puede: '
                 'ejemplo con la cuenta en 3.000 USD, con nivel 0 y 95 USD el tope es floor(0,5 x 3.000 / 95) = 15 OA; con nivel 7 la '
                 'fracción es 0,5 + 0,035 x 7 = 0,745 y con 140 USD el tope es floor(0,745 x 3.000 / 140) = 15, el mismo, pero el stop '
                 'queda 45 USD más lejos. Fuera de la zona, nivel 0 con 250 USD da 6 OA y nivel 7 con 330 USD también 6. Si lo que '
                 'sirve es el tope, el resultado tiene que quedar igual; si sirve el stop más cerca o más lejos, cambia. En H016 el '
                 'nivel 14 quemó la cuenta (tope de 0,99 veces la cuenta), y en BTCUSD la quema empezaba sobre un tope de 1,0 (L003); '
                 'con 7 queda en 0,745. Con 24 semillas la confiabilidad de H018 fue de 66 %, así que aquí se miran promedios por '
                 'opción y no solo la mejor.',
    'comprobacion': 'La combinación de zona de 50 %, 140 USD dentro y 330 USD fuera tiene casi el mismo tope de OA que la ganadora de H018 (zona de '
                    '50 %, 95 USD dentro y 250 USD fuera, 3,315, 7.211 USD, peor caída de 68,5 %) con el stop más lejos. Cuenta como mejora '
                    'una combinación con puntaje sobre 3,315 y 12 compras al año o más. Mirar el promedio por pérdida máxima de dentro '
                    '(110, 140, 170) y de fuera (250, 330, 420): si el promedio es parecido al de H018 (3,3 con 85 a 95 USD), el que '
                    'importa era el tope. Mirar cuántas corridas queman la cuenta, el resultado por año (2022 en -1.723 USD), peor '
                    'caída y máximo de OA. Si la ganadora queda en un borde (zona de 40 o de 60 %, 110 o 170 USD dentro, 250 o 420 '
                    'USD fuera) la siguiente lo pasa.',
    'nivel_riesgo': 7,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 180, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 20 USD', 'inicial': 20.0, 'rango': (20.0, 20.0)},
        'factor_b': {'regla': 'Siempre 0,85', 'inicial': 0.85, 'rango': (0.85, 0.85)},
        'perdida_max': {'regla': 'Pérdida máxima de fuera de la zona de 250, 330 o 420 USD; dentro de la zona vale 110, 140 o 170 USD (va en '
                                 'la etiqueta d)', 'inicial': 330.0, 'rango': (110.0, 420.0), 'opciones': [250.0, 330.0, 420.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Tamaño de la zona de abajo y pérdida máxima de dentro: "abajo50_140" es el precio en la mitad de abajo del rango '
                       'visto con 140 USD dentro de la zona. Los niveles son al azar en el tercio de abajo del rango visto (la semilla '
                       'fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 24,
              'opciones': [f'abajo{u}_{z}' for u in (40, 50, 60) for z in (110, 140, 170)]},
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
    zona, pm_zona = p.d.split('_')
    tamano = int(zona[len('abajo'):]) / 100
    pos = _posicion(e)
    pm = p.perdida_max
    # 'abajo50': el precio está en la mitad de abajo del rango visto (posición hasta 0,50).
    if pos is not None and pos <= tamano:
        pm = float(pm_zona)
    if not e.actualiza:
        return Ajuste(perdida_max=pm)
    forma = niv.tramo(e.minimo, e.minimo + (e.maximo - e.minimo) / 3.0)
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles, perdida_max=pm)
