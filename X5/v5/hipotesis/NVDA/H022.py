HIPOTESIS = {
    'id': 'H022',
    'activo': 'NVDA',
    'compara_con': 'H021',
    'cambio': 'A deja de ser fijo y depende de cuánto cayó la cuenta desde su máximo (drawdown): cuando la cuenta está 10 o 20 % bajo su máximo, A pasa a 5 o '
              '10 USD (con 0 no cambia, es el control). Se cruza con A base de 7 u 8 USD y con la pérdida máxima de fuera del 30 % de arriba del rango '
              'visto, 65 u 80 USD (20 combinaciones). Lo demás es la ganadora de H021: espera de 35 %, Δ de 2 días, factor_B en 0,7, '
              'pérdida máxima de 45 USD dentro de la zona de arriba, nivel de riesgo 14 y 250 niveles al azar con el 80 % en la banda del '
              '8 % bajo el precio y el 20 % parejo. Cada combinación corre 28 semillas (560 corridas).',
    'mecanismo': 'En la ganadora de H021 (3,088; 33.473 USD, peor caída de 46,0 %) las dos caídas grandes de la cuenta son julio-agosto de 2024 y abril de '
                 '2025. Del 2024-07-09 al 2024-08-05 la cuenta pasa de 13.089 a 7.072 USD con el precio de 132,4 a 93,0: las OA suben de 93 '
                 'a 195, o sea que durante la caída se compraron unas 100 OA más, y el tope de OA bajó de 287 a 108 porque depende de la '
                 'cuenta. El 2025-04-08 hay 199 OA con la cuenta en 14.132 USD. La idea es que la distancia mínima entre un nivel y el precio '
                 'es A, y con una A más grande se compra menos seguido en una caída (menos OA atrapadas); con una A más chica se compra '
                 'más y se sale antes. No se sabe cuál de las dos direcciones sirve en NVDA: en H017 A de 10, 12 y 15 USD fijos daba 1,61, '
                 '1,08 y 0,09 contra 2,36 con 8 USD, así que subir A siempre es malo, pero subirla solo en la caída no se probó. En ETHUSD '
                 'un freno por caída de la cuenta apagaba la política porque la cuenta no volvía a su máximo; aquí A solo cambia, no se '
                 'deja de comprar, y vuelve a su valor base al recuperar. La política ve la cuenta al cierre de la hora anterior, así que '
                 'una caída dentro de un día no se alcanza a ver.',
    'comprobacion': 'La combinación de control (sin cambio de A), A base de 7 USD y pérdida máxima de 65 USD es la ganadora de H021 otra vez (promedio '
                    'de 3,112 por semilla con 28 semillas, 33.473 USD, peor caída de 46,0 %, puntaje 3,088): tiene que dar lo mismo. Cuenta como '
                    'mejora una combinación con puntaje sobre 3,088 (la mejor de NVDA con nivel 14 o menos); sobre 3,136 es mejor que la de '
                    'H016, que usó nivel 25. Con 12 compras al año o más; las que no operan quedan como "sin operar". Mirar el promedio por '
                    'regla de A: si 5 USD sube y 10 USD baja (o al revés) la dirección importa; si las dos bajan, cambiar A con la caída no '
                    'sirve. Mirar la peor caída (pesa la mitad en el puntaje), el máximo de OA y el resultado por año. Si la ganadora queda en un '
                    'borde (A de 5 o de 10 en la caída, drawdown de 10 o de 20 %, A base de 7 o de 8) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A base de 7 u 8 USD; con la cuenta en caída pasa al valor de la etiqueta d', 'inicial': 7.0, 'rango': (5.0, 10.0),
              'opciones': [7.0, 8.0]},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 u 80 USD fuera del 30 % de arriba del rango visto; dentro vale 45 USD',
                        'inicial': 65.0, 'rango': (45.0, 80.0), 'opciones': [65.0, 80.0]},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Regla de A según la caída de la cuenta: "dd20_10" es A en 10 USD cuando la cuenta está 20 % o más bajo su máximo; '
                       '"dd0_0" no cambia A. Espera de 35 % antes de poner niveles y niveles al azar con el 80 % en la banda del 8 % bajo el '
                       'precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 28, 'opciones': ['dd0_0', 'dd10_5', 'dd10_10', 'dd20_5', 'dd20_10']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.08
PESO = 0.8
PM_ZONA = 45.0
ZONA = 0.30
ESPERA = 0.35


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    dd_txt, a_dd = p.d.split('_')
    umbral = int(dd_txt[2:]) / 100
    # La cuenta está al menos `umbral` bajo su máximo (el drawdown sale del cierre de la hora anterior).
    a = float(a_dd) if umbral > 0 and e.drawdown >= umbral else p.a
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en el 30 % de arriba del rango visto (posición desde 0,70).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = PM_ZONA
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(a=a, perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, a=a, perdida_max=pm)
