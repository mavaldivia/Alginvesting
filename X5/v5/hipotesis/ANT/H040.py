HIPOTESIS = {
    'id': 'H040',
    'activo': 'ANT',
    'compara_con': 'H039',
    'cambio': 'Se mueve A de a un centavo entre 1,68 y 1,72 USD, más 1,75 USD, con la grilla pareja de H039 (95 % de los niveles en una banda de 3 % bajo el precio, 250 o 235 niveles, Δ de 2 o 4 días, banda de 2,8, 3,0 o 3,2 %, pérdida máxima base de 1.800 o 2.400 USD) y las cuatro fechas de partida del 2026-11-17 al 2026-11-20, que son las que dieron valor alto en H039 (576 combinaciones, sin azar). Lo demás es lo de H039: factor_B en 1 y nivel de riesgo 14.',
    'mecanismo': 'En H039 el valor alto de ANT depende del día en que parte la grilla. Falta ver si también depende de A: en L027 de ANT A de 1,6 USD se rompió con niveles al azar y 1,8 USD igualó a 1,75. Antes de formular esta hipótesis se miró con una corrida por A (banda de 3 %, 250 niveles, pérdida máxima base de 2.400 USD y la partida del 2026-11-17 con Δ de 2 días): con A de 1,5, 1,55, 1,6 y 1,65 USD el valor final es de 3.074, 3.060, 3.059 y 3.060 USD (sobre los 3.000 USD de capital); con 1,66, 1,67 y 1,68 USD 3.059; con 1,69 USD 3.057; con 1,70 USD 4.776; con 1,72 USD 4.763 y con 1,75 USD 4.748. Con la partida del 2026-11-20 y Δ de 4 días, A de 1,5 a 1,65 USD da 3.087, 3.077, 3.076 y 3.078 USD y A de 1,7 y 1,75 USD da 4.792 y 4.763; con Δ de 2 días y la misma partida 3.077 a 3.061 USD con A de 1,5 a 1,65 y 4.778 y 4.750 con 1,7 y 1,75. La peor caída es de 0,5 a 0,7 % en todas. Con una corrida por celda cada número es un indicio. Lo que se ve es un salto de 1.700 USD entre A de 1,69 y 1,70 USD, igual en las tres combinaciones de reloj, y que A de 1,70 queda 28 a 29 USD sobre 1,75. No se sabe por qué el salto cae justo en 1,70 USD. Son 32 días y un solo camino de precios.',
    'comprobacion': 'El control es H039 (1,376; 4.763 USD con A de 1,75 USD, Δ de 4 días y partida del 2026-11-20): tiene que dar lo mismo. Cuenta como mejora una combinación con puntaje sobre 1,376 y 12 compras al año o más. Mirar el promedio por A y el valor final por A: con A de 1,68 y 1,69 USD se espera valor final cerca de 3.060 USD y con 1,70 USD o más cerca de 4.700 a 4.800 USD en las partidas buenas; si hay valores intermedios, el salto no es de A sino de la combinación. Mirar también el promedio por partida y por Δ, la peor caída (pesa la mitad) y las compras. Si la ganadora queda en un borde (A de 1,70 o 1,75, Δ de 2 o 4 días, partida del 2026-11-17 o del 11-20, banda de 2,8 o 3,2 %, base de 1.800 o 2.400 USD), la siguiente lo pasa; con 250 niveles no se puede, porque es el tope.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'De 235 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [235, 250]},
        'a': {'regla': 'A de 1,68, 1,69, 1,70, 1,71, 1,72 o 1,75 USD', 'inicial': 1.75, 'rango': (1.68, 1.75), 'opciones': [1.68, 1.69, 1.7, 1.71, 1.72, 1.75]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 1.800 o 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad (900 a 1.200 USD)',
                        'inicial': 2400.0, 'rango': (900.0, 2400.0), 'opciones': [1800.0, 2400.0]},
        'delta_h': {'regla': 'Cada 2 o 4 días', 'inicial': 48.0, 'rango': (48.0, 96.0), 'opciones': [48.0, 96.0]},
        'd': {'regla': 'Ancho de la banda y fecha de partida: "b30@2026-11-20" es una banda de 3 % bajo el precio, sin poner niveles hasta el 2026-11-20. El 95 % de los niveles va en la banda y el resto parejo; los niveles son una grilla pareja, sin azar',
              'azar': False, 'semilla': None, 'opciones': ['b28@2026-11-17', 'b28@2026-11-18', 'b28@2026-11-19', 'b28@2026-11-20', 'b30@2026-11-17', 'b30@2026-11-18', 'b30@2026-11-19', 'b30@2026-11-20', 'b32@2026-11-17', 'b32@2026-11-18', 'b32@2026-11-19', 'b32@2026-11-20']},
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
