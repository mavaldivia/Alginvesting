# Zona de 30 % de arriba del rango visto y espera de 35 % de la ganadora de H034; solo cambia la pérdida máxima de la zona.
OPCIONES = ['z30_p40_e35', 'z30_p45_e35']

HIPOTESIS = {
    'id': 'H048',
    'activo': 'NVDA',
    'compara_con': 'H034',
    'cambio': 'El nivel de riesgo sube de 14 a 40 (el cupo de OA pasa de 0,99 a 1,9 veces la cuenta dividida por la pérdida máxima, que con 65 USD de pérdida máxima y 3.000 USD de cuenta son 87 OA contra 45) y, con el cupo más suelto, A y Δ, que se fijaron con el cupo de 0,99, se abren: A de 6, 6,5, 7, 7,5 u 8 USD y Δ de 2, 3 o 4 días, con la pérdida máxima de la zona de arriba del rango visto en 40 o 45 USD. Ejemplo: con el rango visto entre 100 y 200 USD y el precio en 180 (80 % del rango, dentro del 30 % de arriba), la pérdida máxima es de 40 USD; con el precio en 140 es de 65 USD. Son 5 A, 3 Δ y 2 pérdidas de zona: 30 combinaciones y 68 semillas, 2.040 corridas. Lo demás es la ganadora de H034 (3,324): espera de 35 % del rango visto antes de poner niveles, 250 niveles al azar con el 80 % en la banda de 6 % bajo el precio y el resto parejo, factor_B de 0,7, pérdida máxima de 65 USD fuera de la zona de 30 % de arriba y sin la regla del RSI de 14 horas (que H034 no usó en su ganadora). Los datos llegan al 2026-12-29.',
    'mecanismo': 'En NVDA el nivel de riesgo se subió una vez, a 25 en H016, y con la misma combinación y las mismas semillas dio 3,138 contra 2,842 con 14 (+0,30, con peor caída de 40,3 % contra 45,3 %); desde H018 volvió a 14 por el techo de la plata real y no se reabrió con la forma de hoy (H034). Comprobación antes de formular (ganadora de H034: sin RSI, A de 6 USD, Δ de 2 días, 250 niveles, zona de 30 % con 40 USD; promedio de 8 semillas, valor final y peor caída, ninguna cuenta hundida): con nivel 14 37.483 USD y 48 %; con 20, 25, 30 y 40 da 38.160 (45 %), 38.369 (45 %), 38.521 (44 %) y 38.731 (44 %); con 55, 70 y 100 da 38.833, 38.841 y 38.841 (43 a 44 %), o sea que el cupo deja de limitar desde el nivel 55 y el beneficio de soltarlo es de 3,6 % de valor final y 4 a 5 puntos menos de caída. Con el cupo suelto (nivel 55) la pérdida máxima de fuera de la zona de 30, 40, 50, 65, 80 y 100 USD da 29.037 (57 %), 33.197, 36.667, 38.833, 38.761 y 38.562 (44 %): la meseta de 65 a 80 USD sigue igual, o sea que 65 USD no era un efecto del cupo. Con nivel 40 (4 semillas) la ganadora de H034 da 38.811 USD y 43 %; con zona de 25 y 35 % 37.118 y 36.775, con 30, 35, 45 y 50 USD dentro de la zona 25.854, 30.670, 38.640 y 36.153, y con espera de 30 y 40 % 33.341 (45 %): la zona de 30 %, 40 USD y la espera de 35 % siguen siendo el máximo. En cambio con A y Δ (6 semillas, nivel 40) A de 6,5 y 7,5 USD con Δ de 2 días da 39.119 (38 %) y 39.128 USD (36 %) contra 38.787 (44 %) con 6 USD, y con Δ de 3 días la caída queda en 36 a 41 % con 35.722 a 37.533 USD y con 4 días 34.433 a 36.174 USD (36 a 38 %): hay una baja de caída de 6 a 8 puntos con A de 6,5 a 7,5 que con el cupo de 0,99 no estaba. Son pocas semillas por celda y cada número es un indicio y no una medida. Una advertencia: con la forma de las seis partidas de H047 (banda de 15 %, A de 7,5 USD, Δ de 14 días) subir el nivel no es gratis: con 14 ya se hunden 2 de 3 semillas de la partida del 2024-07-01 y las 3 de la del 2025-01-02, y con 20 se hunden las tres semillas de las partidas del 2024-01-02, 2024-07-01 y 2025-01-02. La forma de H034 no usa partidas, parte con la espera de 35 % del rango visto, y por eso no mide esas partidas; los números de arriba son de un solo camino de partida.',
    'comprobacion': 'El control es la ganadora de H034 (A de 6 USD, Δ de 2 días, 40 USD en la zona de 30 %, espera de 35 %: 3,324, con 3,342 de promedio de 60 semillas) con nivel 40 en vez de 14; está dentro de la grilla. Cuenta como mejora una combinación con puntaje sobre 3,324 y 12 compras al año o más. Mirar el promedio por A (6 a 8 USD), por Δ (2, 3 y 4 días) y por pérdida de zona (40 y 45 USD), el valor final, la peor caída, el máximo de OA y las cuentas hundidas (valor final bajo 3.000 USD) contra el control. Si el control queda sobre 3,324 con 60 semillas, esa parte de la mejora es del nivel de riesgo y no de A ni de Δ; si gana una A de 6,5 a 7,5 con Δ de 2 días, la baja de caída viene de A y no del cupo. Si la ganadora está en un borde de A (6 u 8 USD), de Δ (2 o 4 días) o de la pérdida de zona (40 o 45 USD), la siguiente lo pasa. Esta hipótesis pasa el techo de 14 de la plata real (nivel 40): si gana, la mejor de NVDA queda con nivel 40 y la decisión de operar con ese nivel es de Mauricio.',
    'nivel_riesgo': 40,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 6, 6,5, 7, 7,5 u 8 USD', 'inicial': 6.0, 'rango': (6.0, 8.0), 'opciones': [6.0, 6.5, 7.0, 7.5, 8.0]},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD; baja a 40 o 45 USD (la de d) en la zona de 30 % de arriba del rango visto', 'inicial': 65.0, 'rango': (40.0, 65.0)},
        'delta_h': {'regla': 'Cada 2, 3 o 4 días', 'inicial': 48.0, 'rango': (48.0, 96.0), 'opciones': [48.0, 72.0, 96.0]},
        'd': {'regla': 'Pérdida máxima de la zona de arriba: "z30_p40_e35" es pérdida máxima de 40 USD con el precio en el 30 % de arriba del rango visto y espera de 35 % del rango visto antes de poner niveles; '
                       'niveles al azar con el 80 % en la banda del 6 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 68, 'opciones': OPCIONES},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO = 0.8
ANCHO = 0.06


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    z_txt, m_txt, e_txt = p.d.split('_')
    zona = int(z_txt[1:]) / 100
    espera = int(e_txt[1:]) / 100
    pos = _posicion(e)
    pm = float(m_txt[1:]) if (pos is not None and pos >= 1.0 - zona) else p.perdida_max
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < espera):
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
