import pandas as pd

# p: ancho de la banda bajo el precio en milésimas del precio ('p060' es 6,0 %, la ganadora de H044).
ANCHOS = [55, 60, 65, 70, 75, 80, 90]

HIPOTESIS = {
    'id': 'H045',
    'activo': 'AMZN',
    'compara_con': 'H044',
    'cambio': 'Con el nivel de riesgo en 100 (H044) se afina el ancho de la banda de niveles, que se eligió cuando el tope de OA aún apretaba: banda de 5,5, 6,0, 6,5, 7,0, 7,5, 8,0 y 9,0 % bajo el precio (antes 6 o 7 %), con el 99,5 % de los niveles en ella, cruzada con factor_B de 0,1 o 0,2 y pérdida máxima base de 85 o 100 USD (dentro de la mitad de arriba del rango visto vale 74/85 de ese valor). Ejemplo: con el precio en 150 USD, la banda de 6,0 % va de 141 a 150 USD y la de 9,0 % de 136,5 a 150 USD. Son 28 combinaciones con 72 semillas, 2.016 corridas, partiendo el 2022-12-20 como en H044. Lo demás es H044: nivel de riesgo 100, 250 niveles al azar, A en 15 USD y Δ de 3 días.',
    'mecanismo': 'En AMZN la ganadora de H044 (11,427; 52.694 USD, peor caída de 44,5 %, banda de 6 %) está cerca de un precipicio por el lado angosto, y con el tope de OA en 141 el óptimo de la banda puede haberse movido. Antes de formular se midió con nivel 100, pérdida máxima de 85 USD, factor_B de 0,1 y partida del 2022-12-20 (valor final promedio en USD y peor caída promedio): banda de 3, 4, 5, 6 y 7 %: 7.831 y 37 %, 29.553 y 60 %, 40.168 y 58 %, 52.154 y 47 %, 52.559 y 44 % (6 semillas; con 3, 4 y 5 % se queman 2, 2 y 1 cuentas de 6); banda de 6, 6,5, 7, 7,5, 8, 9 y 10 % (8 semillas): 52.236 y 46 %, 51.722 y 46 %, 52.123 y 44 %, 51.402 y 45 %, 50.397 y 44 %, 49.733 y 41 % y 46.745 y 40 %; banda de 5,5 % (12 semillas): 41.429 y 55 %, con 2 cuentas de 12 quemadas, contra 52.682 y 45 % de la de 6 %. O sea que el valor queda parejo entre 6 y 7,5 %, la banda de 5,5 % es el precipicio y la caída pasa de 44 % con 8 % a 41 y 40 % con 9 y 10 %. La pérdida máxima de 85 y 100 USD da 52.154 y 51.943 USD con A de 15 USD (y 60 a 70 baja a 49.300, mientras 150 y 200 suben la caída a 50 y 52 %), y A de 18 USD hunde las cuentas (de 1.647 a 19.189 USD promedio según la pérdida máxima), así que quedan en 15 USD. factor_B de 0,05, 0,1 y 0,2 da 52.700, 52.200 y 52.700 USD y 0,3 baja a 50.600, y la zona de pérdida máxima de arriba de 87 a 115 % da lo mismo, por lo que se dejan 0,1 y 0,2 y la zona de 74/85. Ensanchar la banda cuando hay muchas OA abiertas, que en NVDA subió las partidas tardías, no sirve en AMZN: con 30 a 150 OA la caída de 2022 baja de 44 % a 35 a 42 % pero el valor baja de 53.306 USD a entre 36.362 y 52.530 USD, y la partida del 2023-06-05 cae de 39.520 USD a 3.800 a 4.200 USD en casi todas las reglas. Son 6 a 12 semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es p060 con factor_B de 0,1 y pérdida máxima de 85 USD, la ganadora de H044 (11,427 con 334 semillas), con los mismos datos y las mismas semillas del resto. Cuenta como mejora una combinación con puntaje sobre 11,427 y 12 compras al año o más. Mirar el promedio por semilla por ancho de banda (5,5 a 9 %), por factor_B y por pérdida máxima, las cuentas hundidas (valor final bajo 3.000 USD), la peor caída por celda y la confiabilidad. Si la ganadora es la de 7,0 o 7,5 % con puntaje parecido y menos caída, la banda de 6 % estaba en el borde del precipicio y la mejor se mueve hacia adentro; si queda en 5,5 o 9 % la siguiente pasa ese borde. Con 72 semillas por combinación y 28 combinaciones, una diferencia de menos de 0,2 de puntaje entre bandas de 6 a 7,5 % es de ruido y se toma la de menos caída.',
    'nivel_riesgo': 100,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 15 USD', 'inicial': 15.0, 'rango': (15.0, 15.0)},
        'factor_b': {'regla': 'factor_B de 0,1 o 0,2', 'inicial': 0.1, 'rango': (0.1, 0.2), 'opciones': [0.1, 0.2]},
        'perdida_max': {'regla': 'Pérdida máxima base de 85 o 100 USD fuera de la mitad de arriba del rango visto; dentro vale 74/85 de ese valor, nunca bajo 60 USD',
                        'inicial': 85.0, 'rango': (60.0, 100.0), 'opciones': [85.0, 100.0]},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Ancho de la banda y fecha de partida: "p065@2022-12-20" es banda de 6,5 % bajo el precio, sin poner niveles hasta el 2022-12-20. '
                       'El 99,5 % de los niveles va en la banda y el resto parejo, al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 72, 'opciones': [f'p{b:03d}@2022-12-20' for b in ANCHOS]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.50
PM_ZONA_REL = 74.0 / 85.0
PM_MIN = 60.0
PESO = 0.995


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    cuerpo, fecha = p.d.split('@')
    ancho = int(cuerpo[1:]) / 1000
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = max(PM_MIN, pm * PM_ZONA_REL)
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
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
