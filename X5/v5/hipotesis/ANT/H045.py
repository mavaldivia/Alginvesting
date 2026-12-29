FECHAS = ['2026-11-17', '2026-11-18', '2026-11-19', '2026-11-20', '2026-11-23', '2026-11-24', '2026-11-25', '2026-11-26', '2026-11-27']
# H = Δ en horas, W = ancho de la banda en milésimas del precio, A = A en milésimas del precio, S = cuánto se corre la banda hacia abajo
# con el precio arriba (milésimas del precio), Q = desde qué % del rango visto está el precio arriba. 'S0_Q90' es el control (sin correr).
CORRIMIENTOS = ['S0_Q90'] + [f'S{s}_Q{q}' for s in (2, 4, 6, 8, 10, 12) for q in (75, 80, 85)]
OPCIONES_D = [f'H{horas}_W30_A{pct}_{corr}@{fecha}'
              for horas in (72, 96, 108) for pct in (14, 15) for corr in CORRIMIENTOS for fecha in FECHAS]

HIPOTESIS = {
    'id': 'H045',
    'activo': 'ANT',
    'compara_con': 'H044',
    'cambio': 'La banda de niveles se corre hacia abajo cuando el precio está arriba en el rango visto, la regla que en GOOGL subió el puntaje (H043): con el precio desde 75, 80 u 85 % del rango visto, la banda de 3,0 % bajo el precio se corre 0,2, 0,4, 0,6, 0,8, 1,0 o 1,2 % del precio hacia abajo, y vuelve a su lugar cuando el precio baja de ese punto. Ejemplo: con el rango visto entre 100 y 140 USD y el precio en 130 (75 % del rango), la banda de 3,0 % va de 126,1 a 130 USD; con corrimiento de 0,6 % pasa a 125,3 a 129,2 USD. Son 18 reglas de tramo y corrimiento más el control sin corrimiento (la ganadora de H044), con Δ fijo de 72, 96 o 108 horas, A de 1,4 o 1,5 % del precio (con piso de 1,5 USD), las nueve fechas de partida de H044 (del 11-17 al 11-27) y N de 235 o 250: 2.052 corridas (grilla pareja, sin azar). Lo demás es H044: banda de 3,0 % con 95 % de los niveles y el resto parejo, pérdida máxima base de 2.400 USD (la mitad con el precio en el 50 % de arriba del rango visto), factor_B en 1, nivel de riesgo 14. Los datos llegan al 2026-12-29, igual que en H044.',
    'mecanismo': 'En ANT la ganadora de H043 y H044 (1,394; 4.824 USD, caída de 0,5 %) se repite en una meseta de 4.400 a 4.800 USD con precipicios a 3.100 USD, y los números ya están afinados en Δ, ancho de la banda, A y fecha de partida. Lo que no se ha probado en ANT es mover dónde cae la banda según la posición del precio, que en GOOGL subió el puntaje de 6,99 a 8,34 (H043) y en NVDA no sirvió. Antes de formular se midió con las 2.052 corridas de la grilla (valor final promedio y máximo en USD, y parte de las corridas sobre 4.500 USD): sin corrimiento 3.610, 4.824 y 29,6 %; con corrimiento de 0,2 % 3.346 a 3.360, 4.732 y 14,8 %; con 0,4 a 0,8 % 3.085 a 3.127, de 3.117 a 3.446 de máximo y 0 %; con 1,0 % 3.432 a 3.473, 4.317 y 0 %; con 1,2 % 3.395 a 3.439, 4.199 y 0 %. O sea que el corrimiento baja el máximo de la grilla desde 4.824 USD en todos los casos, y sobre 0,2 % la meseta de 4.400 a 4.800 USD desaparece. La posición de 75 y 80 % da casi lo mismo y la de 85 % queda 30 a 50 USD mejor en el promedio, y con 90 % el corrimiento no se activa nunca (4.822 USD con 1,0 %, como el control), o sea que el precio de ANT no pasa de 90 % del rango visto. En una prueba aparte con factor_B de 0,6 y 0,8 el promedio bajó de 3.317 a 3.127 y 3.194 USD y el máximo de 4.824 a 3.436 y 4.349 USD, así que factor_B queda en 1. Esta hipótesis es sobre todo para cerrar la idea en ANT: con 43 días y un solo camino de precios, lo esperado es que el control gane.',
    'comprobacion': 'El control es la ganadora de H044 dentro de la grilla (Δ de 96 horas, banda de 3,0 %, A de 1,4 %, partida del 11-24, N de 250, sin corrimiento: 4.824 USD, puntaje 1,394). Cuenta como mejora una combinación con puntaje sobre 1,394 y 12 compras al año o más. Mirar el valor final promedio por corrimiento y por tramo y la parte de corridas sobre 4.500 USD contra el control; ninguna regla con corrimiento debería quedar sobre él si la prueba de antes vale. Si alguna lo pasa, mirar si lo hace en varias fechas de partida o en una sola (la meseta de ANT depende de la fecha). Si ninguna lo pasa, el corrimiento de la banda queda cerrado en ANT y lo que queda abierto es muy poco: la meseta de 4.800 USD está acotada por el tope de OA (3 OA a la vez) y por un solo camino de 43 días, y más hipótesis sobre estos mismos números no se distinguen de ruido.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'De 235 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [235, 250]},
        'a': {'regla': 'A es el mayor entre 1,5 USD y un porcentaje del precio (de 1,3 a 1,7 %), recalculado en cada regeneración', 'inicial': 1.5, 'rango': (1.5, 6.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad (1.200 USD)',
                        'inicial': 2400.0, 'rango': (1200.0, 2400.0)},
        'delta_h': {'regla': 'Δ fijo de 72 a 120 horas (3 a 5 días), según d (la primera usa 72 horas)', 'inicial': 72.0, 'rango': (72.0, 120.0)},
        'd': {'regla': '"H96_W30_A14_S6_Q80@2026-11-24" es la banda corrida 0,6 % hacia abajo con el precio desde el 80 % del rango visto ("S0_Q90" no corre la banda, porque el precio no llega a 90 %); además Δ fijo de 96 horas (4 días), banda de 3,0 % bajo el precio con el 95 % de los niveles (el resto parejo), A de 1,4 % del precio (el mayor entre eso y 1,5 USD) recalculado en cada regeneración, y sin niveles hasta el 2026-11-24. Grilla pareja, sin azar',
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
    horas, ancho, pct, s_txt, q_txt = cuerpo.split('_')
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
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho - corrimiento) * e.precio, (1.0 - corrimiento) * e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles, a=a, perdida_max=pm,
                  delta_h=float(horas[1:]))
