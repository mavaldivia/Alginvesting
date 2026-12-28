HIPOTESIS = {
    'id': 'H021',
    'activo': 'AMZN',
    'compara_con': 'H020',
    'cambio': 'Se pasa el borde de A de la ganadora de H020 de dos maneras: A fijo en 14, 18 o 22 USD, o A como porcentaje del precio de ese momento (5, 8 '
              'o 12 %). Se cruza con factor_B en 0,2 o 0,35 y Δ de 3 o 4 días (24 combinaciones). Lo demás es la ganadora de H020: espera de '
              '100 % antes de poner niveles, pérdida máxima de 95 USD fuera de la mitad de arriba del rango visto y 85 USD dentro, nivel de '
              'riesgo 10 y 250 niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo. Cada combinación corre 24 '
              'semillas (576 corridas).',
    'mecanismo': 'En H020 la mejor (5,864; 30.004 USD, peor caída de 50,4 %, 237 OA a la vez) usó A en 14 USD, factor_B en 0,35 y Δ de 3 días. Los '
                 'promedios por A de 10, 12 y 14 USD fueron 4,41, 4,62 y 4,99: sube sin parar y quedó en el borde. AMZN pasa de 84,6 USD '
                 'el 2022-12-19, cuando parten los niveles, a 269,2 USD al final, así que un A fijo de 14 USD es el 17 % del precio al partir y '
                 'el 5 % al final. Ejemplo: con A en 8 % del precio, A es 6,8 USD con el precio en 85 y 21,5 USD con el precio en 269. No se '
                 'sabe si lo que sube con A es la distancia al partir (en la primera actualización, con A más grande se descartan más niveles '
                 'por estar a menos de A del precio: 49 de 114 con A en 14 USD) o la de más tarde; por eso se prueba A fijo más grande y A '
                 'como porcentaje. En ANT A como porcentaje no ayudó (con 32 días y un camino de precios); en AMZN el precio se triplica y '
                 'es otro caso. factor_B de 0,35 ganó a 0,5 y 0,7 en H020, y 0,2 se prueba para ver si bajar más sigue ayudando con A '
                 'grande (con A en 14 USD, B es 4,9 USD con 0,35 y 2,8 USD con 0,2).',
    'comprobacion': 'La combinación de A fijo en 14 USD, factor_B en 0,35 y Δ de 3 días es la ganadora de H020 otra vez (5,864, 30.004 USD, peor caída de '
                    '50,4 %): tiene que dar parecido con 24 semillas. Cuenta como mejora una combinación con puntaje sobre 5,864 y 12 compras al '
                    'año o más. Mirar el promedio por regla de A (fijo de 14, 18, 22 y porcentaje de 5, 8, 12 %): si sube con A fijo sobre 14, el borde '
                    'sigue abierto; si el porcentaje gana, A tiene que seguir al precio. Mirar la peor caída (pesa la mitad en el puntaje), el '
                    'máximo de OA y el resultado por año (2023 en +3.322 USD y 2026 en +12.260 en H020). Si la ganadora queda en un borde (A fijo de 22 o '
                    'porcentaje de 12, factor_B de 0,2, Δ de 3 o de 4 días) la siguiente lo pasa.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A fijo de 14, 18 o 22 USD, o el 5, 8 o 12 % del precio de ese momento (va en la etiqueta d)', 'inicial': 14.0,
              'rango': (3.0, 40.0)},
        'factor_b': {'regla': 'factor_B de 0,2 o 0,35', 'inicial': 0.35, 'rango': (0.2, 0.35), 'opciones': [0.2, 0.35]},
        'perdida_max': {'regla': 'Pérdida máxima de 95 USD fuera de la mitad de arriba del rango visto; dentro vale 85 USD',
                        'inicial': 95.0, 'rango': (85.0, 95.0)},
        'delta_h': {'regla': 'Cada 3 o 4 días', 'inicial': 72.0, 'rango': (72.0, 96.0), 'opciones': [72.0, 96.0]},
        'd': {'regla': 'Regla de A: "f18" es A fijo en 18 USD y "p8" es A en 8 % del precio. Espera de 100 % antes de poner niveles y niveles al '
                       'azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 24, 'opciones': ['f14', 'f18', 'f22', 'p5', 'p8', 'p12']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.10
PESO = 0.8
PM_ZONA = 85.0
ZONA = 0.50
ESPERA = 1.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    valor = float(p.d[1:])
    a = valor if p.d[0] == 'f' else valor / 100 * e.precio
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = PM_ZONA
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(a=a, perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, a=a, perdida_max=pm)
