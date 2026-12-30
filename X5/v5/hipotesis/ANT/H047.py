FECHAS = ['2026-11-17', '2026-11-18', '2026-11-19', '2026-11-20', '2026-11-23', '2026-11-24', '2026-11-25', '2026-11-26', '2026-11-27']
# H = Δ en horas, W = ancho de la banda en milésimas del precio, A = A en milésimas del precio, F = parte de los niveles que va en la banda,
# en milésimas ('F995' es el 99,5 %, el resto parejo); 'S0_Q90' no corre la banda (el precio no llega a 90 % del rango visto).
PESOS = (950, 970, 990, 995, 998, 999)
OPCIONES_D = [f'H{horas}_W30_A{pct}_F{peso}_S0_Q90@{fecha}'
              for horas in (72, 96, 108) for pct in (14, 15) for peso in PESOS for fecha in FECHAS]

HIPOTESIS = {
    'id': 'H047',
    'activo': 'ANT',
    'compara_con': 'H046',
    'cambio': 'La parte de los niveles que va en la banda de 3,0 % bajo el precio, fija en 95 % desde H044, pasa a 95, 97, 99, 99,5, 99,8 o 99,9 % (el resto parejo en todo el rango), y la pérdida máxima base pasa de 900, 1.200, 1.500, 1.800, 2.100 o 2.400 USD a incluir también 3.000 USD, con el nivel de riesgo en 30 (antes 60). Ejemplo: con el precio en 107 USD y 250 niveles, el 95 % pone 237 en la banda de 103,8 a 107 USD y 13 parejos entre el mínimo y el máximo visto; con 99,9 % pone 249 en la banda y 1 parejo. Con 3.000 USD de cuenta el cupo de OA con nivel 30 es floor(1,55 × 3.000 / P): 1 con 2.400 o 3.000 USD, 2 con 1.800 o 2.100 USD, 3 con 1.500 y 5 con 900 USD, y dentro del 50 % de arriba del rango visto la pérdida máxima baja a la mitad. La grilla es la de H046 (Δ de 72, 96 o 108 horas, A de 1,4 o 1,5 %, 235 o 250 niveles, nueve fechas de partida): 3 × 2 × 6 × 9 × 7 × 2 = 4.536 corridas.',
    'mecanismo': 'En ANT la ganadora de H045 y H046 (1,394 y 1,393; 4.824 y 4.971 USD con caída de 0,5 y 1,5 %) vive en una meseta: con 32 días de datos hay un solo camino de precios y lo que mueve el puntaje es cuántas OA caben a la vez. Antes de formular se midió, con la partida del 2026-11-24, Δ de 96 horas, banda de 3,0 % y A de 1,4 %, la grilla de nivel de riesgo (14, 20, 30, 40, 50, 60, 70, 80 y 100) por pérdida máxima (600 a 2.400 USD) por parte en la banda (95, 97, 99 y 99,5 %): el mejor puntaje de cada nivel es 1,411 en los niveles de 14 a 50, 1,409 con 60, 1,408 con 70, 1,406 con 80 y 1,403 con 100, o sea que el nivel no mueve el máximo y cada punto de caída se paga con unos 155 USD de valor final (el peso de la caída del criterio es de 4,56 y el del valor de 0,88 por cada 3.000 USD). La parte en la banda sí sube el mejor puntaje: 1,399 con 95 %, 1,401 con 97 %, 1,409 con 99 % y 1,411 con 99,5 %, y con nivel 30 y 99,8 o 99,9 % llega a 1,416 (4.938 USD con 0,7 % de caída con 2.400 USD de pérdida máxima y 5.048 USD con 1,5 % con 1.500 USD). Los demás números son picos: ancho de 2,0, 2,5, 3,5 y 4,0 % da un mejor puntaje de 1,319, 1,386, 1,338 y 1,280 contra 1,416 con 3,0 %, y A de 1,3, 1,5, 1,6 y 1,7 % da 0,885, 1,391, 1,351 y 1,326 contra 1,416 con 1,4 %. Una segunda banda más abajo no sirve aquí: con nivel 60 y 95 % da 4.955, 4.929, 4.911 y 4.883 USD con 1, 2, 3 y 5 % del peso (contra 4.971 sin ella) y la profundidad no cambia nada, porque en 32 días el precio no llega a esos niveles. La hora de partida tampoco: con partidas cada hora entre el 2026-11-17 y el 11-30 hay 5 a 7 valores según Δ, y el máximo (5.019 USD con Δ de 96 horas) ya está en la fecha del 11-24. Es una grilla determinista y cada celda es un solo camino, así que una diferencia de 0,02 de puntaje (unos 70 USD) es parte de la meseta.',
    'comprobacion': 'El control es la ganadora de H045 (Δ de 96 horas, banda de 3,0 % con 95 % de los niveles, A de 1,4 %, 250 niveles, 2.400 USD de pérdida máxima, partida del 2026-11-24: 1,394, 4.824 USD, caída de 0,5 %), que con nivel 30 queda dentro de la grilla. Cuenta como mejora una combinación con puntaje sobre 1,394 y 12 compras al año o más; como la medida previa da 1,416 como máximo, la mejora esperada es de 0,02. Mirar el puntaje por parte en la banda (95 a 99,9 %) y por pérdida máxima, el valor final, la peor caída y las compras contra el control. Si la ganadora está en 99,9 % o en 3.000 USD de pérdida máxima, la siguiente pasa ese borde (99,9 % ya deja solo 1 nivel parejo, así que 100 % sería sin parte pareja y no se prueba); si queda en 99,5 a 99,8 % con 1.500 a 2.400 USD, el reparto de ANT está en su meseta y la próxima hipótesis cambia de palanca. Con ANT en un solo camino de 32 días, una diferencia de menos de 0,03 de puntaje entre combinaciones vecinas no se toma como real.',
    'nivel_riesgo': 30,
    'reglas': {
        'n': {'regla': 'De 235 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [235, 250]},
        'a': {'regla': 'A es el mayor entre 1,5 USD y un porcentaje del precio (de 1,3 a 1,7 %), recalculado en cada regeneración', 'inicial': 1.5, 'rango': (1.5, 6.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 900, 1.200, 1.500, 1.800, 2.100, 2.400 o 3.000 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad',
                        'inicial': 2400.0, 'rango': (150.0, 3000.0), 'opciones': [900.0, 1200.0, 1500.0, 1800.0, 2100.0, 2400.0, 3000.0]},
        'delta_h': {'regla': 'Δ fijo de 72 a 120 horas (3 a 5 días), según d (la primera usa 72 horas)', 'inicial': 72.0, 'rango': (72.0, 120.0)},
        'd': {'regla': ('"H96_W30_A14_F995_S0_Q90@2026-11-24" es Δ fijo de 96 horas (4 días), banda de 3,0 % bajo el precio con el 99,5 % de los niveles (el resto parejo), A de 1,4 % del precio (el mayor entre eso y 1,5 USD) recalculado en cada regeneración, '
                       'sin correr la banda ("S0_Q90", el precio no llega a 90 % del rango visto) y sin poner niveles hasta el 2026-11-24'),
              'azar': False, 'semilla': None, 'opciones': OPCIONES_D},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = 0.50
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
    horas, ancho, pct, f_txt, s_txt, q_txt = cuerpo.split('_')
    peso = int(f_txt[1:]) / 1000.0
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
    corrimiento = int(s_txt[1:]) / 1000.0 if (pos is not None and pos >= int(q_txt[1:]) / 100.0) else 0.0
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho - corrimiento) * e.precio, (1.0 - corrimiento) * e.precio)), (1.0 - peso, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles, a=a, perdida_max=pm,
                  delta_h=float(horas[1:]))
