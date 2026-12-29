import pandas as pd

HIPOTESIS = {
    'id': 'H032',
    'activo': 'AMZN',
    'compara_con': 'H031',
    'cambio': 'Se sigue el ancho de la banda hacia arriba (7, 8, 9 y 10 % bajo el precio) en las cinco fechas de partida de H031 (2022-05-09, 08-01, 10-31, 12-20 y 2023-03-06), con 27 semillas por combinación (20 combinaciones, 540 corridas). '
              'Lo demás es la ganadora de H030 y H031: A en 15 USD, 99,5 % de los niveles en la banda y el resto parejo, 250 niveles al azar, factor_B en 0,1, pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto y 74 USD dentro, Δ de 3 días y nivel de riesgo 14.',
    'mecanismo': 'En H031 la banda de 7 % fue la más robusta entre fechas (6,78 de promedio contra 6,09 con 6 % y 3,83 con 5 %; con A en 15 USD, 6,72 con 7 % y mínimo de 5,14 contra 7,13 con 6 % y mínimo de 3,64) y quemó menos corridas (1,7 % contra 3,3 % con A en 15 USD), y quedó en el borde de lo probado hacia arriba. '
                 'La banda angosta pierde sobre todo en las partidas tardías (el 2023-03-06 dio 2,9 con 6 % y 5,2 con 7 % en H030), o sea que más ancho baja el riesgo; en GOOGL (H032) entre 9 y 11 % no hubo diferencia sobre el ruido. En AMZN, con la partida del 2022-12-20, la banda de 8, 7 y 6 % dio 9,197 en H026 (99 % de los niveles), 9,658 en H027 (con 45 semillas) y 9,907 en H028 (99,5 %), o sea que sube hacia lo angosto con esa fecha y al revés entre fechas; más ancho que 8 % no se ha probado con A de 15 USD. '
                 'Con el precio en 85 USD (2022-12-20) la banda de 7 % mide 6 USD, 0,4 A, y con el precio en 250 USD mide 17,5 USD, 1,2 A; con 10 % mide 8,5 y 25 USD. '
                 'No se sabe dónde queda el óptimo de AMZN entre 7 y 10 %; la prueba mide eso en cinco fechas y no busca una fecha mejor. Es un camino de precios y las fechas son del mismo periodo.',
    'comprobacion': 'La combinación de banda de 7 % con partida del 2022-12-20 es la de H031 otra vez (9,658 en H030 y 9,043 en H031) y tiene que dar parecido con 27 semillas. Cuenta como mejora una combinación con puntaje sobre 9,829 y 12 compras al año o más, aunque aquí no es el objetivo. '
                    'Mirar el promedio por ancho (7, 8, 9 y 10 %) sobre las cinco fechas, el mínimo entre fechas de cada ancho y las corridas quemadas. '
                    'Si el promedio sigue subiendo con el ancho, el óptimo está más allá de 10 %; si baja, queda adentro de 7 a 10 %.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 15 USD', 'inicial': 15.0, 'rango': (15.0, 15.0)},
        'factor_b': {'regla': 'Siempre 0,1', 'inicial': 0.1, 'rango': (0.1, 0.1)},
        'perdida_max': {'regla': 'Pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto; dentro vale 74 USD',
                        'inicial': 85.0, 'rango': (74.0, 85.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Ancho de la banda y fecha de partida: "p08@2022-12-20" es banda de 8 % bajo el precio, sin poner niveles hasta el 2022-12-20. '
                       'El 99,5 % de los niveles va en la banda y el resto parejo, al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 27, 'opciones': ['p07@2022-05-09', 'p07@2022-08-01', 'p07@2022-10-31', 'p07@2022-12-20', 'p07@2023-03-06', 'p08@2022-05-09', 'p08@2022-08-01', 'p08@2022-10-31', 'p08@2022-12-20', 'p08@2023-03-06', 'p09@2022-05-09', 'p09@2022-08-01', 'p09@2022-10-31', 'p09@2022-12-20', 'p09@2023-03-06', 'p10@2022-05-09', 'p10@2022-08-01', 'p10@2022-10-31', 'p10@2022-12-20', 'p10@2023-03-06']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.50
PM_ZONA = 74.0
PESO = 0.995


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    banda_txt, fecha = p.d.split('@')
    ancho = int(banda_txt[1:]) / 100
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = PM_ZONA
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
