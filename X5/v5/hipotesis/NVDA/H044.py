import pandas as pd

HIPOTESIS = {
    'id': 'H044',
    'activo': 'NVDA',
    'compara_con': 'H043',
    'cambio': 'Con la banda de 100 % bajo el precio de H043 (99 % de los niveles en ella y el resto parejo), 250 niveles y factor_B de 0,7, el reloj de los niveles pasa de 14 días (el valor más largo de H043) a 14, 21, 28 y 35 días, con A de 7,5, 9 y 12 USD y pérdida máxima de 65 o 100 USD (40 USD en la zona de 30 % de arriba del rango visto, como en H043), en las seis partidas de H043 (2022-01-24, 2023-09-01, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Son 144 combinaciones con 10 semillas (1.440 corridas). Lo demás es lo de H043: espera de 35 % del rango visto y nivel de riesgo 14.',
    'mecanismo': 'En H043 la ganadora (A de 7,5 USD, Δ de 14 días, partida del 2022-01-24) quedó en el borde de arriba de Δ, y los promedios por Δ de 2, 4, 7 y 14 días fueron 0,396, 0,411, 0,402 y 0,468. Falta ver si Δ más largo sigue subiendo o si 14 días ya es una meseta. Antes de formular esta hipótesis se miró con dos semillas (la 0 y la 3; valor final en USD y peor caída, pérdida máxima de 65 USD, partidas del 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01). Con A de 7,5 USD y Δ de 14 días: 7.489 y 21 % (5.270 y 16 %), 6.546 y 27 % (5.055 y 16 %), 6.368 y 25 % (5.217 y 19 %) y 4.619 y 32 % (3.632 y 22 %). Con Δ de 21 días: 6.905 y 25 % (5.340 y 16 %), 6.548 y 24 % (5.728 y 17 %), 6.188 y 22 % (4.822 y 21 %) y 3.867 y 41 % (3.590 y 23 %); con 28 días: 7.196 y 25 % (6.148 y 18 %), 5.725 y 28 % (4.940 y 17 %), 5.804 y 29 % (5.103 y 20 %) y 3.928 y 37 % (3.646 y 21 %); con 35 días: 6.878 y 26 % (4.979 y 22 %), 6.659 y 25 % (5.665 y 17 %), 5.320 y 33 % (4.669 y 23 %) y 4.234 y 30 % (3.816 y 28 %). Con A de 9 USD y Δ de 21, 28 y 35 días la partida del 2025-07-01 queda en 3.811, 3.616 y 3.789 USD con caída de 42, 43 y 37 % en una semilla (3.289, 3.220 y 3.597 y 29, 29 y 27 % en la otra). Con A de 12 USD y Δ de 14 días: 6.315 y 27 % (5.230 y 18 %), 5.302 y 34 % (4.619 y 20 %), 5.689 y 30 % (4.527 y 19 %) y 3.315 y 45 % (3.441 y 26 %). Con pérdida máxima de 100 USD en lugar de 65 (A de 9 USD y Δ de 2 días) los valores son los mismos o casi: 6.766 y 23 %, 5.435 y 24 %, 5.166 y 36 % y 4.426 y 22 % contra 6.766 y 23 %, 5.338 y 24 %, 5.166 y 36 % y 4.535 y 22 % con 65 USD (primera semilla). Con dos semillas cada número es un indicio y no una medida. Lo que se ve es que Δ de 21 a 35 días no sube el valor final sobre el de 14 días (salvo en la partida del 2024-07-01 con 35 días, 6.659 contra 6.546 USD en una semilla) y que A de 12 USD deja la partida del 2025-07-01 más baja y con más caída (3.315 y 45 % contra 4.619 y 32 % con 7,5 USD). Además se miró OA por OA una corrida (A de 9 USD, Δ de 2 días, partida del 2025-01-02, semilla 0): 531 compras y 501 cierres, 21 por pérdida máxima (-846 USD, promedio de -40,3) y 480 por trailing stop (+5.013 USD, promedio de +10,4); el valor de la cuenta pasa de 3.000 USD a 2.591 a fines de enero, 2.553 a fines de marzo, 3.785 a fines de mayo y 6.245 al final. En marzo y abril del 2025 hay en promedio 50 OA abiertas con un cupo de OA de 67,0 y 38,7, y las OE bajan de unas 200 a 25 en abril: una lectura posible, no medida, es que el tope de OA frena las compras nuevas mientras las OA viejas siguen abiertas con el precio abajo. No se sabe cuánto de esto cambia con Δ; es una sola corrida.',
    'comprobacion': 'El control es H043 (0,818; la mejor combinación es A de 7,5 USD, Δ de 14 días y partida del 2022-01-24; por partida 0,725, 0,628, 0,540, 0,378, 0,160 y 0,085) y la mejor de NVDA, H034 (3,324, que vale solo con la partida del 2022). Cuenta como mejora una combinación con puntaje sobre 3,324 y 12 compras al año o más. Mirar el promedio por Δ (14, 21, 28 y 35 días), por A (7,5, 9 y 12 USD) y por pérdida máxima (65 y 100 USD), el promedio por partida, las corridas quemadas, el valor final y la peor caída (pesa la mitad). Si el promedio por Δ de 21, 28 y 35 días no pasa de 0,47 (el de 14 días en H043) y la caída de las partidas tardías sube, el reloj largo es una meseta y 14 días queda como el valor; si 100 USD de pérdida máxima da el mismo promedio que 65 USD, la pérdida máxima no pesa en esta forma. Si la ganadora queda en un borde (Δ de 35 días, A de 12 USD), la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 7,5, 9 o 12 USD', 'inicial': 9.0, 'rango': (7.5, 12.0), 'opciones': [7.5, 9.0, 12.0]},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 o 100 USD; baja a 40 USD en la zona de 30 % de arriba del rango visto',
                        'inicial': 65.0, 'rango': (40.0, 100.0), 'opciones': [65.0, 100.0]},
        'delta_h': {'regla': 'Cada 14, 21, 28 o 35 días', 'inicial': 336.0, 'rango': (336.0, 840.0), 'opciones': [336.0, 504.0, 672.0, 840.0]},
        'd': {'regla': 'Fecha de partida: "sin@2024-07-01" es sin poner niveles hasta el 2024-07-01, además de la espera de 35 % del rango visto. '
                       'Los niveles son al azar, con el 99 % en la banda de 100 % bajo el precio y el 1 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['sin@2022-01-24', 'sin@2023-09-01', 'sin@2024-01-02', 'sin@2024-07-01', 'sin@2025-01-02', 'sin@2025-07-01']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO = 0.99
ANCHO = 1.0
ZONA = 0.30
PM_ZONA = 40.0
ESPERA = 0.35


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    pm = PM_ZONA if (pos is not None and pos >= 1.0 - ZONA) else p.perdida_max
    fecha = p.d.split('@')[1]
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or e.ts < pd.Timestamp(fecha) or (not e.niveles and ancho_rango < ESPERA):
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
