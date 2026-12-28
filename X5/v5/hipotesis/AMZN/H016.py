HIPOTESIS = {
    'id': 'H016',
    'activo': 'AMZN',
    'compara_con': 'H014',
    'cambio': 'La pérdida máxima, que en AMZN fija el tope de OA, deja de ser fija y depende de dónde está el precio dentro del rango visto: '
              'dentro de una zona (arriba o abajo del rango, de 30 o 50 % de su tamaño) vale 85 u 88 USD y fuera de ella 95, 110 o 130 '
              'USD, o sea menos tope. Se cruzan el sentido de la zona, su tamaño, la pérdida máxima de dentro y la de fuera, todas las '
              'combinaciones (24 combinaciones). Nivel de riesgo en 10. Los niveles son los de la ganadora de H014: 250 al azar con el '
              '80 % en la banda del 10 % bajo el precio y el 20 % parejo, regenerados cada 3 días. Cada combinación corre 23 '
              'semillas (552 corridas). A en 6 USD y factor_B en 0,35.',
    'mecanismo': 'En AMZN el tope de OA sí mueve el resultado: con nivel 5 en vez de 10 el valor baja de 18.685 a 14.875 USD y la caída de 81,6 a '
                 '66,7 % (misma combinación, mismas 20 semillas, L010). Lo que no se sabe es en qué parte del recorrido sirve el tope '
                 'extra. El resultado por año de la ganadora de H014 es 2022 -2.354 USD (el precio cae de 170 a 85 USD), +2.138 en 2023, '
                 '+2.219, +3.843 y +9.774 en 2026. La pérdida máxima no baja de 85 USD fija porque se rompe (con 83 USD el promedio '
                 'cae a 0,82, y el 36 % de las corridas quema la cuenta), así que el tope se mueve hacia arriba: 95, 110 o 130 USD '
                 'fuera de la zona. Ejemplo con la cuenta en 17.000 USD y nivel 10: con 85 USD el tope es floor(0,85 x 17.000 / 85) '
                 '= 170 OA, con 95 USD 152, con 110 USD 131 y con 130 USD 111; con la cuenta en 3.000 USD, 30, 26, 23 y 19. Ejemplo de '
                 'la zona con el mínimo visto en 85 USD y el máximo en 240 USD: un precio de 200 está en (200 - 85) / (240 - 85) = 74 % '
                 'del rango, dentro de la zona de arriba de 30 y de 50 %. Se prueban los dos sentidos porque no se sabe cuál gana: con '
                 'el precio arriba es seguir la tendencia, con el precio abajo es apostar al rebote. El rango visto crece con el tiempo '
                 'y los primeros días no dice mucho. Con 23 semillas se ve cuánto es suerte.',
    'comprobacion': 'Contra la ganadora de H014 (pérdida máxima fija en 85 USD: promedio de 2,655 por semilla con 20 semillas, 18.621 USD, '
                    'peor caída de 81,5 %, puntaje 2,617). Cuenta como mejora una combinación con puntaje sobre 2,617 y 12 compras al '
                    'año o más. Mirar el promedio por sentido (arriba o abajo) y por tamaño de zona: si los dos sentidos dan lo '
                    'mismo, la regla no sirve. Mirar el resultado por año (si 2022 sube de -2.354 USD y 2026 no baja de +9.774), peor '
                    'caída (pesa la mitad en el puntaje), máximo de OA y desvío entre semillas. Si la ganadora queda en un borde (zona '
                    'de 30 %, pérdida máxima de dentro de 85, de fuera de 95 o de 130) la siguiente lo pasa.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,35', 'inicial': 0.35, 'rango': (0.35, 0.35)},
        'perdida_max': {'regla': 'Pérdida máxima de fuera de la zona de 95, 110 o 130 USD; dentro de la zona vale 85 u 88 USD (va en la '
                                 'etiqueta d)', 'inicial': 110.0, 'rango': (85.0, 130.0), 'opciones': [95.0, 110.0, 130.0]},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Sentido, tamaño de la zona y pérdida máxima de dentro: "arriba30_85" es el precio en el 30 % de arriba del rango '
                       'visto con 85 USD dentro de la zona; "abajo50_88" es la mitad de abajo con 88 USD. Los niveles son al azar: el '
                       '80 % en la banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 23,
              'opciones': [f'{s}{u}_{z}' for s in ('arriba', 'abajo') for u in (30, 50) for z in (85, 88)]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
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
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
