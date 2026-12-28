HIPOTESIS = {
    'id': 'H024',
    'activo': 'AMZN',
    'compara_con': 'H023',
    'cambio': 'Se pasa el borde de la pérdida máxima de H023 (85 USD dentro de la mitad de arriba del rango visto) y se cruza con la de fuera: dentro 78, 80, 82 '
              'o 85 USD y fuera 85, 90 o 95 USD (con 85 dentro y 85 fuera la pérdida máxima es fija), A en 14,5 o 15 USD y factor_B en 0,05 o 0,1 '
              '(48 combinaciones). Lo demás es la ganadora de H023: espera de 100 % antes de poner niveles, Δ de 3 días, nivel de riesgo 14 y 250 niveles al azar '
              'con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo. Cada combinación corre 12 semillas (576 corridas).',
    'mecanismo': 'En H023 la pérdida máxima de dentro de 85, 95 y 110 USD dio 7,09, 6,84 y 6,34, con 0 % de corridas quemadas: bajarla (más tope de OA) '
                 'compró más y ganó más, y 85 quedó en el borde. En H014 (nivel 10, sin espera, sin zona, A de 4,5 a 8 USD) la pérdida máxima de 83, 85 y 88 USD dio '
                 '0,82, 2,29 y 2,24, con 80 USD en 0,00 (H012) y 70 USD en -1,61 (H011), y en H015 con nivel 5 el 43 % de las corridas con 75 USD quemaba la cuenta: había un '
                 'precipicio bajo unos 85 USD. Esas corridas partían sin espera, con las 12 OA compradas el primer día cerca de 169 USD que llenan el '
                 'tope hasta 2024 (L004); con espera de 100 % el 2022 queda en 0 y no se sabe si el precipicio se mueve. El tope es floor(0,99 x cuenta / pérdida '
                 'máxima): con la cuenta en 9.231 USD (la mediana de la mejor corrida de H022) da 107 con 85, 111 con 82, 114 con 80 y 117 con 78. En esa corrida de H022 las OA '
                 'llegan al tope el 19,5 % de las horas y la peor caída (48,1 %, del 2025-02-04 al 2025-04-21) pasó con 30 OA que subieron a 124 con un tope de 79: '
                 'más tope también deja más OA en una caída, y no se sabe si el corte de pérdida (la pérdida máxima es también el stop de cada OA) más angosto cierra más '
                 'OA en pérdida y le saca lo que gana con el tope. La pérdida máxima de fuera de 95 y 120 USD dio 6,84 y 6,67 en H023, y en H016 (nivel 10, sin espera) la '
                 'de fuera de 95, 110 y 130 dio 2,47, 2,31 y 2,00; se prueba 90 y 85. factor_B de 0,1, 0,15 y 0,2 dio 5,96, 5,87 y 5,90 en H022 y 0,1 es el borde.',
    'comprobacion': 'La combinación de A en 15 USD, factor_B en 0,1, pérdida máxima de 95 USD fuera y 85 USD dentro es la ganadora de H023 otra vez (7,201; 35.373 USD, '
                    'peor caída de 49,5 %; el promedio por semilla fue 7,274 con 24 semillas): tiene que dar parecido con 12 semillas. Cuenta como mejora '
                    'una combinación con puntaje sobre 7,201 y 12 compras al año o más. Mirar el promedio por pérdida máxima de dentro (78, 80, 82 y 85), con las corridas '
                    'quemadas: si 78 y 80 suben sin quemar, el precipicio de H014 se movió con la espera; si empiezan a quemar o a bajar, el borde es 82 u 85 USD. '
                    'Mirar si la fija de 85 USD (85 dentro y 85 fuera) le gana o pierde a la de zona (95 fuera), que dice si la regla de zona sigue sirviendo con nivel 14. '
                    'Mirar la peor caída (pesa la mitad en el puntaje), el máximo de OA y el resultado por año (2022 en 0). Si la ganadora queda en un borde (78 USD dentro, 85 o 95 '
                    'fuera, A de 14,5 o de 15, factor_B de 0,05 o de 0,1) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A fijo de 14,5 o 15 USD', 'inicial': 15.0, 'rango': (14.5, 15.0), 'opciones': [14.5, 15.0]},
        'factor_b': {'regla': 'factor_B de 0,05 o 0,1', 'inicial': 0.1, 'rango': (0.05, 0.1), 'opciones': [0.05, 0.1]},
        'perdida_max': {'regla': 'Pérdida máxima de 85, 90 o 95 USD fuera de la mitad de arriba del rango visto; dentro vale 78, 80, 82 o 85 USD (va en la '
                                 'etiqueta d)',
                        'inicial': 95.0, 'rango': (78.0, 95.0), 'opciones': [85.0, 90.0, 95.0]},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Pérdida máxima de dentro de la zona: "z82" es 82 USD con el precio en la mitad de arriba del rango visto. Espera de 100 % antes '
                       'de poner niveles y niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 12, 'opciones': ['z78', 'z80', 'z82', 'z85']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.10
PESO = 0.8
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
    pos = _posicion(e)
    pm = p.perdida_max
    pm_zona = float(p.d[1:])
    # El precio está en la mitad de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = pm_zona
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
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
