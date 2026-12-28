HIPOTESIS = {
    'id': 'H026',
    'activo': 'NVDA',
    'compara_con': 'H024',
    'cambio': 'Se prueban las bandas angostas que quedaron en el borde en H024 junto con el tope de OA: banda de 4, 5 o 6 % bajo el precio (ahí va el 80 % '
              'de los niveles), Δ de 2 o 3 días, A en 6 o 7 USD y pérdida máxima de 55, 65 o 80 USD fuera del 30 % de arriba del rango visto (36 '
              'combinaciones). Lo demás es la ganadora de H024: factor_B en 0,7, pérdida máxima de 45 USD dentro de esa zona, espera de 35 % antes de '
              'poner niveles, nivel de riesgo 14 y 250 niveles al azar con el otro 20 % parejo. Cada combinación corre 16 semillas (576 corridas).',
    'mecanismo': 'En H024 la banda de 6, 8 y 10 % dio 2,93, 2,90 y 2,72 de puntaje promedio, con compras de 5.430, 5.091 y 4.778 y peor caída de 47,0, 42,4 y '
                 '39,6 %: más angosta compra más y gana más valor, a cambio de más caída, y la caída pesa la mitad en el puntaje. Faltan las de 4 y 5 %, '
                 'el borde de lo probado. En la mejor corrida de H025 (banda de 8 %) las OA están en el tope de OA el 24,2 % de las horas y sobre el 90 % del '
                 'tope el 28,1 %; con una banda más angosta se llenan más OA y el tope debería mandar más (en H008, con 360 y 720 niveles, las bandas de 3 y 6 % '
                 'llenaban todo con OA y el tope de OA mandaba). Esa corrida tuvo su peor caída, de 45,5 %, del 2024-07-09 al 2024-08-05: la cuenta bajó de '
                 '11.671 a 6.366 USD, las OA pasaron de 109 a 167 y el tope era 97 con el precio en 93,0 USD. El tope es floor(0,99 x cuenta / pérdida máxima): '
                 'con la cuenta en 10.372 USD (la mediana de esa corrida) da 157 con pérdida máxima de 65 USD, 186 con 55 y 128 con 80. En H018 y H019, sin '
                 'espera (y con Δ de 1 día en H019), la pérdida máxima de fuera de 55, 65, 80, 100 y 120 USD dio 2,86, 2,97, 2,98, 2,94 y 2,75; con una banda angosta '
                 'y la espera de 35 % puede que más pérdida máxima (menos tope) ayude, y eso no se midió. Δ de 2 días con banda de 8 % dio 2,75 contra 2,93 '
                 'de 3 días en H023; con la banda de 4 a 6 % no se sabe.',
    'comprobacion': 'La combinación de banda de 6 %, Δ de 3 días, A en 6 USD y pérdida máxima de 65 USD fuera de la zona es la mejor de H024 otra vez '
                    '(3,177; 33.555 USD, peor caída de 39,6 %): tiene que dar parecido con 16 semillas. Cuenta como mejora una combinación con puntaje '
                    'sobre 3,177 y 12 compras al año o más; con la diferencia de H024 a H023 en +0,036, que es ruido, hace falta más que eso para decir que '
                    'una banda más angosta ayuda. Mirar el promedio por banda de 4, 5 y 6 % dentro de cada pérdida máxima: si la banda angosta sube con 80 USD '
                    'y baja con 55, el tope de OA es lo que la frena; si baja en todas, la banda de 6 % es el óptimo. Mirar compras, valor final, peor caída '
                    '(pesa la mitad), el máximo de OA y las corridas quemadas. Si la ganadora queda en un borde (banda de 4 %, Δ de 2 días, A de 6 o de 7, '
                    'pérdida máxima de 55 u 80 USD) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 6 o 7 USD', 'inicial': 6.0, 'rango': (6.0, 7.0), 'opciones': [6.0, 7.0]},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 55, 65 o 80 USD fuera del 30 % de arriba del rango visto; dentro vale 45 USD',
                        'inicial': 65.0, 'rango': (45.0, 80.0), 'opciones': [55.0, 65.0, 80.0]},
        'delta_h': {'regla': 'Cada 2 o 3 días', 'inicial': 72.0, 'rango': (48.0, 72.0), 'opciones': [48.0, 72.0]},
        'd': {'regla': 'Ancho de la banda: "b5" es el 80 % de los niveles en el 5 % de abajo del precio y el 20 % parejo (la semilla fija el '
                       'sorteo). Espera de 35 % antes de poner niveles',
              'azar': True, 'semilla': 0, 'semillas': 16, 'opciones': ['b4', 'b5', 'b6']},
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
