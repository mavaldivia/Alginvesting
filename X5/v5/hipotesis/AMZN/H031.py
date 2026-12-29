import pandas as pd

HIPOTESIS = {
    'id': 'H031',
    'activo': 'AMZN',
    'compara_con': 'H030',
    'cambio': 'Se prueba A en 13, 15 o 16 USD y el ancho de la banda en 5, 6 o 7 % bajo el precio en cinco fechas de partida (2022-05-09, 08-01, 10-31, 12-20 y 2023-03-06), con 12 semillas por combinación (45 combinaciones, 540 corridas). '
              'Lo demás es la ganadora de H030: 99,5 % de los niveles en la banda y el resto parejo, 250 niveles al azar, factor_B en 0,1, pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto y 74 USD dentro, Δ de 3 días y nivel de riesgo 14.',
    'mecanismo': 'En H030 la banda de 6 % y la de 7 % dieron 6,81 y 6,75 de promedio sobre cinco fechas (con 6 %: 8,14, 7,18, 5,97, 9,91 y 2,86; con 7 %: 6,85, 5,59, 6,50, 9,66 y 5,16), así que entre fechas no se distinguen, y la de 4 y 5 % no se ha probado fija (solo como parte de una regla en H029). '
                 'A en 15 USD sale de H020 a H022 con una sola partida, la del 2022-12-20 (espera de 100 %): en H022 A de 12, 13, 14, 15 y 16 USD dio 5,76, 5,97, 6,16, 6,29 y 5,39 (sube hasta 15 y baja 0,9 de golpe en 16) y en H021 A de 14, 18 y 22 USD dio 6,07, 4,96 y 3,44. No se sabe si el óptimo de A es el mismo con otras fechas ni si la baja de 16 USD es de la fecha. '
                 'A y la banda se cruzan: con el precio en 85 USD la banda de 6 % mide 5,1 USD y con el precio en 250 USD mide 15 USD, o sea que contra A de 15 USD la banda cubre un tercio de A al principio y una A entera en 2026. '
                 'Esta prueba mide A y el ancho en cinco fechas y no busca una fecha mejor; la de 2022-02-07 se deja fuera porque quemó la cuenta en H030. Es un camino de precios y las fechas son del mismo periodo.',
    'comprobacion': 'La combinación de banda de 6 % y A de 15 USD con partida del 2022-12-20 es la ganadora de H028 y H030 otra vez (9,829 y 9,907 de promedio) y tiene que dar parecido con 12 semillas. Cuenta como mejora una combinación con puntaje sobre 9,829 y 12 compras al año o más, aunque aquí no es el objetivo. '
                    'Mirar el promedio sobre las cinco fechas por A (13, 15 y 16 USD) y por ancho de banda (5, 6 y 7 %), el mínimo entre fechas de cada celda y las corridas quemadas. '
                    'Si 15 USD y 6 % quedan sobre las demás en el promedio de las cinco fechas, la referencia de AMZN se confirma; si otra celda tiene más promedio y un mínimo más alto, esa pasa a ser la referencia.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A fijo de 13, 15 o 16 USD', 'inicial': 15.0, 'rango': (13.0, 16.0), 'opciones': [13.0, 15.0, 16.0]},
        'factor_b': {'regla': 'Siempre 0,1', 'inicial': 0.1, 'rango': (0.1, 0.1)},
        'perdida_max': {'regla': 'Pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto; dentro vale 74 USD',
                        'inicial': 85.0, 'rango': (74.0, 85.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Ancho de la banda y fecha de partida: "p06@2022-12-20" es banda de 6 % bajo el precio, sin poner niveles hasta el 2022-12-20. '
                       'El 99,5 % de los niveles va en la banda y el resto parejo, al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 12, 'opciones': ['p05@2022-05-09', 'p05@2022-08-01', 'p05@2022-10-31', 'p05@2022-12-20', 'p05@2023-03-06', 'p06@2022-05-09', 'p06@2022-08-01', 'p06@2022-10-31', 'p06@2022-12-20', 'p06@2023-03-06', 'p07@2022-05-09', 'p07@2022-08-01', 'p07@2022-10-31', 'p07@2022-12-20', 'p07@2023-03-06']},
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
