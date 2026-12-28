HIPOTESIS = {
    'id': 'H023',
    'activo': 'AMZN',
    'compara_con': 'H022',
    'cambio': 'Se sube el nivel de riesgo de 10 a 14 (el techo de la plata real), o sea un tope de OA de 0,99 en vez de 0,85 veces la cuenta, y se cruza con '
              'la pérdida máxima, que fija ese tope: 85, 95 o 110 USD con el precio en la mitad de arriba del rango visto y 95 o 120 USD fuera. '
              'Además A en 14 o 15 USD y factor_B en 0,1 o 0,2 (24 combinaciones). Lo demás es la ganadora de H022: espera de 100 % antes de poner '
              'niveles, Δ de 3 días y 250 niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo. Cada combinación corre '
              '24 semillas (576 corridas).',
    'mecanismo': 'En la mejor corrida de H022 las OA llegan al tope de OA en el 19,5 % de las horas y están sobre el 90 % del tope en el 32,1 %; la '
                 'pérdida máxima vale 85 USD el 74,3 % del tiempo (el precio está en la mitad de arriba del rango visto). Su peor caída, del '
                 '2025-02-04 al 2025-04-21 (de 15.282 a 7.932 USD), pasa con 30 OA al principio y 124 al final, con el precio en 165,4 USD y un tope '
                 'de 79: las OA ya compradas quedan sobre el tope porque este baja cuando cae la cuenta. El tope es floor(fracción x cuenta / '
                 'pérdida máxima), con fracción de 0,85 con nivel 10 y 0,99 con nivel 14. Ejemplo con la cuenta en 9.231 USD (la mediana de esa '
                 'corrida) y pérdida máxima de 85 USD: el tope es 92 con nivel 10 y 107 con nivel 14; con pérdida máxima de 100 USD y nivel 14 es '
                 '91, o sea que subir la pérdida máxima compensa el nivel. Más tope compra más y también deja más OA en una caída: en GOOGL '
                 'y MSFT subir de 10 a 14 no cambió el puntaje y en TSLA subir de 5 a 8 lo subió poco con más caída; en AMZN no se probó el nivel 14 (solo 5 en '
                 'H015). No se sabe si el corte de pérdida (la pérdida máxima como stop) conviene más ancho o más angosto aparte del tope.',
    'comprobacion': 'La combinación de A en 15 USD, factor_B en 0,1, pérdida máxima de 95 USD fuera y de 85 USD dentro es la de H022 pero con nivel 14 en '
                    'vez de 10: la de nivel 10 dio 6,719 (33.410 USD, peor caída de 48,1 %, promedio por semilla de 6,817). Cuenta como mejora una '
                    'combinación con puntaje sobre 6,719 y 12 compras al año o más. Mirar el promedio por pérdida máxima de dentro (85, 95 y 110): '
                    'si 85 gana con nivel 14 el tope extra ayuda; si 95 o 110 ganan, lo que ayuda es menos tope o un stop más ancho. Mirar la peor '
                    'caída (pesa la mitad en el puntaje), el máximo de OA, las corridas quemadas y el resultado por año (2022 en 0, 2023 en +3.447 USD en '
                    'H022). Si la ganadora queda en un borde (85 o 110 USD dentro, 95 o 120 fuera, A de 14 o de 15, factor_B de 0,1 o de 0,2) la '
                    'siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A fijo de 14 o 15 USD', 'inicial': 15.0, 'rango': (14.0, 15.0), 'opciones': [14.0, 15.0]},
        'factor_b': {'regla': 'factor_B de 0,1 o 0,2', 'inicial': 0.1, 'rango': (0.1, 0.2), 'opciones': [0.1, 0.2]},
        'perdida_max': {'regla': 'Pérdida máxima de 95 o 120 USD fuera de la mitad de arriba del rango visto; dentro vale 85, 95 o 110 USD (va en la '
                                 'etiqueta d)',
                        'inicial': 95.0, 'rango': (85.0, 120.0), 'opciones': [95.0, 120.0]},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Pérdida máxima de dentro de la zona: "z85" es 85 USD con el precio en la mitad de arriba del rango visto. Espera de 100 % antes '
                       'de poner niveles y niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 24, 'opciones': ['z85', 'z95', 'z110']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.10
PESO = 0.8
ZONA = 0.50
ESPERA = 1.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    pm = p.perdida_max
    pm_zona = float(p.d[1:])
    # El precio está en la mitad de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = pm_zona
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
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
