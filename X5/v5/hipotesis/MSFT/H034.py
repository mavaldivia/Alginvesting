import pandas as pd

HIPOTESIS = {
    'id': 'H034',
    'activo': 'MSFT',
    'compara_con': 'H033',
    'cambio': 'Se prueba la ganadora de H033 con partidas tardías, con el precio ya alto: 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01, más la del 2022-09-20 como control, y con tres reglas: A y la pérdida máxima fijas en USD (e0, la de siempre), ambas multiplicadas por el factor precio de la hora / 242,7 (el precio de la partida de control), nunca bajo 1 (e1), o por la raíz cuadrada de ese factor (e2). Son 18 combinaciones con 30 semillas (540 corridas). '
              'Lo demás es la ganadora de H033: A en 38 USD, factor_B en 0,5, pérdida máxima de 100 USD, Δ de 13 días, 90 niveles al azar con el 80 % en la banda del 10 % bajo el precio y nivel de riesgo 14.',
    'mecanismo': 'En NVDA (H036), GOOGL (H033) y AMZN (H033) A y la pérdida máxima fijos en USD funcionaron con la partida de 2022 y destruyeron la cuenta con partidas tardías, y en AMZN escalarlos por el precio evitó que se quemara pero casi sin ganancia (0,4 de promedio con el factor entero y 0,0 a 0,3 con solo uno de los dos); el factor intermedio quedó como lo que faltaba. '
                 'En MSFT todo lo medido parte entre febrero del 2022 y marzo del 2023 con el precio entre 235 y 340 USD; las partidas tardías tienen el precio en 333,6 (2023-06-05), 373,0 (2024-01-02), 448,7 (2024-07-01), 427,2 (2025-01-02) y 497,3 USD (2025-07-01), contra 242,7 USD de la partida de control y una mediana de 435,9 USD en 2026. '
                 'A de 38 USD es 15,7 % del precio de control y 8,7 % del de 2026; el factor es 1,4, 1,5, 1,8, 1,8 y 2,0 con las cinco partidas tardías. '
                 'La pérdida máxima fija además el tope de OA, floor(0,99 x cuenta / pérdida máxima): con 3.000 USD son 29 OA con 100 USD y 16 con 180 USD. '
                 'No se sabe si MSFT se hunde con las partidas tardías (con partidas de 2022 y marzo del 2023 no se hundía, y la peor caída subía con las partidas tempranas); la prueba lo mide y compara tres reglas. Es un camino de precios.',
    'comprobacion': 'La combinación fija con partida del 2022-09-20 es la ganadora de H033 otra vez (6,099; 6,254 de promedio con 10 semillas) y tiene que dar parecido con 30 semillas; con las escaladas el factor parte en 1 y puede dar menos al subir el precio. Cuenta como mejora una combinación con puntaje sobre 6,099 y 12 compras al año o más, aunque aquí no es el objetivo. '
                    'Mirar el promedio por fecha y por regla (e0, e1 y e2), el resultado de cada año, la peor caída (pesa la mitad en el puntaje), las compras, el máximo de OA y las corridas quemadas. '
                    'Si la fija deja las partidas tardías sobre 3, MSFT no tiene el problema de los otros activos; si se hunde, la regla de la raíz cuadrada dice si el factor intermedio es el camino.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 90 niveles libres, más las OA abiertas', 'inicial': 90, 'rango': (2, 250)},
        'a': {'regla': 'Con e0, siempre 38 USD; con e1, 38 USD x precio de la hora / 242,7 (nunca bajo 38); con e2, 38 USD x la raíz cuadrada de ese factor', 'inicial': 38.0, 'rango': (38.0, 90.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 100 USD, multiplicada por el mismo factor que A con e1 y e2', 'inicial': 100.0, 'rango': (100.0, 240.0)},
        'delta_h': {'regla': 'Cada 13 días', 'inicial': 312.0, 'rango': (312.0, 312.0)},
        'd': {'regla': 'Regla y fecha de partida: "e1@2024-07-01" es la regla e1 (A y pérdida máxima escaladas por precio) sin poner niveles hasta el 2024-07-01; "e0" es la fija y "e2" la de raíz cuadrada. '
                       'Niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 30, 'opciones': ['e0@2022-09-20', 'e0@2023-06-05', 'e0@2024-01-02', 'e0@2024-07-01', 'e0@2025-01-02', 'e0@2025-07-01', 'e1@2022-09-20', 'e1@2023-06-05', 'e1@2024-01-02', 'e1@2024-07-01', 'e1@2025-01-02', 'e1@2025-07-01', 'e2@2022-09-20', 'e2@2023-06-05', 'e2@2024-01-02', 'e2@2024-07-01', 'e2@2025-01-02', 'e2@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = 0.10
PESO = 0.8
A_BASE = 38.0
P_REF = 242.7


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    regla, fecha = p.d.split('@')
    factor = max(1.0, e.precio / P_REF)
    escala = {'e0': 1.0, 'e1': factor, 'e2': factor ** 0.5}[regla]
    pm = p.perdida_max * escala
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles, a=A_BASE * escala, perdida_max=pm)
