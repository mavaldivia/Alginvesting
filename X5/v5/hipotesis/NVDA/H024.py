HIPOTESIS = {
    'id': 'H024',
    'activo': 'NVDA',
    'compara_con': 'H023',
    'cambio': 'Se prueba un Δ más largo junto con el ancho de la banda de los niveles: Δ de 3, 4, 5 o 6 días, banda de 6, 8 o 10 % bajo el precio '
              '(ahí va el 80 % de los niveles) y A en 6 o 7 USD (24 combinaciones). Lo demás es la ganadora de H023: factor_B en 0,7, pérdida '
              'máxima de 65 USD fuera del 30 % de arriba del rango visto y 45 USD dentro, espera de 35 % antes de poner niveles, nivel de riesgo '
              '14 y 250 niveles al azar con el otro 20 % parejo. Cada combinación corre 24 semillas (576 corridas).',
    'mecanismo': 'En H023 Δ de 3 días dio 2,925 de promedio contra 2,750 de 2 días y quedó en el borde de lo probado. En H015, sin espera, Δ de 5 días '
                 'bajaba (2,18 contra 2,47 de 3 días) con banda de 8, 12 y 16 % juntas, y la espera de 35 % cambió lo que hace Δ (L016), así que '
                 'vale volver a mirarlo. Entre una actualización y otra los niveles quedan quietos mientras el precio se mueve: en NVDA, de '
                 'cierre a cierre, el movimiento en 3, 4, 5 y 6 días es de 2,5, 3,1, 3,4 y 3,8 % en la mediana y de 7,4, 8,6, 9,3 y 10,6 % en el '
                 '10 % de los casos más grandes (todo el periodo, medido de las velas). Ejemplo con el precio en 100 USD y banda de 8 %: los '
                 'niveles quedan entre 92 y 100 USD; si el precio sube 9 % antes de la próxima actualización, los niveles quedan 8 a 17 % bajo '
                 'él y no se compra hasta que se regeneran, y si baja 9 %, el precio cruza toda la banda. No se sabe si una banda más ancha '
                 '(10 %) compensa un Δ más largo, ni si una más angosta (6 %) rinde más con Δ corto; por eso se cruzan. La pérdida máxima de dentro de la zona '
                 'se dejó en 45 USD, que en H019 fue el mejor de 40, 45 y 50.',
    'comprobacion': 'La combinación de Δ de 3 días, banda de 8 %, A en 7 USD, factor_B en 0,7 y pérdida máxima de 65 USD es la ganadora de H023 otra vez '
                    '(3,141, 33.535 USD, peor caída de 42,4 %): tiene que dar parecido con 24 semillas. Cuenta como mejora una combinación con '
                    'puntaje sobre 3,141 y 12 compras al año o más. Mirar el promedio por Δ dentro de cada banda: si el mejor Δ sube con la banda ancha '
                    'y baja con la angosta, el ancho compensa lo que se mueve el precio; si Δ de 3 días gana en las tres, el óptimo está ahí. '
                    'Mirar la peor caída (pesa la mitad en el puntaje), el máximo de OA y el resultado por año (2022 en -305 USD en promedio en H023). '
                    'Si la ganadora queda en un borde (Δ de 6 días, banda de 6 o de 10 %, A de 6 o de 7 USD) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 6 o 7 USD', 'inicial': 7.0, 'rango': (6.0, 7.0), 'opciones': [6.0, 7.0]},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD fuera del 30 % de arriba del rango visto; dentro vale 45 USD',
                        'inicial': 65.0, 'rango': (45.0, 65.0)},
        'delta_h': {'regla': 'Cada 3, 4, 5 o 6 días', 'inicial': 72.0, 'rango': (72.0, 144.0), 'opciones': [72.0, 96.0, 120.0, 144.0]},
        'd': {'regla': 'Ancho de la banda: "b8" es el 80 % de los niveles en el 8 % de abajo del precio y el 20 % parejo (la semilla fija el '
                       'sorteo). Espera de 35 % antes de poner niveles',
              'azar': True, 'semilla': 0, 'semillas': 24, 'opciones': ['b6', 'b8', 'b10']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO = 0.8
PM_ZONA = 45.0
ZONA = 0.30
ESPERA = 0.35


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    ancho = int(p.d[1:]) / 100
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en el 30 % de arriba del rango visto (posición desde 0,70).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = PM_ZONA
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
