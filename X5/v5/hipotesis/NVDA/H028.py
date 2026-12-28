HIPOTESIS = {
    'id': 'H028',
    'activo': 'NVDA',
    'compara_con': 'H027',
    'cambio': 'Se mueve la pérdida máxima de dentro de la zona de arriba, que no se había tocado desde H019 (45 USD): dentro vale 35, 45 o 55 USD, con la zona de arriba de 20, 30 o 40 % del rango visto y la '
              'espera de 35 o 55 % antes de poner niveles (18 combinaciones), más dos controles con 65 USD dentro, que es lo mismo que no tener zona (uno por cada espera). '
              'Lo demás es la ganadora de H027: banda de 6 % con el 80 % de los niveles, Δ de 2 días, A en 6 USD, factor_B en 0,7, pérdida máxima de 65 USD fuera de la zona, nivel de riesgo 14 y '
              '250 niveles al azar con el otro 20 % parejo. Cada combinación corre 30 semillas (600 corridas).',
    'mecanismo': 'Desde que parten los niveles (2022-01-24 con espera de 35 %), el precio de NVDA está en el 30 % de arriba de su rango visto el 71,9 % de las horas (80 % en 2023, 99 % en 2024, 91 % en 2025 y '
                 '84 % en 2026): la pérdida máxima de dentro de la zona es la que vale casi todo el tiempo y la de fuera (65 USD) solo el resto. Con la zona de 20 y de 40 % esa parte es de 64,6 y 76,2 % de las horas. '
                 'En H019, con 80 USD fuera de la zona, la pérdida máxima de dentro de 40, 45 y 50 USD dio 2,82, 2,90 y 2,84 y el óptimo de la zona quedó en 30 % o poco más, entre 20 y 50 %; desde entonces cambiaron A, factor_B, la forma '
                 'de los niveles y la espera, y el 45 USD no se ha vuelto a mover (el 45 USD de la zona de 30 % salió de H018 y H019). Lo que no se sabe es si el óptimo de 45 USD sigue valiendo con la banda de 6 %, ni cuánto de '
                 'la diferencia viene del tope de OA (floor(0,99 x cuenta / pérdida máxima), que sube cuando la pérdida máxima baja) y cuánto de la distancia a la que cierra cada OA. Con la espera: 25, 35 y '
                 '45 % parten el 2022-01-20, 01-24 y 01-24 porque el rango visto (con el mínimo y el máximo de las velas) pasa de 25 a 45 % en cuatro días, y 55 % parte el 2022-04-22, con el precio en 19,88 USD contra 22,55 USD; por eso se prueba 35 contra 55 '
                 'y no valores intermedios. Es un camino de precios de casi 5 años y la mejor de H027 es el máximo local en los demás ejes.',
    'comprobacion': 'La combinación de zona de 30 %, 45 USD dentro y espera de 35 % es la ganadora de H027 (3,227; 35.100 USD, peor caída de 49,3 %; el promedio de sus semillas fue 3,266 con 12): tiene '
                    'que dar parecido con 30 semillas. Los controles con 65 USD dentro dicen cuánto vale la zona: si dan lo mismo o más que las de 45 USD, la regla de zona ya no ayuda con la banda de 6 %. Cuenta como mejora una '
                    'combinación con puntaje sobre 3,227 y 12 compras al año o más. Mirar el promedio por pérdida máxima de dentro (35, 45, 55 y 65 USD), por zona y por espera, la peor caída (pesa la mitad en el puntaje), el '
                    'máximo de OA, las compras y las corridas quemadas. Si la ganadora queda en un borde (35 o 55 USD dentro, zona de 20 o 40 %) la siguiente lo pasa; con la espera de 55 % arriba habría que mirar el resultado del 2022, porque '
                    'esa espera deja fuera de enero a abril de ese año.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD fuera de la zona de arriba del rango visto; dentro vale 35, 45, 55 o 65 USD (va en la etiqueta d)',
                        'inicial': 65.0, 'rango': (35.0, 65.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Zona, pérdida máxima de dentro y espera: "z30_p45_e35" es la zona del 30 % de arriba del rango visto, 45 USD dentro de ella y espera de 35 % antes de poner niveles. '
                       'Los niveles son el 80 % en el 6 % de abajo del precio y el 20 % parejo, al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 30, 'opciones': ['z20_p35_e35', 'z20_p35_e55', 'z30_p35_e35', 'z30_p35_e55', 'z40_p35_e35', 'z40_p35_e55', 'z20_p45_e35', 'z20_p45_e55', 'z30_p45_e35', 'z30_p45_e55', 'z40_p45_e35', 'z40_p45_e55', 'z20_p55_e35', 'z20_p55_e55', 'z30_p55_e35', 'z30_p55_e55', 'z40_p55_e35', 'z40_p55_e55', 'z30_p65_e35', 'z30_p65_e55']},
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
    pm = p.perdida_max
    # El precio está en la parte de arriba del rango visto (posición desde 1 - zona).
    if pos is not None and pos >= 1.0 - zona:
        pm = pm_zona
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
