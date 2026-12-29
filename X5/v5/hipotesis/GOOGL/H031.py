import pandas as pd

HIPOTESIS = {
    'id': 'H031',
    'activo': 'GOOGL',
    'compara_con': 'H030',
    'cambio': 'Se prueba el ancho de la banda (8, 10 o 12 % bajo el precio) y la parte de los niveles que va en ella (90, 95 o 99 %) en las seis fechas de partida de H030 (los lunes del 2022-05-09 al 2022-06-13), con 10 semillas por combinación (54 combinaciones, 540 corridas). '
              'Lo demás es la referencia robusta de H030: banda fija sin regla de distancia, 250 niveles al azar, A en 3,5 USD, pérdida máxima fija de 70 USD, Δ de 7 días, factor_B en 1 y nivel de riesgo 14.',
    'mecanismo': 'El ancho de 10 % y el 99 % de los niveles en la banda se eligieron con una sola fecha, la del lunes 2022-05-23 (H007 para el ancho, con otra regla y otro precio; H026 para el 99 %: 5,30 contra 5,16 con 95 % y 4,69 con 80 % en H024), y en H030 la fecha movió el puntaje de la banda de 10 % de 3,49 a 5,29 (promedio de 4,61 en las seis). '
                 'A y pérdida máxima ya se miraron con seis fechas en H022 y Δ con diez en H020; el ancho de la banda y la parte de los niveles en ella no. '
                 'La parte de los niveles que va en la banda y el ancho se cruzan: con 99 % de los 250 niveles en la banda caen unos 3,1, 2,5 y 2,1 niveles por cada 0,1 % del precio con bandas de 8, 10 y 12 %, y con 90 % quedan 25 niveles repartidos parejos en el resto del rango contra 2 o 3 con 99 %. '
                 'No se sabe si el óptimo de 10 % y 99 % se sostiene en las otras cinco fechas, o si una banda más ancha o menos concentrada reduce el efecto de la fecha; la prueba mide eso. Es un camino de precios y las seis fechas son del mismo año.',
    'comprobacion': 'La combinación de banda de 10 % con 99 % en cada fecha es la referencia p10 de H030 otra vez (4,71, 4,72, 5,29, 3,49, 4,69 y 4,78 con 30 semillas; promedio de 4,61, mínimo de 3,49) y tiene que dar parecido con 10 semillas. Cuenta como mejora una combinación con puntaje sobre 6,232 y 12 compras al año o más, aunque aquí no es el objetivo. '
                    'Mirar el promedio por ancho de banda (8, 10 y 12 %) y por parte en la banda (90, 95 y 99 %) sobre las seis fechas, el mínimo entre fechas de cada combinación y las corridas quemadas. '
                    'Si 10 % con 99 % queda sobre las demás en el promedio de las seis fechas, la referencia de GOOGL se confirma; si alguna otra tiene más promedio y un mínimo más alto, esa pasa a ser la referencia.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 3,5 USD', 'inicial': 3.5, 'rango': (3.5, 3.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 70 USD', 'inicial': 70.0, 'rango': (70.0, 70.0)},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'Ancho de la banda, parte de los niveles en ella y fecha de partida: "b10_w95@2022-05-23" es banda de 10 % bajo el precio con 95 % de los niveles en ella y el resto parejo, sin poner niveles hasta el lunes 2022-05-23. '
                       'Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['b08_w90@2022-05-09', 'b08_w90@2022-05-16', 'b08_w90@2022-05-23', 'b08_w90@2022-05-30', 'b08_w90@2022-06-06', 'b08_w90@2022-06-13', 'b08_w95@2022-05-09', 'b08_w95@2022-05-16', 'b08_w95@2022-05-23', 'b08_w95@2022-05-30', 'b08_w95@2022-06-06', 'b08_w95@2022-06-13', 'b08_w99@2022-05-09', 'b08_w99@2022-05-16', 'b08_w99@2022-05-23', 'b08_w99@2022-05-30', 'b08_w99@2022-06-06', 'b08_w99@2022-06-13', 'b10_w90@2022-05-09', 'b10_w90@2022-05-16', 'b10_w90@2022-05-23', 'b10_w90@2022-05-30', 'b10_w90@2022-06-06', 'b10_w90@2022-06-13', 'b10_w95@2022-05-09', 'b10_w95@2022-05-16', 'b10_w95@2022-05-23', 'b10_w95@2022-05-30', 'b10_w95@2022-06-06', 'b10_w95@2022-06-13', 'b10_w99@2022-05-09', 'b10_w99@2022-05-16', 'b10_w99@2022-05-23', 'b10_w99@2022-05-30', 'b10_w99@2022-06-06', 'b10_w99@2022-06-13', 'b12_w90@2022-05-09', 'b12_w90@2022-05-16', 'b12_w90@2022-05-23', 'b12_w90@2022-05-30', 'b12_w90@2022-06-06', 'b12_w90@2022-06-13', 'b12_w95@2022-05-09', 'b12_w95@2022-05-16', 'b12_w95@2022-05-23', 'b12_w95@2022-05-30', 'b12_w95@2022-06-06', 'b12_w95@2022-06-13', 'b12_w99@2022-05-09', 'b12_w99@2022-05-16', 'b12_w99@2022-05-23', 'b12_w99@2022-05-30', 'b12_w99@2022-06-06', 'b12_w99@2022-06-13']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    regla, fecha = p.d.split('@')
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return None
    ancho_txt, peso_txt = regla.split('_')
    ancho = int(ancho_txt[1:]) / 100
    peso = int(peso_txt[1:]) / 100
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles)
