import pandas as pd

HIPOTESIS = {
    'id': 'H043',
    'activo': 'AMZN',
    'compara_con': 'H042',
    'cambio': 'El nivel de riesgo pasa de 20 (tope de OA de 1,20 veces la cuenta) a 30 (1,55 veces), con la misma grilla de H042: banda de 6 o 7 % bajo el precio y pérdida máxima base de 80, 85 o 90 USD (dentro de la mitad de arriba del rango visto vale 74/85 de ese valor), partiendo el 2022-12-20. Son 6 combinaciones con 334 semillas (2.004 corridas), las mismas semillas de H042. Lo demás es H042: 99,5 % de los niveles en la banda y el resto parejo, 250 niveles al azar, A en 15 USD, factor_B en 0,1 y Δ de 3 días. Los datos llegan ahora al 2026-12-29 (H042 corrió hasta el 12-22).',
    'mecanismo': 'H042 subió el nivel de 14 a 20 y pasó a ser la mejor: 48.069 USD contra 47.045 de H030 (+1.024) y la peor caída bajó de 54,2 a 52,0 %, así que con la fracción de 1,20 el valor final subió y la caída no. Con 20 no se hundió ninguna cuenta (0 % quemadas en las 2.004 corridas) y las OA a la vez llegaron a 257. En H042 quedó dicho que si pasaba eso la siguiente probaba 26 o más; se pasa a 30 (1,5 veces el borde) para que el paso se note y no quede dentro del ruido: la fracción del tope es 0,5 + 3,5 x nivel / 100, o sea 1,55. Con 3.000 USD y 85 USD de pérdida máxima el tope son 54 OA contra 42 con nivel 20 (con 20.000 USD, 365 contra 282). Mientras la cuenta es chica el tope manda; cuando pasa unos 25.000 USD, las 250 OE de la banda mandan y el nivel casi no pesa, así que el efecto debería estar en 2023 y 2024, que es cuando se arma el capital (+6.681 y +12.404 USD en H042). Lo que no se sabe es si más OA ahí es más valor final o solo más caída: en H023 (nivel 10 a 14) sumó 0,46 de puntaje y 1,3 puntos de caída, y acá la caída ya es de 52 %. Se mantienen la banda y la pérdida máxima de H042 y las mismas semillas, así el cambio se compara OA contra OA con la misma suerte de niveles. El control no está dentro de esta tanda, porque el nivel es uno por hipótesis: la comparación con H042 mezcla el nivel con tres sesiones más de datos (12-23, 12-24 y 12-28; 2026 pesó +16.638 USD de los 48.069). Si el valor final cambia unos pocos por ciento, no se puede separar de los datos; si cambia más, es el nivel. El techo de 14 es para la plata real: esta hipótesis es de búsqueda y el análisis dice cuánto pasa de ese techo. Un solo camino de precios.',
    'comprobacion': 'El control es H042 (10,178; 48.069 USD, peor caída de 52,0 %; promedio de 334 semillas 10,201), con nivel 20 y datos hasta el 12-22: es la misma combinación (banda de 6 %, pérdida máxima de 85 USD y partida del 2022-12-20) con nivel 30 y los datos nuevos. Cuenta como mejora una combinación con puntaje sobre 10,178 y 12 compras al año o más. Mirar el valor final y la peor caída de la ganadora contra H042, el máximo de OA a la vez, 2023 y 2024, las cuentas quemadas y el promedio por pérdida máxima y por banda. Si el valor final sube y la caída casi no se mueve, la siguiente prueba 40 o más; si la caída sube más de lo que ganó el puntaje, el máximo está entre 20 y 30 y la siguiente prueba 24 a 26. Si la pérdida máxima ganadora queda en 80 o 90 USD, es un borde de lo probado y la siguiente lo pasa.',
    'nivel_riesgo': 30,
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
