HIPOTESIS = {
    'id': 'H022',
    'activo': 'MSFT',
    'compara_con': 'H021',
    'cambio': 'Se mueve el ancho de la banda bajo el precio donde va el 80 % de los niveles (10, 15 o 20 % del precio) junto con A en 34, 36 o 38 USD, '
              'que en H021 era 36 USD con banda de 10 %. Se cruza con 60 o 90 niveles y Δ de 12 o 15 días (36 combinaciones). Lo demás es la '
              'ganadora de H021: espera de 40 % antes de poner niveles, factor_B en 0,5, pérdida máxima de 160 USD, nivel de riesgo 14 y el '
              'otro 20 % de los niveles parejo. Cada combinación corre 16 semillas (576 corridas).',
    'mecanismo': 'En H020 A de 28, 32 y 36 USD dio 1,56, 1,53 y 2,67, y en H021 A de 36, 40, 44 y 48 USD dio 3,10, 2,76, 2,38 y 1,70: el '
                 'máximo es angosto en 36 USD y no se sabe por qué. Una pista que se midió: en la mejor corrida de H021 la banda de 10 % '
                 'mide 39,9 USD en la mediana de todo el periodo, casi lo mismo que A, y los niveles a menos de A del precio se descartan. En la '
                 'primera actualización (2022-09-20) 43 de 56 niveles quedaron a menos de A del precio, y en la segunda (2022-10-05) 47 de 59; '
                 'en el promedio de las 104 actualizaciones el descarte es de 10,7 % de los niveles y baja a 0 al final. Ejemplo con el '
                 'precio en 240 USD (como el 2022-10-19, con 238): la banda de 10 % va de 216 a 240 (24 USD), que cae entera dentro de A de 36 USD, '
                 'y solo quedan los niveles de la parte pareja (el 20 %); con banda de 20 % mide 48 USD y 12 USD de ella quedan fuera de A. Puede '
                 'ser que A en 36 USD funcione porque la banda angosta queda inútil y la compra la hacen los niveles parejos; no se midió. '
                 'Por eso se cruza el ancho de la banda con A: si el óptimo de A se mueve con el ancho, A y la banda van juntos.',
    'comprobacion': 'La combinación de banda de 10 %, A en 36 USD, 60 niveles, Δ de 15 días, factor_B en 0,5 y pérdida máxima de 160 USD es la ganadora '
                    'de H021 otra vez (3,611; 15.566 USD, peor caída de 36,9 %; el promedio por semilla fue 3,727): tiene que dar parecido con 16 '
                    'semillas. Cuenta como mejora una combinación con puntaje sobre 3,611 y 12 compras al año o más. Mirar el promedio por A '
                    'dentro de cada ancho de banda: si con banda ancha el mejor A baja o sube respecto de 36 USD, A y banda van juntos; si A de 36 '
                    'USD gana con las tres, el máximo es de A. Mirar la peor caída (pesa la mitad en el puntaje) y el resultado por año (2022 en '
                    '+8 USD). La confiabilidad de la mejor de H021 fue de 59 % con 12 semillas, así que una diferencia de 0,1 no cuenta. Si la '
                    'ganadora queda en un borde (A de 34 o de 38, banda de 20 %, 90 niveles, Δ de 12 días) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '60 o 90 niveles libres, más las OA abiertas', 'inicial': 60, 'rango': (2, 250), 'opciones': [60, 90]},
        'a': {'regla': 'A de 34, 36 o 38 USD', 'inicial': 36.0, 'rango': (34.0, 38.0), 'opciones': [34.0, 36.0, 38.0]},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 160 USD', 'inicial': 160.0, 'rango': (160.0, 160.0)},
        'delta_h': {'regla': 'Cada 12 o 15 días', 'inicial': 360.0, 'rango': (288.0, 360.0), 'opciones': [288.0, 360.0]},
        'd': {'regla': 'Ancho de la banda: "b15" es el 80 % de los niveles en el 15 % de abajo del precio y el otro 20 % parejo (la semilla fija el '
                       'sorteo). Espera de 40 % antes de poner niveles',
              'azar': True, 'semilla': 0, 'semillas': 16, 'opciones': ['b10', 'b15', 'b20']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

PESO = 0.8
ESPERA = 0.40


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.niveles and (e.maximo - e.minimo) / e.precio < ESPERA:
        return None
    ancho = int(p.d[1:]) / 100
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles)
