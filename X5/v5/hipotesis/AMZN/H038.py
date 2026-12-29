import pandas as pd

HIPOTESIS = {
    'id': 'H038',
    'activo': 'AMZN',
    'compara_con': 'H037',
    'cambio': 'La banda bajo el precio deja de ser fija en 30 % y pasa a seguir dónde está el precio dentro del rango visto: es angosta (7 o 10 %) mientras el precio está hasta en el 70, 75, 80 u 85 % de abajo del rango, y de 30 % si está más arriba, en las seis partidas de H037 (2022-12-20, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 48 combinaciones con 12 semillas (576 corridas). Lo demás es lo de H037: A en 15 USD, factor_B en 0,1, pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto (74 dentro), 250 niveles, Δ de 3 días y nivel de riesgo 14.',
    'mecanismo': 'En AMZN H030 (banda de 6 a 7 %) da 9,829 con la partida del 2022-12-20 y se quema con las tardías, y H036 y H037 (banda de 30 %) quedan en 2 a 3,7 y positivas con las tardías: la banda angosta rinde con el precio bajo y se rompe con el precio alto. Eso sugiere atar el ancho a dónde está el precio dentro del rango visto (posición de 0 en el mínimo a 1 en el máximo): angosta abajo y ancha arriba. Antes de formular esta hipótesis se miró en una semilla (valor final y peor caída en las partidas del 2022-12-20, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01, y con otra semilla en las tres últimas): con banda fija de 30 % 21.092 USD y 35 %, 16.304 y 53 %, 11.242 y 66 %, 11.298 y 73 % y 9.657 y 38 %; con banda fija de 7 % 44.397 y 57 %, 2.377 y 76 %, 1.499 y 71 %, 1.244 y 72 % y 8.801 y 66 %; con la regla de 7 % bajo el 80 % del rango 34.225 y 44 %, 23.016 y 57 %, 12.597 y 66 %, 13.244 y 73 % y 10.286 y 38 % (con la otra semilla 12.286, 13.092 y 10.057 USD); con 10 % bajo el 80 % 28.708 y 42 %, 20.659 y 55 %, 12.467 y 66 %, 12.624 y 73 % y 10.242 y 38 %; con 7 % bajo el 90 % 41.724 y 56 %, 28.456 y 72 %, 1.219 y 75 %, 795 y 78 % y 11.190 y 57 %. Con una o dos semillas cada número es un indicio y no una medida. Lo que se ve es que con el umbral en 70 % o menos las cuatro partidas tardías dan exactamente lo mismo que con la banda fija de 30 % (solo cambia la de 2022), que con 80 % las cinco partidas suben de 6 a 62 % sin hundirse, y que con 90 % o más se hunden tres de las cinco. Es una ventana angosta (entre 80 y 90 %) y no se sabe si es un punto real o suerte de dónde cae el precio: una lectura posible, no medida, es que el umbral decide cuántas actualizaciones usan la banda angosta con el precio ya alto. No se miró OA por OA. La prueba mide el umbral y el ancho angosto en seis partidas con 12 semillas y no busca una fecha mejor. Es un camino de precios.',
    'comprobacion': 'El control es la banda fija de 30 % de H037 (2,059 a 2,117 de promedio por pérdida máxima; por partida 3,69, 2,96, 2,21, 1,08, 0,60 y 1,56; 3,685 la ganadora) y H030 (9,829 con banda de 6 a 7 % y la partida del 2022-12-20). Cuenta como mejora una combinación con puntaje sobre 9,829 y 12 compras al año o más. Mirar el promedio por partida, por umbral (70, 75, 80 y 85 %) y por ancho angosto (7 y 10 %), el mínimo entre partidas de cada celda, las corridas quemadas, el valor final, la peor caída y las compras. Si el promedio de las partidas tardías (2024-07-01, 2025-01-02 y 2025-07-01) sube sobre el de H037 (1,08, 0,60 y 1,56) sin que ninguna quede negativa, el ancho atado a la posición sirve para AMZN aunque la ganadora no pase de 9,829; si 85 % se hunde y 80 % no, el umbral es un borde y la siguiente lo mira de a poco entre 80 y 90 %.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 15 USD', 'inicial': 15.0, 'rango': (15.0, 15.0)},
        'factor_b': {'regla': 'Siempre 0,1', 'inicial': 0.1, 'rango': (0.1, 0.1)},
        'perdida_max': {'regla': 'Pérdida máxima fuera de la mitad de arriba del rango visto: siempre 85 USD; dentro vale 74/85 de ese valor, nunca bajo 60 USD',
                        'inicial': 85.0, 'rango': (60.0, 85.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Umbral, banda angosta y fecha de partida: "u50_b10@2024-07-01" es banda de 10 % bajo el precio mientras el precio esté hasta en el 50 % de abajo del rango visto y de 30 % si está más arriba, sin poner niveles hasta el 2024-07-01. '
                       'El 99,5 % de los niveles va en la banda y el resto parejo, al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 12, 'opciones': ['u70_b7@2022-12-20', 'u70_b7@2023-06-05', 'u70_b7@2024-01-02', 'u70_b7@2024-07-01', 'u70_b7@2025-01-02', 'u70_b7@2025-07-01', 'u70_b10@2022-12-20', 'u70_b10@2023-06-05', 'u70_b10@2024-01-02', 'u70_b10@2024-07-01', 'u70_b10@2025-01-02', 'u70_b10@2025-07-01', 'u75_b7@2022-12-20', 'u75_b7@2023-06-05', 'u75_b7@2024-01-02', 'u75_b7@2024-07-01', 'u75_b7@2025-01-02', 'u75_b7@2025-07-01', 'u75_b10@2022-12-20', 'u75_b10@2023-06-05', 'u75_b10@2024-01-02', 'u75_b10@2024-07-01', 'u75_b10@2025-01-02', 'u75_b10@2025-07-01', 'u80_b7@2022-12-20', 'u80_b7@2023-06-05', 'u80_b7@2024-01-02', 'u80_b7@2024-07-01', 'u80_b7@2025-01-02', 'u80_b7@2025-07-01', 'u80_b10@2022-12-20', 'u80_b10@2023-06-05', 'u80_b10@2024-01-02', 'u80_b10@2024-07-01', 'u80_b10@2025-01-02', 'u80_b10@2025-07-01', 'u85_b7@2022-12-20', 'u85_b7@2023-06-05', 'u85_b7@2024-01-02', 'u85_b7@2024-07-01', 'u85_b7@2025-01-02', 'u85_b7@2025-07-01', 'u85_b10@2022-12-20', 'u85_b10@2023-06-05', 'u85_b10@2024-01-02', 'u85_b10@2024-07-01', 'u85_b10@2025-01-02', 'u85_b10@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.50
PM_ZONA_REL = 74.0 / 85.0
PM_MIN = 60.0
PESO = 0.995
ANCHO_ALTO = 0.30


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    regla, fecha = p.d.split('@')
    umbral_txt, banda_txt = regla.split('_')
    umbral = int(umbral_txt[1:]) / 100
    pos = _posicion(e)
    # Con el precio abajo en el rango visto (posición hasta el umbral) la banda es angosta; arriba, ancha.
    ancho = int(banda_txt[1:]) / 100 if (pos is not None and pos <= umbral) else ANCHO_ALTO
    pm = p.perdida_max
    # El precio está en la mitad de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = max(PM_MIN, pm * PM_ZONA_REL)
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
