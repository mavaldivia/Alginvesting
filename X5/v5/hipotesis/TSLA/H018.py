HIPOTESIS = {
    'id': 'H018',
    'activo': 'TSLA',
    'compara_con': 'H017',
    'cambio': 'Se pasan los bordes de la ganadora de H017 (más tope de OA con el precio abajo en el rango visto): la zona de abajo pasa a 40, 50 '
              'o 60 % del rango, la pérdida máxima de dentro baja a 75, 85 o 95 USD y la de fuera sube a 170, 250 o 400 USD (menos '
              'tope). Todas las combinaciones (27 combinaciones). Nivel de riesgo en 0, el de la demo. Los niveles son los de H017: 180 '
              'al azar en el tercio de abajo del rango visto, regenerados cada 24 horas. Cada combinación corre 24 semillas (648 '
              'corridas). A en 20 USD y factor_B en 0,85.',
    'mecanismo': 'En H017 la mejor (3,270; 7.105 USD, peor caída de 70,6 %) quedó en el borde de la pérdida máxima de fuera (170 USD, lo más '
                 'alto que se probó) y la de dentro (85 USD, la más baja con zona de abajo), con la zona de abajo de 50 %. Con más tope '
                 'arriba el resultado se rompía (0,78 a 1,77), y entre las zonas de 30 y 50 % de arriba daba lo mismo a tres decimales. '
                 'Una lectura posible, no medida, es que arriba el tope casi nunca aprieta, porque los niveles están en el tercio de '
                 'abajo y las OA compradas ahí se cierran antes de llegar a la mitad de arriba. Si es así, la pérdida máxima de fuera de '
                 'la zona (con el precio arriba) no cambia el resultado: 170, 250 y 400 USD tendrían que dar lo mismo, y es una '
                 'prueba de esa lectura. Ejemplo con la cuenta en 3.000 USD y nivel 0: con 85 USD el tope es floor(0,5 x 3.000 / 85) = 17 '
                 'OA, con 170 USD 8, con 250 USD 6 y con 400 USD 3; con 75 USD 20 y con 95 USD 15. La pérdida máxima de 80 USD fija '
                 'rinde menos que la de 100 (H015: 0,57 y 2,25 con A en 18 y 20, contra 2,46 y 2,60), así que 75 es un riesgo. La confiabilidad del '
                 'promedio de la mejor de H017 fue de 68 % con 24 semillas; aquí también 24 semillas para poder comparar las '
                 'mismas.',
    'comprobacion': 'La combinación de zona de abajo de 50 %, 85 USD adentro y 170 USD afuera es la ganadora de H017 (promedio de 3,369 por '
                    'semilla con 24 semillas, 7.105 USD, peor caída de 70,6 %, puntaje 3,270) y tiene que dar lo mismo con las mismas '
                    'semillas. Cuenta como mejora una combinación con puntaje sobre 3,270 y 12 compras al año o más. Si con 170, 250 y '
                    '400 USD afuera el resultado es igual, el tope de arriba no aprieta y lo que cuenta es solo cuánto tope hay '
                    'abajo. Mirar el promedio por zona (40, 50, 60 %) y por pérdida máxima de dentro (75, 85, 95); mirar el '
                    'resultado por año (2022 en -1.797 USD en H017), peor caída y máximo de OA. Si la ganadora queda en un borde '
                    '(zona de 40 o de 60 %, pérdida máxima de dentro de 75 o de 95, de fuera de 400) la siguiente lo pasa.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 180, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 20 USD', 'inicial': 20.0, 'rango': (20.0, 20.0)},
        'factor_b': {'regla': 'Siempre 0,85', 'inicial': 0.85, 'rango': (0.85, 0.85)},
        'perdida_max': {'regla': 'Pérdida máxima de fuera de la zona de 170, 250 o 400 USD; dentro de la zona vale 75, 85 o 95 USD (va en la '
                                 'etiqueta d)', 'inicial': 170.0, 'rango': (75.0, 400.0), 'opciones': [170.0, 250.0, 400.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Tamaño de la zona de abajo y pérdida máxima de dentro: "abajo50_85" es el precio en la mitad de abajo del rango '
                       'visto con 85 USD dentro de la zona. Los niveles son al azar en el tercio de abajo del rango visto (la semilla '
                       'fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 24,
              'opciones': [f'abajo{u}_{z}' for u in (40, 50, 60) for z in (75, 85, 95)]},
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
