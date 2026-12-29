HIPOTESIS = {
    'id': 'H031',
    'activo': 'NVDA',
    'compara_con': 'H030',
    'cambio': 'Se sigue la cresta que dejó H028 entre la zona de arriba y la pérdida máxima de dentro (zona de 25, 30 o 40 % del rango visto con 40 o 45 USD dentro) y se prueba sin espera (0 %), que no se había probado con esta combinación, contra la de 35 % (12 combinaciones). '
              'Lo demás es la ganadora de H029: banda de 6 % con el 80 % de los niveles al azar y el resto parejo, A en 6 USD, factor_B en 0,7, pérdida máxima de 65 USD fuera de la zona, Δ de 2 días, 250 niveles y nivel de riesgo 14. Cada combinación corre 45 semillas (540 corridas).',
    'mecanismo': 'En H028 la pérdida máxima de dentro de 35, 45 y 55 USD con zona de 30 % y espera de 35 % dio 2,49, 3,26 y 2,74, y la zona de 20, 30 y 40 % dio 2,79, 3,26 y 3,17 con 45 USD, 2,64, 2,49 y 2,23 con 35 USD y 2,40, 2,74 y 2,77 con 55 USD: '
                 'la mejor zona sube con la pérdida máxima de dentro. Con 40 USD, entre 35 y 45, no se ha probado ni él ni la zona de 25 %, y puede que el máximo esté entre los dos. '
                 'La espera de 25, 35 y 45 % parte con 4 días de diferencia (la de 35 % el 2022-01-24, con la primera compra el 2022-04-11) y la de 55 % salta a abril de 2022 sin compras hasta 2023; la espera de 0 a 25 % no se ha probado con esta combinación (en una corrida de prueba la de 15 % dio el mismo resultado que la de 35 %, o sea que parte el mismo día), '
                 'y sin espera los niveles parten desde la primera actualización de los datos. El 2022 da -393 USD de promedio con espera de 35 %. No se sabe si partir antes baja ese 2022 o si lo que sirve es partir después de la primera caída; es un camino de precios.',
    'comprobacion': 'La combinación de zona de 30 %, 45 USD dentro y espera de 35 % es la ganadora de H029 otra vez (3,261; 35.399 USD, peor caída de 47,9 %; el promedio de sus 24 semillas fue 3,286) y tiene que dar parecido con 45 semillas. Cuenta como mejora una combinación con puntaje sobre 3,261 y 12 compras al año o más. '
                    'Mirar el promedio por zona (25, 30 y 40 %), por pérdida máxima de dentro (40 y 45 USD) y por espera (0 y 35 %), el resultado de 2022, la peor caída (pesa la mitad en el puntaje), el máximo de OA y las corridas quemadas. '
                    'Si la ganadora queda en un borde (zona de 25 o 40 %, 40 USD, espera de 0 %) la siguiente lo pasa; si 35 % sigue arriba de 0 %, esperar a la primera caída queda como regla.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD fuera de la zona de arriba; dentro vale 40 o 45 USD (va en la etiqueta d)',
                        'inicial': 65.0, 'rango': (40.0, 65.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Zona de arriba, pérdida máxima de dentro y espera: "r30_p45_e35" es el 30 % de arriba del rango visto con 45 USD dentro y espera de 35 % antes de poner niveles; "e00" no espera. '
                       'Niveles al azar con el 80 % en la banda del 6 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 45, 'opciones': ['r25_p40_e00', 'r25_p40_e35', 'r25_p45_e00', 'r25_p45_e35', 'r30_p40_e00', 'r30_p40_e35', 'r30_p45_e00', 'r30_p45_e35', 'r40_p40_e00', 'r40_p40_e35', 'r40_p45_e00', 'r40_p45_e35']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO = 0.8
ANCHO = 0.06


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    zona_txt, pm_txt, espera_txt = p.d.split('_')
    zona = int(zona_txt[1:]) / 100
    pm_zona = float(pm_txt[1:])
    espera = int(espera_txt[1:]) / 100
    pos = _posicion(e)
    pm = pm_zona if (pos is not None and pos >= 1.0 - zona) else p.perdida_max
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < espera):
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
