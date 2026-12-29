HIPOTESIS = {
    'id': 'H034',
    'activo': 'NVDA',
    'compara_con': 'H032',
    'cambio': 'La pérdida máxima baja a 40 o 30 USD también cuando el RSI de 14 horas (rsi_14 de X3) está bajo 25, 30, 35 o 40, además de la zona de 30 % de arriba del rango visto de siempre (8 combinaciones con RSI y una sin, la de H032, 9 en total). '
              'Lo demás es la ganadora de H032: 80 % de los niveles en la banda de 6 % bajo el precio y el resto parejo, A en 6 USD, factor_B en 0,7, pérdida máxima de 65 USD fuera de la zona y 40 USD dentro, espera de 35 %, Δ de 2 días, 250 niveles y nivel de riesgo 14. Cada combinación corre 60 semillas (540 corridas).',
    'mecanismo': 'En NVDA la pérdida máxima es lo que más ha movido el puntaje y las dos señales que se probaron para ella (posición en el rango visto y máximo de las últimas 50 velas) miran el precio contra un máximo; el RSI de 14 horas mide otra cosa, qué tan fuerte fue la caída reciente. '
                 'En las 12.577 velas de NVDA, el RSI queda bajo 30 el 6 % de las horas y bajo 40 el 21 %, y el retorno medio de las 14 velas siguientes (unos dos días de sesión) es +1,05 % con RSI bajo 30 (715 velas), +0,21 % entre 30 y 40, +0,18 % entre 40 y 50 y de +0,09 a +0,31 % sobre 50: las horas muy bajas fueron seguidas de más rebote, pero las velas vecinas se parecen entre sí y es un solo camino de precios, así que no se sabe si es una señal o una racha. '
                 'Con la pérdida máxima baja el tope de OA sube (floor(0,99 x cuenta / pérdida máxima): con 3.000 USD son 74 OA con 40 USD y 99 con 30 USD contra 45 con 65 USD) y cada OA cierra antes si cae; la idea es tomar más OA justo después de una caída fuerte, cuando el rebote es mayor, y no cuando el precio solo está lejos del máximo. '
                 'No se sabe si el RSI aporta algo sobre la zona de arriba: con el precio en el 30 % de arriba el RSI queda bajo 40 el 18 % de las horas y fuera de ella el 29 %, o sea que las dos señales se cruzan poco.',
    'comprobacion': 'La combinación sin RSI es la ganadora de H032 otra vez (3,324; el promedio de sus 60 semillas fue 3,342) y tiene que dar parecido con 60 semillas. Cuenta como mejora una combinación con puntaje sobre 3,324 y 12 compras al año o más. '
                    'Mirar el promedio por umbral de RSI (25, 30, 35 y 40) y por pérdida máxima con RSI bajo (40 y 30 USD) contra la combinación sin RSI, el valor final, la peor caída (pesa la mitad en el puntaje), el máximo de OA y las compras. '
                    'Si la ganadora queda en un borde (25 o 40 en el umbral, 30 USD) la siguiente lo pasa; si gana la combinación sin RSI, el RSI de 14 horas queda descartado para la pérdida máxima de NVDA.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD; baja a 40 USD en la zona de 30 % de arriba del rango visto, y baja a 40 o 30 USD '
                                'si el RSI de 14 horas está bajo el umbral (se toma la menor)',
                        'inicial': 65.0, 'rango': (30.0, 65.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'RSI y pérdida máxima con RSI bajo: "r30_p40" es pérdida máxima de 40 USD si el RSI de 14 horas está bajo 30; "sin" no usa el RSI. '
                       'Espera de 35 % antes de poner niveles; niveles al azar con el 80 % en la banda del 6 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 60, 'opciones': ['sin', 'r25_p40', 'r30_p40', 'r35_p40', 'r40_p40', 'r25_p30', 'r30_p30', 'r35_p30', 'r40_p30']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO = 0.8
ANCHO = 0.06
ZONA = 0.30
PM_ZONA = 40.0
ESPERA = 0.35


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def _rsi(e):
    """RSI de 14 horas de la vela anterior; None si X3 aún no lo trae."""
    v = e.mercado.get('rsi_14') if e.mercado else None
    if v is None or v != v:
        return None
    return float(v)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    pm = PM_ZONA if (pos is not None and pos >= 1.0 - ZONA) else p.perdida_max
    if p.d != 'sin':
        umbral_txt, pm_txt = p.d.split('_')
        rsi = _rsi(e)
        if rsi is not None and rsi < int(umbral_txt[1:]):
            pm = min(pm, float(pm_txt[1:]))
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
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
