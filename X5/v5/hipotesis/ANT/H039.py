HIPOTESIS = {
    'id': 'H039',
    'activo': 'ANT',
    'compara_con': 'H038',
    'cambio': 'Se repite la ganadora de H038 (grilla pareja con el 95 % de los niveles en una banda de 3 % bajo el precio, 250 niveles, A en 1,75 USD, pérdida máxima base de 2.400 USD que baja a la mitad con el precio en la mitad de arriba del rango visto, factor_B en 1) y se cruza Δ de 1, 2, 3 o 4 días con la fecha de partida de los niveles, del 2026-11-17 al 2026-11-23 (7 fechas), con ancho de banda de 2,8, 3,0 o 3,2 %, 235 o 250 niveles, A de 1,75 o 1,875 USD y pérdida máxima base de 1.800 o 2.400 USD (672 combinaciones, sin azar). Lo demás es lo de H038: nivel de riesgo 14.',
    'mecanismo': 'En H038 solo Δ de 2 días dio puntaje sobre 1 (1,162 de promedio contra 0,899 con 1 día y 0,867 con 3). En ANT Δ se mide en días enteros: con 30, 36, 42 y 48 horas la corrida es la misma (4.748 USD) y con 54, 60, 66 y 72 horas otra (3.087 USD), así que no hay un Δ de 36 a 60 horas que mirar. Antes de formular esta hipótesis se miró con una corrida por celda (A en 1,75 USD, banda de 3 %, 250 niveles, pérdida máxima base de 2.400 USD) el valor final por fecha de partida del 11-17 al 11-23: con Δ de 1 día 3.421, 3.421, 3.419, 3.416, 3.414, 3.414 y 3.414 USD; con 2 días 4.748, 4.748, 3.424, 4.750, 3.421, 3.421 y 3.421; con 3 días 3.087, 3.087, 4.739, 3.402, 3.400, 3.400 y 3.400; con 4 días 3.046, 3.046, 3.061, 4.763, 3.058, 3.058 y 3.058. Con una corrida por celda cada número es un indicio. Lo que se ve es que el valor alto (4.739 a 4.763 USD) aparece en una sola zona de fechas por Δ: el 17, 18 y 20 con 2 días, el 19 con 3 y el 20 con 4, y con 1 día no aparece, y todo lo demás da entre 3.046 y 3.424 USD. Eso apunta a que el 4.748 de H038 depende de en qué día cae la primera actualización de los niveles y no de que Δ sea de 2 días. Una lectura posible, no medida, es que los niveles puestos esos días quedan abiertos justo antes del fondo del 2026-11-24; no se miró OA por OA. Son 32 días y un solo camino de precios.',
    'comprobacion': 'El control es H038 (1,361; 4.748 USD con Δ de 2 días y partida del 2026-11-17): tiene que dar lo mismo, y H024 (1,333). Cuenta como mejora una combinación con puntaje sobre 1,361 y 12 compras al año o más. Mirar el promedio por Δ y por fecha de partida, y cuántas de las 7 fechas dan sobre 4.000 USD con cada Δ: si el valor alto sale en pocas fechas por Δ, el 1,361 de H038 depende de la fase del reloj y no de los niveles; si sale en la mayoría, es parejo. Mirar también el promedio por ancho de banda, por A, por cantidad de niveles y por pérdida máxima base, las compras, el valor final y la peor caída (pesa la mitad). Si la ganadora queda en un borde (Δ de 1 o 4 días, partida del 11-17 o del 11-23, A de 1,75 o 1,875, 250 niveles, base de 1.800 o 2.400 USD, ancho de 2,8 o 3,2 %) la siguiente lo pasa; con 250 niveles no se puede, porque es el tope.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'De 235 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [235, 250]},
        'a': {'regla': 'A de 1,75 o 1,875 USD', 'inicial': 1.75, 'rango': (1.75, 1.875), 'opciones': [1.75, 1.875]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 1.800 o 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad (900 a 1.200 USD)',
                        'inicial': 2400.0, 'rango': (900.0, 2400.0), 'opciones': [1800.0, 2400.0]},
        'delta_h': {'regla': 'Cada 1, 2, 3 o 4 días', 'inicial': 48.0, 'rango': (24.0, 96.0), 'opciones': [24.0, 48.0, 72.0, 96.0]},
        'd': {'regla': 'Ancho de la banda y fecha de partida: "b30@2026-11-20" es una banda de 3 % bajo el precio, sin poner niveles hasta el 2026-11-20. El 95 % de los niveles va en la banda y el resto parejo; los niveles son una grilla pareja, sin azar',
              'azar': False, 'semilla': None, 'opciones': ['b28@2026-11-17', 'b28@2026-11-18', 'b28@2026-11-19', 'b28@2026-11-20', 'b28@2026-11-21', 'b28@2026-11-22', 'b28@2026-11-23', 'b30@2026-11-17', 'b30@2026-11-18', 'b30@2026-11-19', 'b30@2026-11-20', 'b30@2026-11-21', 'b30@2026-11-22', 'b30@2026-11-23', 'b32@2026-11-17', 'b32@2026-11-18', 'b32@2026-11-19', 'b32@2026-11-20', 'b32@2026-11-21', 'b32@2026-11-22', 'b32@2026-11-23']},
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
    ancho_txt, fecha = p.d.split('@')
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en el 50 % de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - UMBRAL:
        pm = p.perdida_max / RATIO_PM
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm)
    ancho = int(ancho_txt[1:]) / 1000
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles, perdida_max=pm)
