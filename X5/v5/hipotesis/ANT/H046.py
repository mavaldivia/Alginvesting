FECHAS = ['2026-11-17', '2026-11-18', '2026-11-19', '2026-11-20', '2026-11-23', '2026-11-24', '2026-11-25', '2026-11-26', '2026-11-27']
# H = Δ en horas, W = ancho de la banda en milésimas del precio, A = A en milésimas del precio; 'S0_Q90' no corre la banda (el precio no
# llega a 90 % del rango visto). La grilla es la de la ganadora de H045; lo que cambia es el cupo de OA (nivel de riesgo y pérdida máxima).
OPCIONES_D = [f'H{horas}_W{ancho}_A{pct}_S0_Q90@{fecha}'
              for horas in (72, 96, 108) for ancho in (28, 30, 32) for pct in (14, 15) for fecha in FECHAS]

HIPOTESIS = {
    'id': 'H046',
    'activo': 'ANT',
    'compara_con': 'H045',
    'cambio': 'El nivel de riesgo sube de 14 a 60 (el cupo de OA pasa de 0,99 a 2,6 veces la cuenta dividida por la pérdida máxima) y la pérdida máxima base, que era fija en 2.400 USD, vale 300, 450, 600, 900, 1.200, 1.800 o 2.400 USD (la mitad dentro del 50 % de arriba del rango visto). Ejemplo: con 3.000 USD de cuenta el cupo es de floor(2,6 × 3.000 / 2.400) = 3 OA con 2.400 USD, de 6 con 1.200 y de 26 con 300, contra floor(0,99 × 3.000 / 2.400) = 1 OA en H045. La grilla es la de la ganadora de H045 sin la regla de corrimiento (que no movió nada): Δ de 72, 96 o 108 horas, banda de 2,8, 3,0 o 3,2 % bajo el precio, A de 1,4 o 1,5 % del precio (con piso de 1,5 USD), 235 o 250 niveles y las 9 partidas del 2026-11-17 al 2026-11-27: 162 combinaciones de d por 2 de niveles por 7 pérdidas máximas, 2.268 corridas. Lo demás es H045: 95 % de los niveles en la banda y el resto parejo, factor_B de 1.',
    'mecanismo': 'En ANT el cupo de OA manda sobre cuántas posiciones caben a la vez: con 2.400 USD de pérdida máxima y nivel 14 es de 1 OA con 3.000 USD de cuenta (3 con 4.800 USD dentro del 50 % de arriba, donde la pérdida máxima baja a la mitad). Comprobación antes de formular (ganadora de H045: Δ de 96 horas, banda de 3,0 %, A de 1,4 %, 250 niveles; valor final promedio de las 9 partidas y valor de la mejor partida, con su peor caída; un solo camino de 32 días): con 2.400 USD y nivel 14, 25, 40, 60 y 100 el promedio es 3.511, 3.541, 3.571, 3.630 y 3.724 USD y la mejor partida 4.824 (0,5 %), 4.857 (0,7 %), 4.902 (1,0 %), 4.971 (1,5 %) y 5.089 USD (2,4 %), o sea que más cupo sube todas las partidas un 2 a 6 % y la caída de 0,5 a 2,4 %. Con nivel 60 y pérdida máxima de 2.400, 1.800, 1.200, 900, 600 y 300 USD (cupos de 3, 4, 6, 8, 13 y 26 OA) el promedio es 3.630, 3.688, 3.807, 3.528, 4.096 y 5.232 USD y la mejor partida 4.971 (1,5 %), 5.041 (2,2 %), 5.165 (3,2 %), 3.748, 5.355 (6,2 %) y 6.187 USD (11,6 %). No es monótono: con 900 USD las partidas buenas del reloj (11-20 y 11-24) caen a 3.491 USD y con 1.200 vuelven a 5.165, así que el efecto de la pérdida máxima mezcla el cupo con el corte. Las partidas fuera de la fase buena del reloj (11-17, 11-18, 11-19, 11-23, 11-26 y 11-27) siguen entre 3.196 y 3.315 USD con 2.400 USD y nivel 60 a 100 (contra 3.083 a 3.089 con nivel 14), o sea que el cupo no las rescata. Es un solo camino de 32 días y una corrida por celda: cada número es un indicio y no una medida; las mejoras de menos de 0,05 de puntaje en ANT son ruido (H040 a H042).',
    'comprobacion': 'El control es la ganadora de H045 (Δ de 96 horas, banda de 3,0 %, A de 1,4 %, 250 niveles, 2.400 USD, partida del 2026-11-24, nivel 14: 1,394 con 4.824 USD y caída de 0,5 %), que con nivel 60 queda dentro de la grilla como la celda de 2.400 USD. Cuenta como mejora una combinación con puntaje sobre 1,394 y 12 compras al año o más. Mirar el promedio por pérdida máxima (300 a 2.400 USD, o sea cupos de 26 a 3 OA), por Δ (72, 96 y 108 horas), por banda (2,8, 3,0 y 3,2 %) y por partida, el valor final, la peor caída y las cuentas hundidas (valor final bajo 3.000 USD) contra el control. Como el criterio premia la mejor combinación, mirar si la ganadora está en una pérdida máxima de borde (300 o 2.400 USD) y si su caída pasa de 10 %, que es lo que pasa con 300 USD en la comprobación. Si el puntaje sube menos de 0,05 sobre 1,394 se anota como ruido. Esta hipótesis pasa el techo de 14 de la plata real (nivel 60): si gana, la decisión de operar ANT con ese nivel es de Mauricio.',
    'nivel_riesgo': 60,
    'reglas': {
        'n': {'regla': 'De 235 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [235, 250]},
        'a': {'regla': 'A es el mayor entre 1,5 USD y un porcentaje del precio (de 1,3 a 1,7 %), recalculado en cada regeneración', 'inicial': 1.5, 'rango': (1.5, 6.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 300, 450, 600, 900, 1.200, 1.800 o 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad',
                        'inicial': 2400.0, 'rango': (150.0, 2400.0), 'opciones': [300.0, 450.0, 600.0, 900.0, 1200.0, 1800.0, 2400.0]},
        'delta_h': {'regla': 'Δ fijo de 72 a 120 horas (3 a 5 días), según d (la primera usa 72 horas)', 'inicial': 72.0, 'rango': (72.0, 120.0)},
        'd': {'regla': ('"H96_W30_A14_S0_Q90@2026-11-24" es Δ fijo de 96 horas (4 días), banda de 3,0 % bajo el precio con el 95 % de los niveles (el resto parejo), A de 1,4 % del precio (el mayor entre eso y 1,5 USD) recalculado en cada regeneración, '
                       'sin correr la banda ("S0_Q90", el precio no llega a 90 % del rango visto) y sin poner niveles hasta el 2026-11-24'),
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
