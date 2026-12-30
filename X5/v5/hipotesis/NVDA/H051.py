# La ganadora de H050 (banda de 6,5 % con 92 % de los niveles, segunda banda de 1,0 % del peso hasta el 100 % del ancho de la principal, zona de 30 % de arriba
# con pérdida máxima de 40 USD y espera de 35 %) con A por posición del precio: a, A en décimas de USD mientras el precio esté bajo el k % del rango visto ('a60' es 6,0 USD);
# desde ahí A es el de siempre (7,5 USD). 'a75_k50' es el control (A de 7,5 USD siempre).
BASE = 'z30_p40_e35_w65_f92_s10_m100'
OPCIONES = [BASE + '_a75_k50'] + [BASE + '_a%d_k%d' % (a, k) for a in (60, 65, 70) for k in (70, 75, 80, 85, 90)]

HIPOTESIS = {
    'id': 'H051',
    'activo': 'NVDA',
    'compara_con': 'H050',
    'cambio': 'A, fijo en 7,5 USD, pasa a valer 6,0, 6,5 o 7,0 USD mientras el precio esté bajo el 70, 75, 80, 85 o 90 % del rango visto (la posición del precio entre el mínimo y el máximo visto) y 7,5 USD desde ahí, con un control de 7,5 USD siempre. Ejemplo: con el mínimo visto en 90 USD y el máximo en 130 USD, el 75 % es 120 USD; con el precio en 110 USD y A de 6,5 USD, la primera OE queda a 6,5 USD bajo el precio (5,9 %) y no a 7,5 USD (6,8 %), o sea que compra un poco más cerca mientras el precio no esté en lo alto del rango; con el precio en 125 USD vale 7,5 USD. Son 16 combinaciones con 126 semillas, 2.016 corridas. Lo demás es H050: banda de 6,5 % con 92 % de los niveles, segunda banda de 1,0 % del peso hasta el 100 % del ancho de la principal, nivel de riesgo 40, factor_B de 0,7, pérdida máxima de 65 USD (40 USD en el 30 % de arriba del rango visto), espera de 35 % del rango visto y Δ de 2 días.',
    'mecanismo': 'En NVDA H050 (4,302; 42.992 USD, caída de 35,5 %) subió con la segunda banda, que dio 4,316 de puntaje promedio por semilla con 1,0 % del peso contra 4,16 de H049 sin segunda banda; las combinaciones vecinas (1,5 y 2,0 % con 80 y 100 % de profundidad) dan de 4,29 a 4,30, o sea que la forma de los niveles quedó plana. Antes de formular se midió con 16 semillas la ganadora de H050 y A distinto según la posición del precio (valor final promedio en USD y peor caída): control de 7,5 USD siempre 42.678 y 38,3 %; con A de 6,0, 6,5 y 7,0 USD bajo el 75 % del rango: 44.555 y 37,9 %, 43.994 y 37,9 % y 43.284 y 38,2 %; bajo el 85 %: 44.772 y 40,6 %, 44.686 y 37,8 % y 43.690 y 37,9 %; bajo el 60 %: 42.714, 42.680 y 42.675 USD con 38,3 % (no cambia, porque el precio casi siempre está sobre el 60 %); bajo el 95 %: 41.886 y 42,2 %, 42.535 y 40,0 % y 41.640 y 41,3 %. Con A de 5,0 y 5,5 USD bajo el 60 % da 41.244 y 46,0 % y 40.649 y 41,6 %, o sea que 6,0 es el borde de abajo. Con A más grande o más chico con el precio arriba: A de 9,0 USD arriba da 32.799 USD y 46,1 % y A de 6,0 USD arriba da 40.110 USD y 47,5 %, así que arriba queda 7,5 USD. En puntaje de la ficha (0,33 por valor final sobre 3.000 USD menos 1,35 por la peor caída) son 4,25 con el control y de 4,40 a 4,47 con A de 6,0 a 6,5 USD bajo el 75 a 85 % del rango. El resto sigue en su máximo: factor_B de 0,85 o 1 con el precio arriba da 35.681 a 38.950 USD contra 42.678 con 0,7; factor_B de 0,55 abajo da de 40.073 a 43.763 USD según la posición; el nivel de riesgo de 30 a 100 da lo mismo que 40 (de 41.909 a 42.049 USD), y la pérdida de 40 USD en la zona alta, la zona de 30 % y la espera de 35 % son picos de H049. Son 16 semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es la ganadora de H050 con A de 7,5 USD siempre (puntaje 4,316 con 138 semillas), con los mismos datos. Cuenta como mejora una combinación con puntaje sobre 4,302 y 12 compras al año o más; la mejora esperada de la medida previa es de 0,1 a 0,2. Con 126 semillas el error del promedio es de unos 0,03 de puntaje, así que una diferencia de más de 0,08 sobre el control se toma como real; menos que eso es parte de la meseta. Mirar el promedio por A de abajo (6,0, 6,5 y 7,0 USD) y por posición (70 a 90 %), el valor final, la peor caída y el desvío entre semillas contra el control. Si la ganadora queda en A de 6,0 USD o en la posición de 90 %, la siguiente pasa ese borde (A de 5,5 solo si no sube la caída; la medida previa dice que 5,0 y 5,5 bajan el valor); si queda en 6,5 a 7,0 USD con 75 a 85 %, A por posición es parte de la meseta y NVDA no tiene más palancas de este tipo.',
    'nivel_riesgo': 40,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 7,5 USD; baja a 6,0, 6,5 o 7,0 USD (el de d) mientras el precio esté bajo el k % del rango visto', 'inicial': 7.5, 'rango': (6.0, 7.5)},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD; baja a 40 o 45 USD (la de d) en la zona de 30 % de arriba del rango visto', 'inicial': 65.0, 'rango': (40.0, 65.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': ('Pérdida máxima de la zona, espera, ancho y peso de la banda, segunda banda y A por posición: "z30_p40_e35_w65_f92_s10_m100_a65_k80" es pérdida máxima de 40 USD con el precio en el 30 % de arriba del rango visto, '
                       'espera de 35 % del rango visto antes de poner niveles y niveles al azar con el 92 % en la banda del 6,5 % bajo el precio, de ahí 1,0 % del peso total en una segunda banda justo bajo ella '
                       'que llega hacia abajo el 100 % del ancho de la principal, y A de 6,5 USD mientras el precio esté bajo el 80 % del rango visto (7,5 USD desde ahí)'),
              'azar': True, 'semilla': 0, 'semillas': 126, 'opciones': OPCIONES},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    z_txt, m_txt, e_txt, w_txt, f_txt, s_txt, q_txt, a_txt, k_txt = p.d.split('_')
    a_abajo = int(a_txt[1:]) / 10
    k = int(k_txt[1:]) / 100
    peso2 = int(s_txt[1:]) / 1000
    prof = int(q_txt[1:]) / 100
    ancho = int(w_txt[1:]) / 1000
    peso = int(f_txt[1:]) / 100
    zona = int(z_txt[1:]) / 100
    espera = int(e_txt[1:]) / 100
    pos = _posicion(e)
    pm = float(m_txt[1:]) if (pos is not None and pos >= 1.0 - zona) else p.perdida_max
    a = a_abajo if (pos is not None and pos < k) else p.a
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < espera):
        return Ajuste(perdida_max=pm, a=a)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    partes = [(peso - peso2, niv.tramo((1.0 - ancho) * e.precio, e.precio))]
    if peso2 > 0:
        partes.append((peso2, niv.tramo((1.0 - ancho * (1.0 + prof)) * e.precio, (1.0 - ancho) * e.precio)))
    forma = niv.mezcla(*partes, (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm, a=a)
