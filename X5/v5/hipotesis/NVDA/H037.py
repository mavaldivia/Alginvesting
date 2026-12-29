import pandas as pd

HIPOTESIS = {
    'id': 'H037',
    'activo': 'NVDA',
    'compara_con': 'H034',
    'cambio': 'A y la pérdida máxima dejan de ser fijas en USD y pasan a ser un porcentaje del precio de la hora de actualización: A en 8, 12 o 16 % del precio y la pérdida máxima de fuera de la zona en 0,8 o 1,2 veces el precio (la de dentro de la zona vale 0,615 de la de fuera), con las partidas de H036 (2022-01-24, 2023-09-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 36 combinaciones con 15 semillas (540 corridas). '
              'Lo demás es la ganadora de H034: 80 % de los niveles en la banda de 6 % bajo el precio y el resto parejo, 250 niveles al azar, factor_B en 0,7, zona de 30 % de arriba del rango visto, espera de 35 %, Δ de 2 días y nivel de riesgo 14.',
    'mecanismo': 'En H036 con A en 6 USD y la pérdida máxima de 65, 100 o 150 USD la cuenta se destruyó con las partidas desde el 2024-07-01 (precio de 121,5 a 156,5 USD) y no con las de 2022 y principios del 2024 (precio de 22,9 y 49,0 USD). '
                 'A de 6 USD es 26 % del precio el 2022-01-24, 12 % el 2024-01-02 y 4 % el 2024-07-01 y 2025-07-01; la pérdida máxima de 65 USD es 2,8 veces el precio el 2022-01-24 (nunca se alcanza) y 0,5 veces el 2024-07-01. '
                 'Con A en 12 % y pérdida máxima de 1,2 veces el precio, esas dos relaciones quedan iguales a las de la partida de 2024-01-02 (precio de 49 USD) en todas las partidas, que es la de H036 que no se destruyó. '
                 'La pérdida máxima fija además el tope de OA, floor(0,99 x cuenta / pérdida máxima): con 3.000 USD son 22 OA con precio de 121,5 y 1,2 veces, y 15 con precio de 156,5; con precio de 22,9 la pérdida máxima baja a 40 USD, el piso de la ficha (74 OA). '
                 'No se sabe si el efecto de la partida tardía es de A, de la pérdida máxima o de otra cosa (la banda de 6 % mide 7 USD con precio de 121,5); la prueba mide A y pérdida máxima en porcentaje por separado en seis partidas. Es un camino de precios.',
    'comprobacion': 'No hay control con USD fijos adentro: la referencia son los promedios de H036 con 65 USD (1,77 con la partida del 2022-01-24, 1,26, 0,11, -0,53, -0,89 y -0,75 con las otras cinco) y el 3,343 de la combinación de siempre con la partida del 2022-01-24. Cuenta como mejora una combinación con puntaje sobre 3,324 y 12 compras al año o más. '
                    'Mirar el promedio por partida y por A (8, 12 y 16 %) y por pérdida máxima (0,8 y 1,2 veces el precio), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final y la peor caída. '
                    'Si alguna celda deja las cinco partidas posteriores al 2022 sobre 1 de promedio, A y pérdida máxima en porcentaje son lo que había que hacer para NVDA; si todas se hunden con las partidas del 2024 y 2025, el problema es otro parámetro (banda, Δ, número de niveles).',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A en 8, 12 o 16 % del precio de la hora de actualización (etiqueta "a08", "a12" o "a16")', 'inicial': 6.0, 'rango': (0.6, 40.0)},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 0,8 o 1,2 veces el precio de la hora (etiqueta "p08" o "p12"), nunca bajo 40 USD; dentro de la zona de 30 % de arriba del rango visto vale 0,615 de ese valor, nunca bajo 40 USD',
                        'inicial': 65.0, 'rango': (40.0, 300.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'A, pérdida máxima y fecha de partida: "a12_p08@2024-07-01" es A en 12 % del precio y pérdida máxima de 0,8 veces el precio, sin poner niveles hasta el 2024-07-01, además de la espera de 35 % del rango visto. '
                       'Niveles al azar con el 80 % en la banda del 6 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 15, 'opciones': ['a08_p08@2022-01-24', 'a08_p08@2023-09-01', 'a08_p08@2024-01-02', 'a08_p08@2024-07-01', 'a08_p08@2025-01-02', 'a08_p08@2025-07-01', 'a08_p12@2022-01-24', 'a08_p12@2023-09-01', 'a08_p12@2024-01-02', 'a08_p12@2024-07-01', 'a08_p12@2025-01-02', 'a08_p12@2025-07-01', 'a12_p08@2022-01-24', 'a12_p08@2023-09-01', 'a12_p08@2024-01-02', 'a12_p08@2024-07-01', 'a12_p08@2025-01-02', 'a12_p08@2025-07-01', 'a12_p12@2022-01-24', 'a12_p12@2023-09-01', 'a12_p12@2024-01-02', 'a12_p12@2024-07-01', 'a12_p12@2025-01-02', 'a12_p12@2025-07-01', 'a16_p08@2022-01-24', 'a16_p08@2023-09-01', 'a16_p08@2024-01-02', 'a16_p08@2024-07-01', 'a16_p08@2025-01-02', 'a16_p08@2025-07-01', 'a16_p12@2022-01-24', 'a16_p12@2023-09-01', 'a16_p12@2024-01-02', 'a16_p12@2024-07-01', 'a16_p12@2025-01-02', 'a16_p12@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO = 0.8
ANCHO = 0.06
ZONA = 0.30
PM_ZONA_REL = 40.0 / 65.0
PM_MIN = 40.0
ESPERA = 0.35


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    reglas, fecha = p.d.split('@')
    a_txt, pm_txt = reglas.split('_')
    a = int(a_txt[1:]) / 100 * e.precio
    pm = max(PM_MIN, int(pm_txt[1:]) / 10 * e.precio)
    pos = _posicion(e)
    if pos is not None and pos >= 1.0 - ZONA:
        pm = max(PM_MIN, pm * PM_ZONA_REL)
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando aunque el rango visto
    # baje del umbral porque el precio subió.
    if not e.actualiza or e.ts < pd.Timestamp(fecha) or (not e.niveles and ancho_rango < ESPERA):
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
    return Ajuste(niveles=niveles, a=a, perdida_max=pm)
