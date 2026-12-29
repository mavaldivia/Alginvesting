import pandas as pd

HIPOTESIS = {
    'id': 'H042',
    'activo': 'AMZN',
    'compara_con': 'H030',
    'cambio': 'El nivel de riesgo pasa de 14 (tope de OA de 0,99 veces la cuenta) a 20 (1,20 veces), con la banda de 6 o 7 % bajo el precio y la pérdida máxima base de 80, 85 o 90 USD (dentro de la mitad de arriba del rango visto vale 74/85 de ese valor), partiendo el 2022-12-20. Son 6 combinaciones con 334 semillas (2.004 corridas). '
              'Lo demás es la ganadora de H030: 99,5 % de los niveles en la banda y el resto parejo, 250 niveles al azar, A en 15 USD, factor_B en 0,1 y Δ de 3 días.',
    'mecanismo': 'Las últimas ocho hipótesis (H034 a H041) movieron A, Δ, la pérdida máxima, la banda y la fecha de partida alrededor de la ganadora de H030 y ninguna la superó: H041 dio 9,636 y mostró que A de 15 USD es un máximo (bajo 15 se hunde la partida del 2024-01-02, sobre 15,5 baja la de 2022). Ese camino está agotado. '
                 'El nivel de riesgo solo se movió una vez: de 10 a 14 en H023 sumó 0,46 de puntaje a cambio de 1,3 puntos más de caída, y no se probó sobre 14. El tope de OA es fracción x cuenta / pérdida máxima. Con 3.000 USD y 85 USD de pérdida máxima son 34 OA con nivel 14 (0,99) y 42 con nivel 20 (1,20); con 20.000 USD, 232 y 282. O sea que el tope manda mientras la cuenta es chica y crece, que es justo cuando se arma el capital de 2023 y 2024, y deja de mandar cuando la cuenta pasa los 25.000 USD y las 250 OE (la mejor llegó a 278 OA a la vez). '
                 'Una cuenta que parte con más OA compra más en la primera caída, y eso puede subir el valor final y también la peor caída (pesa la mitad en el puntaje). En AMZN no se quemó ninguna cuenta con nivel 14 en H023, H024, H025, H027 ni H028, así que hay espacio para probar. '
                 'Se cruza con la pérdida máxima (80, 85 y 90 USD) porque está dentro de la cuenta del tope: con más fracción, una pérdida máxima menor da más OA aún, y puede que el punto de 85 USD (meseta de 84 a 86 en H040) se corra. La banda de 7 % va de control: fue la más robusta entre fechas de partida. No se sabe cuánto de esto es suerte del camino de precios: es un solo camino y la partida es la de 2022-12-20 elegida mirando ese año. '
                 'El techo de 14 es para la plata real; esta hipótesis es de búsqueda, y si la mejor pasa de 14 el análisis lo dice.',
    'comprobacion': 'El control es H030 (9,829; 47.045 USD, peor caída de 54,2 %; promedio de 45 semillas 9,907) con nivel 14: es la combinación de banda de 6 %, pérdida máxima de 85 USD y partida del 2022-12-20, que aquí corre con nivel 20. Cuenta como mejora una combinación con puntaje sobre 9,829 y 12 compras al año o más. '
                    'Mirar el valor final y la peor caída de la ganadora contra H030, el máximo de OA a la vez, el resultado de 2023 y 2024 (donde el tope debería pesar), las cuentas quemadas y el promedio por pérdida máxima y por banda. '
                    'Si el valor final sube y la caída sube más de lo que ganó el puntaje, el nivel 20 no sirve para AMZN; si sube y la caída casi no se mueve, la siguiente hipótesis prueba 26 o más. Si la pérdida máxima ganadora queda en 80 o 90 USD, es un borde de lo probado y la siguiente lo pasa.',
    'nivel_riesgo': 20,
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
