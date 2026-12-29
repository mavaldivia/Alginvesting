import pandas as pd

HIPOTESIS = {
    'id': 'H033',
    'activo': 'AMZN',
    'compara_con': 'H030',
    'cambio': 'Se prueba la referencia de AMZN con partidas tardías, con el precio ya alto: 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01, más la del 2022-12-20 como control, y con cuatro reglas: A y la pérdida máxima fijas en USD (e0, la de siempre), ambas escaladas (e1), solo A escalada (e2) o solo la pérdida máxima escalada (e3), con el factor precio de cada hora / precio de la partida de control (84,8 USD), nunca bajo 1: A = 15 USD x factor y la pérdida máxima (85 USD fuera de la mitad de arriba del rango visto y 74 USD dentro) x factor. Son 24 combinaciones con 22 semillas (528 corridas): además de las dos reglas se prueba escalar solo A (e2) y solo la pérdida máxima (e3). '
              'Lo demás es la referencia de H030 y H031: banda de 7 % bajo el precio con 99,5 % de los niveles en ella y el resto parejo, 250 niveles al azar, factor_B en 0,1, Δ de 3 días y nivel de riesgo 14.',
    'mecanismo': 'En NVDA (H036) y GOOGL (H033) A y la pérdida máxima fijos en USD funcionaron con la partida de 2022 y destruyeron la cuenta con partidas tardías, con el precio de 125 a 190 USD en GOOGL y de 120 a 156 en NVDA. '
                 'En AMZN todo lo medido parte entre mayo del 2022 y marzo del 2023 con el precio entre 85 y 124 USD, y el precio de 2026 tiene una mediana de 250,7 USD (cierre de 269,2 al final de los datos): A de 15 USD es 17,7 % del precio de partida de control (84,8 USD) y 6,0 % del de 2026. '
                 'Los precios de las partidas tardías son 123,6 (2023-06-05), 151,0 (2024-01-02), 195,1 (2024-07-01), 222,4 (2025-01-02) y 219,2 (2025-07-01). '
                 'Escalar A y la pérdida máxima por precio / 84,8 las deja con el mismo valor relativo al precio que en la partida de control: con el precio en 219 USD son 38,8 USD de A y 220 USD de pérdida máxima, y el tope de OA, floor(0,99 x cuenta / pérdida máxima), pasa de 34 a 13 OA con la cuenta en 3.000 USD. '
                 'No se sabe si eso salva las partidas tardías, y escalar la pérdida máxima baja el tope de OA y puede restar compras; la prueba compara las cuatro reglas con las seis fechas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'La combinación fija con partida del 2022-12-20 es la referencia de H030 y H031 otra vez (9,7 de promedio con 45 semillas y banda de 7 %) y tiene que dar parecido; con las escaladas y esa partida el factor es cerca de 1 al principio, pero el precio sube después y el factor con él, así que pueden dar menos. Cuenta como mejora una combinación con puntaje sobre 9,829 y 12 compras al año o más, aunque aquí no es el objetivo. '
                    'Mirar el promedio por fecha y por regla (e0 a e3), el resultado de cada año, la peor caída (pesa la mitad en el puntaje), las compras, el máximo de OA y las corridas quemadas. '
                    'Si alguna escalada deja las partidas tardías sobre 3 y la fija las deja bajo 1, el escalado por precio es lo que había que hacer para AMZN y la comparación entre e1, e2 y e3 dice cuál de los dos parámetros pesa; si todas se hunden, el problema es otra cosa que la escala de USD.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Con las reglas e0 y e3, siempre 15 USD; con e1 y e2, 15 USD x precio de la hora / 84,8, nunca bajo 15 USD',
              'inicial': 15.0, 'rango': (15.0, 60.0)},
        'factor_b': {'regla': 'Siempre 0,1', 'inicial': 0.1, 'rango': (0.1, 0.1)},
        'perdida_max': {'regla': 'Pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto; dentro vale 74 USD; con las reglas e1 y e3 se multiplican por precio / 84,8, nunca bajo 1',
                        'inicial': 85.0, 'rango': (74.0, 320.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Regla y fecha de partida: "e1@2024-07-01" es la regla e1 (A y pérdida máxima escaladas por precio) sin poner niveles hasta el 2024-07-01; "e0" es la fija, "e2" escala solo A y "e3" solo la pérdida máxima. '
                       'El 99,5 % de los niveles va en la banda de 7 % y el resto parejo, al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 22, 'opciones': ['e0@2022-12-20', 'e0@2023-06-05', 'e0@2024-01-02', 'e0@2024-07-01', 'e0@2025-01-02', 'e0@2025-07-01', 'e1@2022-12-20', 'e1@2023-06-05', 'e1@2024-01-02', 'e1@2024-07-01', 'e1@2025-01-02', 'e1@2025-07-01', 'e2@2022-12-20', 'e2@2023-06-05', 'e2@2024-01-02', 'e2@2024-07-01', 'e2@2025-01-02', 'e2@2025-07-01', 'e3@2022-12-20', 'e3@2023-06-05', 'e3@2024-01-02', 'e3@2024-07-01', 'e3@2025-01-02', 'e3@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.50
PM_ZONA = 74.0
PESO = 0.995
ANCHO = 0.07
A_BASE = 15.0
P_REF = 84.8


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    regla, fecha = p.d.split('@')
    escala = max(1.0, e.precio / P_REF)
    escala_a = escala if regla in ('e1', 'e2') else 1.0
    escala_pm = escala if regla in ('e1', 'e3') else 1.0
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = PM_ZONA
    pm *= escala_pm
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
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
    return Ajuste(niveles=niveles, a=A_BASE * escala_a, perdida_max=pm)
