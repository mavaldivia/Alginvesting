FECHAS = ['2026-11-17', '2026-11-18', '2026-11-19', '2026-11-20', '2026-11-23', '2026-11-24', '2026-11-25', '2026-11-26', '2026-11-27']
# H = Δ en horas, W = ancho de la banda en milésimas del precio, A = A en milésimas del precio.
OPCIONES_D = [f'H{horas}_W{ancho}_A{pct}@{fecha}'
              for horas in (72, 84, 96, 108, 120) for ancho in (20, 25, 30, 35, 40) for pct in (13, 14, 15, 16, 17) for fecha in FECHAS]

HIPOTESIS = {
    'id': 'H044',
    'activo': 'ANT',
    'compara_con': 'H043',
    'cambio': 'Se afinan en pasos finos los tres números que en H043 se movían de a saltos grandes alrededor de la ganadora: Δ fijo en horas (72, 84, 96, 108 y 120, o sea de 3 a 5 días), ancho de la banda bajo el precio de 2,0, 2,5, 3,0, 3,5 y 4,0 % y A como 1,3, 1,4, 1,5, 1,6 o 1,7 % del precio (con piso de 1,5 USD), en nueve fechas de partida (del 11-17 al 11-27, con las del 11-26 y 11-27 nuevas) y con N de 235 o 250: 1.125 combinaciones de d por 2 de N, 2.250 corridas. La ganadora de H043 (Δ de 96 horas, banda de 3,0 %, A de 1,4 %, partida del 11-24 y N de 250) está dentro de la grilla como control. Lo demás es H043: 95 % de los niveles en la banda y el resto parejo, pérdida máxima base de 2.400 USD (la mitad con el precio en el 50 % de arriba del rango visto), factor_B en 1, nivel de riesgo 14 y niveles en grilla pareja, sin azar. Los datos llegan al 2026-12-29, igual que en H043.',
    'mecanismo': 'En ANT H043 dio 1,394 con la ganadora de H042 (4.824 USD, caída de 0,5 %) y las hipótesis desde H039 solo mueven el puntaje en milésimas: lo que queda es un solo camino de 6 semanas y valores que saltan de 4.800 a 3.100 USD según el día de partida, Δ o A. Antes de formular se midió la vecindad de la ganadora una variable a la vez (N de 250 y de 235; valor final y entre paréntesis la peor caída): Δ de 72, 84, 108 y 120 horas 3.117 (0,9 %), 4.824 (0,5 %), 3.082 (0,9 %) y 3.082 (0,9 %); ancho de 2,0, 2,5, 3,5 y 4,0 % 3.089, 4.731, 4.577 y 4.387 (0,5 %); A de 1,3, 1,5, 1,6 y 1,7 % 3.101, 4.745, 4.649 y 4.552 (0,5 %); partida del 11-26 y del 11-27 3.083 (1,0 %). Con N de 235 el valor baja unos 100 USD en las celdas buenas. O sea que hay una meseta de 4.400 a 4.800 USD y un precipicio a unos 3.100 USD pegado a ella en Δ, ancho, A y partida, y la ganadora de H043 está al borde de varios: la grilla de H043 la tenía rodeada por saltos de 1 día, de 1 % de banda y de 0,2 % de A, y no se sabe si el precipicio está justo al lado o más lejos. La pérdida máxima base de 2.400 a 2.950 USD no cambia nada (en cinco combinaciones de d, con 2.400, 2.600, 2.800 y 2.950 USD dan el mismo valor final y la misma caída), porque el tope de OA es el piso de 0,99 por la cuenta dividida por la pérdida máxima y no cambia de entero en ese tramo. Esta hipótesis mapea el precipicio con pasos de 12 horas, de 0,5 % de banda y de 0,1 % de A.',
    'comprobacion': 'El control es la ganadora de H043 dentro de la grilla (H96_W30_A14 en la partida del 11-24 y N de 250: 4.824 USD, puntaje 1,394 con los mismos datos). Cuenta como mejora una combinación con puntaje sobre 1,394 y 12 compras al año o más. Como el criterio premia la mejor combinación y el camino es uno solo, mirar el mapa y no solo la ganadora: cuántas de las 2.250 corridas quedan en la meseta (sobre 4.400 USD) y cuántas en el precipicio (bajo 3.200 USD), por Δ, por ancho, por A y por partida, y si la meseta es contigua alrededor de la ganadora. Si la ganadora cambia dentro de la meseta (4.8 a 4.9 mil USD) es ruido de un solo camino, como en H040 a H042; si la meseta es angosta, el óptimo de ANT es frágil y no se puede distinguir de la suerte de un camino de 6 semanas, y la siguiente hipótesis tiene que cambiar de familia (ni Δ ni ancho ni A) o declarar ANT agotado hasta que haya más días de datos.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'De 235 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [235, 250]},
        'a': {'regla': 'A es el mayor entre 1,5 USD y un porcentaje del precio (de 1,3 a 1,7 %), recalculado en cada regeneración', 'inicial': 1.5, 'rango': (1.5, 6.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad (1.200 USD)',
                        'inicial': 2400.0, 'rango': (1200.0, 2400.0)},
        'delta_h': {'regla': 'Δ fijo de 72 a 120 horas (3 a 5 días), según d (la primera usa 72 horas)', 'inicial': 72.0, 'rango': (72.0, 120.0)},
        'd': {'regla': '"H96_W30_A14@2026-11-24" es Δ fijo de 96 horas (4 días), banda de 3,0 % bajo el precio con el 95 % de los niveles (el resto parejo), A de 1,4 % del precio (el mayor entre eso y 1,5 USD) recalculado en cada regeneración, y sin niveles hasta el 2026-11-24. Grilla pareja, sin azar',
              'azar': False, 'semilla': None, 'opciones': OPCIONES_D},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = 0.50
PESO = 0.95
RATIO_PM = 2


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    cuerpo, fecha = p.d.split('@')
    horas, ancho, pct = cuerpo.split('_')
    ancho = int(ancho[1:]) / 1000.0
    a = max(p.a, int(pct[1:]) / 1000.0 * e.precio)
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en el 50 % de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - UMBRAL:
        pm = p.perdida_max / RATIO_PM
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(a=a, perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles, a=a, perdida_max=pm,
                  delta_h=float(horas[1:]))
