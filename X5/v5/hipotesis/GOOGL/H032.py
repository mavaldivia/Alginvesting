import pandas as pd

HIPOTESIS = {
    'id': 'H032',
    'activo': 'GOOGL',
    'compara_con': 'H031',
    'cambio': 'Se afina el ancho de la banda (9, 10 u 11 % bajo el precio) y la parte de los niveles que va en ella (99 o 99,8 %) en las seis fechas de partida de H030 y H031 (los lunes del 2022-05-09 al 2022-06-13), con 15 semillas por combinación (36 combinaciones, 540 corridas). '
              'Lo demás es la referencia robusta de H030 y H031: banda fija sin regla de distancia, 250 niveles al azar, A en 3,5 USD, pérdida máxima fija de 70 USD, Δ de 7 días, factor_B en 1 y nivel de riesgo 14.',
    'mecanismo': 'En H031 la banda de 10 % con 99 % de los niveles quedó como lo mejor sobre las seis fechas (4,65 de promedio, mínimo de 3,74) contra 8 y 12 % (3,63 y 4,11 con 99 %), y con 10 % la parte en la banda subió de 90 a 95 a 99 % (4,42, 4,55 y 4,65). '
                 'Quedan dos huecos de esa prueba: el ancho entre 8 y 12 % (9 y 11 %), porque 10 % pudo caer en una cresta angosta como las que se vieron con A en otros activos, y la parte sobre 99 % (99,8 %, que deja 0,5 niveles de 250 en la parte pareja), porque la parte subía con cada paso. '
                 'Con 99 % de los 250 niveles en la banda caen unos 2,5 niveles por cada 0,1 % del precio con 10 %, 2,8 con 9 % y 2,3 con 11 %. '
                 'No se sabe si 10 % es un máximo adentro de 9 y 11 % ni si 99,8 % sigue subiendo; la prueba mide eso, no busca una fecha mejor. Es un camino de precios y las seis fechas son del mismo año.',
    'comprobacion': 'La combinación de banda de 10 % con 99 % en cada fecha es la referencia p10 de H030 y H031 otra vez (4,61 y 4,65 de promedio entre fechas; mínimo de 3,49 y 3,74) y tiene que dar parecido con 15 semillas. Cuenta como mejora una combinación con puntaje sobre 6,232 y 12 compras al año o más, aunque aquí no es el objetivo. '
                    'Mirar el promedio por ancho (9, 10 y 11 %) y por parte en la banda (99 y 99,8 %) sobre las seis fechas, el mínimo entre fechas de cada combinación y las corridas quemadas. '
                    'Si 10 % queda sobre 9 y 11 % en el promedio y 99,8 % no sube sobre 99 %, la referencia de GOOGL queda cerrada por los dos lados; si 99,8 % sube, el siguiente paso es 99,9 o 100 % con una parte pareja mínima, y si 9 u 11 % suben, el óptimo no era 10 %.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 3,5 USD', 'inicial': 3.5, 'rango': (3.5, 3.5)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima fija de 70 USD', 'inicial': 70.0, 'rango': (70.0, 70.0)},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'Ancho de la banda, parte de los niveles en ella y fecha de partida: "b09_w998@2022-05-23" es banda de 9 % bajo el precio con 99,8 % de los niveles en ella y el resto parejo, sin poner niveles hasta el lunes 2022-05-23. '
                       'Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 15, 'opciones': ['b09_w99@2022-05-09', 'b09_w99@2022-05-16', 'b09_w99@2022-05-23', 'b09_w99@2022-05-30', 'b09_w99@2022-06-06', 'b09_w99@2022-06-13', 'b09_w998@2022-05-09', 'b09_w998@2022-05-16', 'b09_w998@2022-05-23', 'b09_w998@2022-05-30', 'b09_w998@2022-06-06', 'b09_w998@2022-06-13', 'b10_w99@2022-05-09', 'b10_w99@2022-05-16', 'b10_w99@2022-05-23', 'b10_w99@2022-05-30', 'b10_w99@2022-06-06', 'b10_w99@2022-06-13', 'b10_w998@2022-05-09', 'b10_w998@2022-05-16', 'b10_w998@2022-05-23', 'b10_w998@2022-05-30', 'b10_w998@2022-06-06', 'b10_w998@2022-06-13', 'b11_w99@2022-05-09', 'b11_w99@2022-05-16', 'b11_w99@2022-05-23', 'b11_w99@2022-05-30', 'b11_w99@2022-06-06', 'b11_w99@2022-06-13', 'b11_w998@2022-05-09', 'b11_w998@2022-05-16', 'b11_w998@2022-05-23', 'b11_w998@2022-05-30', 'b11_w998@2022-06-06', 'b11_w998@2022-06-13']},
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
    peso = int(peso_txt[1:]) / 10 ** (len(peso_txt) - 1)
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
