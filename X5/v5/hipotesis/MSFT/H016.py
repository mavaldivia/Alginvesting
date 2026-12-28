HIPOTESIS = {
    'id': 'H016',
    'activo': 'MSFT',
    'compara_con': 'H015',
    'cambio': 'La pérdida máxima, que en MSFT fija el tope de OA, deja de ser fija y depende de dónde está el precio dentro del rango visto: '
              'dentro de una zona (arriba o abajo del rango, de 30 o 50 % de su tamaño) vale 150 o 175 USD y fuera de ella 200, 270 o 350 '
              'USD. Se cruzan el sentido de la zona, su tamaño, la pérdida máxima de dentro y la de fuera, todas las combinaciones (24 '
              'combinaciones). Nivel de riesgo en 14. Los niveles son los de la ganadora de H015: 30 al azar con el 80 % en la banda del '
              '10 % bajo el precio y el 20 % parejo, regenerados cada 30 días. Cada combinación corre 24 semillas (576 corridas). A en '
              '16 USD y factor_B en 0,2.',
    'mecanismo': 'En MSFT la pérdida máxima tiene el óptimo en 200 USD con tope fijo (150, 200 y 270 dieron 0,88, 0,94 y 0,84 en H014 y 200, '
                 '230, 270 y 350 dieron 1,05, 0,99, 0,90 y 0,78 en H015), y más tope trae más valor y más caída (la ganadora de H015 '
                 'llegó a 24 OA a la vez con caída de 47,1 %). Lo que no se sabe es en qué parte del recorrido sirve el tope extra. '
                 'Ejemplo con la cuenta en 6.658 USD y nivel 14: con 200 USD el tope es floor(0,99 x 6.658 / 200) = 32 OA, con 150 '
                 'USD 43, con 270 USD 24 y con 350 USD 18. Ejemplo de la zona con el mínimo visto en 200 USD y el máximo en 500 USD: '
                 'un precio de 440 está en (440 - 200) / (500 - 200) = 80 % del rango, dentro de la zona de arriba de 30 y de 50 %. '
                 'Se prueban los dos sentidos porque no se sabe cuál gana: con el precio arriba es seguir la tendencia, con el precio '
                 'abajo es apostar al rebote. 2022 es el único año negativo de la ganadora de H015 (-598 USD contra +1.565 en 2023), y '
                 'ahí el precio de MSFT cae. El rango visto crece con el tiempo y los primeros días no dice mucho. Con 24 semillas '
                 'se ve cuánto es suerte.',
    'comprobacion': 'La combinación con pérdida máxima de dentro de 175 y de fuera de 200 USD es casi la ganadora de H015 (200 USD fijos: '
                    'promedio de 1,137 por semilla con 12 semillas, 6.658 USD, peor caída de 47,1 %, puntaje 1,109) con más tope '
                    'dentro de la zona. Cuenta como mejora una combinación con puntaje sobre 1,109 y 12 compras al año o más. Mirar el '
                    'promedio por sentido (arriba o abajo): si los dos dan lo mismo, la regla no sirve. Mirar el resultado por año (si '
                    '2022 mejora de -598 USD), peor caída, máximo de OA y desvío entre semillas. Si la ganadora queda en un borde (zona de '
                    '30 %, pérdida máxima de dentro de 150, de fuera de 350) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 30 niveles libres, más las OA abiertas (que suman a la lista); al azar dos pueden caer en el mismo precio '
                       'y queda uno', 'inicial': 30, 'rango': (2, 60)},
        'a': {'regla': 'Siempre 16 USD', 'inicial': 16.0, 'rango': (16.0, 16.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Pérdida máxima de fuera de la zona de 200, 270 o 350 USD; dentro de la zona vale 150 o 175 USD (va en la '
                                 'etiqueta d)', 'inicial': 270.0, 'rango': (150.0, 350.0), 'opciones': [200.0, 270.0, 350.0]},
        'delta_h': {'regla': 'Cada 30 días', 'inicial': 720.0, 'rango': (720.0, 720.0)},
        'd': {'regla': 'Sentido, tamaño de la zona y pérdida máxima de dentro: "arriba30_150" es el precio en el 30 % de arriba del rango '
                       'visto con 150 USD dentro de la zona; "abajo50_175" es la mitad de abajo con 175 USD. Los niveles son al azar: el '
                       '80 % en la banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 24,
              'opciones': [f'{s}{u}_{z}' for s in ('arriba', 'abajo') for u in (30, 50) for z in (150, 175)]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = 0.10
PESO = 0.8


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
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles, perdida_max=pm)
