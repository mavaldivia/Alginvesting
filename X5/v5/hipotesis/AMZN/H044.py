import pandas as pd

HIPOTESIS = {
    'id': 'H044',
    'activo': 'AMZN',
    'compara_con': 'H043',
    'cambio': 'El nivel de riesgo pasa de 30 (tope de OA de 1,55 veces la cuenta) a 100, el máximo que acepta el revisor (4,0 veces), con la misma grilla de H042 y H043: banda de 6 o 7 % bajo el precio y pérdida máxima base de 80, 85 o 90 USD (dentro de la mitad de arriba del rango visto vale 74/85 de ese valor), partiendo el 2022-12-20. Son 6 combinaciones con 334 semillas (2.004 corridas), las mismas semillas de H042 y H043. Ejemplo: con la cuenta en 3.000 USD y pérdida máxima de 85 USD el tope de OA pasa de 54 (con nivel 30) a 141 (con nivel 100). Lo demás es H043: 99,5 % de los niveles en la banda y el resto parejo, 250 niveles al azar, A en 15 USD, factor_B en 0,1 y Δ de 3 días. Los datos llegan al 2026-12-29, igual que en H043, así que la comparación con H043 es directa.',
    'mecanismo': 'En AMZN el puntaje subió con cada paso del nivel de riesgo: 9,829 en H030 (nivel 14), 10,178 en H042 (nivel 20) y 10,689 en H043 (nivel 30, con tres sesiones más de datos), con la peor caída de 52,0 a 50,8 %. H043 quedó a la mitad de la escala (el revisor deja de 0 a 100) y no hay otro borde que pasar. Comprobación antes de formular (6 semillas, partida del 2022-12-20, pérdida máxima base de 85 USD; valor final promedio y peor caída promedio): con banda de 6 % nivel 30 49.290 USD y 52 %, nivel 45 50.225 y 52 %, nivel 60 50.791 y 49 %, nivel 80 51.754 y 47 %, nivel 100 52.154 y 47 %; con banda de 7 % nivel 30 49.766 y 49 %, 45 50.543 y 48 %, 60 51.717 y 46 %, 80 52.544 y 44 %, 100 52.559 y 44 %. O sea que el valor sube unos 2.500 USD y la caída baja 3 a 5 puntos entre nivel 30 y nivel 80, y de 80 a 100 casi no cambia: el tope de OA deja de apretar. Una lectura posible, no medida, es que con tope más alto las OA que se abren en las bajas no esperan un cupo y entran en los niveles más bajos, donde cierran con más margen. No se miró OA por OA. Son 6 semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es H043 con los mismos datos hasta el 2026-12-29, las mismas 6 combinaciones y las mismas 334 semillas (10,689; 50.150 USD; caída de 50,8 %). Cuenta como mejora una combinación con puntaje sobre 10,689 y 12 compras al año o más. Mirar el promedio por semilla y su error estándar contra el de H043 (con 334 semillas se distingue una diferencia de 0,05), por banda (6 y 7 %) y por pérdida máxima (80, 85 y 90 USD), la peor caída, el máximo de OA a la vez (H043: 274) y las cuentas hundidas y quemadas. Si el puntaje sube y las quemadas siguen en 0 %, el nivel de riesgo queda cerrado en el máximo y la siguiente hipótesis mueve otra cosa con él fijo; si sube la caída y no el valor, el óptimo está entre 30 y 100 y se afina de a poco. El nivel de 100 es el techo del revisor: no hay nada más alto que probar.',
    'nivel_riesgo': 100,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 15 USD', 'inicial': 15.0, 'rango': (15.0, 15.0)},
        'factor_b': {'regla': 'Siempre 0,1', 'inicial': 0.1, 'rango': (0.1, 0.1)},
        'perdida_max': {'regla': 'Pérdida máxima base de 80, 85 o 90 USD fuera de la mitad de arriba del rango visto; dentro vale 74/85 de ese valor, nunca bajo 60 USD',
                        'inicial': 85.0, 'rango': (60.0, 90.0), 'opciones': [80.0, 85.0, 90.0]},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Banda y fecha de partida: "p06@2022-12-20" es banda de 6 % bajo el precio, sin poner niveles hasta el 2022-12-20. '
                       'El 99,5 % de los niveles va en la banda y el resto parejo, al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 334, 'opciones': ['p06@2022-12-20', 'p07@2022-12-20']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.50
PM_ZONA_REL = 74.0 / 85.0
PM_MIN = 60.0
PESO = 0.995


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    banda_txt, fecha = p.d.split('@')
    ancho = int(banda_txt[1:]) / 100
    pos = _posicion(e)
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
