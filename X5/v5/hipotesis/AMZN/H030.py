import pandas as pd

HIPOTESIS = {
    'id': 'H030',
    'activo': 'AMZN',
    'compara_con': 'H028',
    'cambio': 'Se prueba la banda de 6 y 7 % en seis fechas de partida, del 2022-02-07 al 2023-03-06, en vez de la espera de 100 % (que parte el 2022-12-20), con 45 semillas por combinación (12 combinaciones, 540 corridas). '
              'Lo demás es la ganadora de H028: 99,5 % de los niveles en la banda y el resto parejo, 250 niveles al azar, A en 15 USD, factor_B en 0,1, pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto y 74 USD dentro, Δ de 3 días y nivel de riesgo 14.',
    'mecanismo': 'La espera de 100 % de AMZN (el rango visto llega al 100 % del precio el 2022-12-19 con el precio en 85,3 USD y los niveles parten el 2022-12-20) se eligió viendo el 2022: el cierre cayó de 168,2 USD el 2022-01-03 a 165, 107, 114 y 83 USD al cierre de cada trimestre de 2022, y no se ha probado otra fecha con la combinación actual (en H017 a H019 las esperas de 35, 70 y 100 % dieron 3,95, 4,35 y 5,09 con combinaciones anteriores, o sea que subía hasta la última). '
                 'En GOOGL (H030) una regla que ganaba con la partida elegida perdió en cuatro de seis fechas y quemó cuentas, y en TSLA (H032) el puntaje de 12 solo se sostuvo con partidas desde noviembre de 2022 y quedó en -0,7 a 1,7 con las de antes. '
                 'Con Δ de 3 días la fecha de partida también fija en qué días caen las regeneraciones de niveles, como en MSFT (H030). '
                 'Aquí se mide cuánto cambia el puntaje de AMZN con la fecha (seis fechas con la misma banda) y si la banda de 6 % sobre la de 7 % se mantiene; no se busca una fecha mejor. Es un camino de precios y las fechas son del mismo periodo.',
    'comprobacion': 'La combinación de banda de 6 % con partida del 2022-12-20 es la ganadora de H028 otra vez (9,829; 47.045 USD, peor caída de 54,2 %; el promedio de sus 45 semillas fue 9,907) y tiene que dar parecido con 45 semillas. Cuenta como mejora una combinación con puntaje sobre 9,829 y 12 compras al año o más, aunque aquí no es el objetivo. '
                    'Mirar el promedio por fecha (con la banda de 6 %) y el mínimo: si las seis quedan cerca de 10, la fecha no importa; si bajan mucho en las de antes de diciembre de 2022, el 10 es de la fecha. Mirar también el promedio por banda (6 y 7 %) en cada fecha, las corridas quemadas, la peor caída (pesa la mitad en el puntaje) y el resultado de 2022.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 15 USD', 'inicial': 15.0, 'rango': (15.0, 15.0)},
        'factor_b': {'regla': 'Siempre 0,1', 'inicial': 0.1, 'rango': (0.1, 0.1)},
        'perdida_max': {'regla': 'Pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto; dentro vale 74 USD',
                        'inicial': 85.0, 'rango': (74.0, 85.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Banda y fecha de partida: "p07@2022-12-20" es banda de 7 % bajo el precio, sin poner niveles hasta el 2022-12-20. '
                       'El 99,5 % de los niveles va en la banda y el resto parejo, al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 45, 'opciones': ['p06@2022-02-07', 'p06@2022-05-09', 'p06@2022-08-01', 'p06@2022-10-31', 'p06@2022-12-20', 'p06@2023-03-06', 'p07@2022-02-07', 'p07@2022-05-09', 'p07@2022-08-01', 'p07@2022-10-31', 'p07@2022-12-20', 'p07@2023-03-06']},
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
