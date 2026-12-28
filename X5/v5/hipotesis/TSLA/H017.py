HIPOTESIS = {
    'id': 'H017',
    'activo': 'TSLA',
    'compara_con': 'H015',
    'cambio': 'La pérdida máxima, que en TSLA fija el tope de OA, deja de ser fija y depende de dónde está el precio dentro del rango visto: '
              'dentro de una zona (arriba o abajo del rango, de 30 o 50 % de su tamaño) vale 85 o 100 USD y fuera de ella 100, 130 o 170 '
              'USD. Se cruzan el sentido de la zona, su tamaño, la pérdida máxima de dentro y la de fuera, todas las combinaciones (24 '
              'combinaciones). Nivel de riesgo en 0, el de la demo. Los niveles son los de H015: 180 al azar en el tercio de abajo del '
              'rango visto, regenerados cada 24 horas. Cada combinación corre 24 semillas (576 corridas). A en 20 USD y factor_B en '
              '0,85, la ganadora de H015.',
    'mecanismo': 'En TSLA el 2022 sigue en -2.073 USD con la ganadora (las OA compradas el primer día, L014) y el nivel 14 quema la cuenta en '
                 'todas las corridas (L015), así que subir el tope parejo no sirve. En GOOGL y NVDA el tope subió el resultado cuando el '
                 'precio subía y lo bajó cuando caía; el precio de TSLA cae de 378 a 123 USD en 2022 y sube a 249 en 2023, 409 en 2024 y '
                 '451 en 2025. Ahí está la pregunta para TSLA: si el tope sigue la posición del precio en el rango visto, con tope '
                 'más bajo cuando el precio cae y más alto cuando sube, el 2022 pesa menos. Ejemplo con la cuenta en 3.000 USD y '
                 'nivel 0: con 100 USD el tope es floor(0,5 x 3.000 / 100) = 15 OA, con 85 USD 17 y con 170 USD 8. Con la cuenta en '
                 '10.000 USD, 50, 58 y 29. La pérdida máxima de 80 USD ya rinde menos que la de 100 (0,57 y 2,25 con A en 18 y 20 '
                 'contra 2,46 y 2,60 en H015), así que de dentro no baja de 85. En la combinación con pérdida máxima de dentro y de fuera '
                 'en 100 USD la regla no hace nada y es la ganadora de H015 otra vez. El rango visto crece con el tiempo y al comienzo '
                 'es chico: la posición de los primeros días no dice mucho, y justo ahí se compran las OA de 2022. No se sabe si '
                 'la regla llega a mover ese primer día. Con 24 semillas se ve cuánto es suerte (H015 tuvo 66 % de confiabilidad '
                 'con 25).',
    'comprobacion': 'La combinación de pérdida máxima de dentro de 100 y de fuera de 100 USD es la ganadora de H015 (promedio de 2,843 '
                    'por semilla con 25 semillas, 6.218 USD, peor caída de 73,5 %) y tiene que quedar parecida. Cuenta como mejora una '
                    'combinación con puntaje sobre 2,850 (la mejor de TSLA) y 12 compras al año o más. Mirar el promedio por sentido '
                    '(arriba o abajo): si los dos dan lo mismo, la regla no sirve. Mirar el resultado por año (si 2022 sube de '
                    '-2.073 USD), peor caída, máximo de OA y desvío entre semillas. Si la ganadora queda en un borde (zona de 30 %, '
                    'pérdida máxima de dentro de 85, de fuera de 170) la siguiente lo pasa.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 180, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 20 USD', 'inicial': 20.0, 'rango': (20.0, 20.0)},
        'factor_b': {'regla': 'Siempre 0,85', 'inicial': 0.85, 'rango': (0.85, 0.85)},
        'perdida_max': {'regla': 'Pérdida máxima de fuera de la zona de 100, 130 o 170 USD; dentro de la zona vale 85 o 100 USD (va en la '
                                 'etiqueta d)', 'inicial': 130.0, 'rango': (85.0, 170.0), 'opciones': [100.0, 130.0, 170.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Sentido, tamaño de la zona y pérdida máxima de dentro: "arriba30_85" es el precio en el 30 % de arriba del rango '
                       'visto con 85 USD dentro de la zona; "abajo50_100" es la mitad de abajo con 100 USD. Los niveles son al azar en '
                       'el tercio de abajo del rango visto (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 24,
              'opciones': [f'{s}{u}_{z}' for s in ('arriba', 'abajo') for u in (30, 50) for z in (85, 100)]},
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
    sentido = 'arriba' if zona.startswith('arriba') else 'abajo'
    tamano = int(zona[len(sentido):]) / 100
    pos = _posicion(e)
    pm = p.perdida_max
    if pos is not None:
        # 'arriba30': el precio está en el 30 % de arriba del rango visto (posición desde 0,70); 'abajo50': en la mitad de
        # abajo (posición hasta 0,50). El tamaño es el de la zona, igual en los dos sentidos.
        en_zona = pos >= 1.0 - tamano if sentido == 'arriba' else pos <= tamano
        if en_zona:
            pm = float(pm_zona)
    if not e.actualiza:
        return Ajuste(perdida_max=pm)
    forma = niv.tramo(e.minimo, e.minimo + (e.maximo - e.minimo) / 3.0)
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles, perdida_max=pm)
