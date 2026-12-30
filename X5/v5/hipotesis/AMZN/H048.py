import pandas as pd

# La ganadora de H047 (banda de 6,0 %, 3,0 % del peso en la segunda banda hasta 11 %, 99,8 % de los niveles en las bandas) con el factor_B por posición del precio:
# l: factor_B con el precio abajo y h: con el precio arriba, en milésimas ('l100' es 0,100); z: desde qué % del rango visto cuenta como arriba. 'l100_h100' es el control (0,1 siempre).
REGLAS_D = ['p060_u030_q110_w998_l100_h100_z50@2022-12-20'] + [f'p060_u030_q110_w998_l{lo}_h{hi}_z{z}@2022-12-20' for lo in (50, 100) for hi in (150, 200, 250) for z in (75, 90, 95)]

HIPOTESIS = {
    'id': 'H048',
    'activo': 'AMZN',
    'compara_con': 'H047',
    'cambio': 'factor_B, que es 0,1 siempre desde H041, pasa a depender de dónde está el precio en el rango visto: 0,05 o 0,10 mientras el precio está abajo y 0,15, 0,20 o 0,25 cuando está desde el 75, 90 o 95 % del rango visto, cruzado con A de 15,25 o 15,5 USD (H047 llegó a 15,25, el borde de lo que se miró). Ejemplo: con A de 15,25 USD, el paso con que sube el trailing stop de una OA es de factor_B × A: con 0,1 son 1,5 USD; con el precio arriba en el rango y factor_B de 0,2 son 3,1 USD, o sea que protege las ganancias con un paso más grande justo donde el precio está más caro. Son 38 combinaciones (19 reglas de factor_B por 2 de A, una de las reglas es el control con 0,1 siempre) con 54 semillas, 2.052 corridas. Lo demás es H047: nivel de riesgo 100, 250 niveles al azar en una banda de 6,0 % con el 99,8 % de ellos en las bandas, una segunda banda de 3,0 % del peso hasta 11 % bajo el precio, pérdida máxima de 85 USD (74 USD en la mitad de arriba del rango visto), Δ de 3 días y partida del 2022-12-20.',
    'mecanismo': 'En AMZN H047 (11,810; 54.148 USD, caída de 42,0 %) dejó la forma de los niveles, A y la segunda banda en una meseta: sus 4 combinaciones de segunda banda y peso dan de 11,74 a 11,78 y A de 14,75, 15,00 y 15,25 USD da 11,72, 11,74 y 11,82. Antes de formular se midió con 16 semillas, partida del 2022-12-20, la ganadora de H047 con A de 15,25 USD y factor_B por posición (valor final promedio en USD y peor caída; factor_B abajo, factor_B arriba y desde qué % del rango): control de 0,10 siempre: 53.956 y 43,3 %; con 0,10 abajo y 0,20 arriba desde el 50, 75 y 90 %: 54.691 y 42,4 %, 54.567 y 42,3 % y 55.089 y 42,1 %; con 0,05 abajo y 0,20 arriba: 54.594 y 43,1 %, 54.610 y 42,8 % y 55.435 y 42,6 %; con 0,15 arriba y 0,10 abajo: 54.188, 54.149 y 54.126 USD; con 0,25 arriba y 0,10 abajo: 53.352, 53.890 y 54.649 USD con 43,1, 42,5 y 42,0 % de caída. O sea que factor_B de 0,20 arriba sube el valor final de 1 a 3 % y baja la caída de 1 a 1,5 puntos, y la mejor está en el borde de lo medido (desde el 90 % del rango), que se pasa con 95 %. Con 6 semillas y A de 15 USD, 0,3 o más arriba da 51.941 a 52.399 USD con 43 %, 0,5 da 46.169 y 49,4 % y 1 da 46.600 y 45,2 %, y 0,3 a 0,5 abajo con 0,1 arriba da 53.601 a 54.184 USD con 45 a 50 % de caída, o sea que no conviene salir de 0,05 a 0,25. El resto sigue en su máximo: Δ de 4 a 8 días da de 46.290 a 55.249 USD según la fase del reloj, con 53.660 y 43 % para 3 días; la pérdida máxima por valor de cuenta da de 50.749 a 53.781 USD; la partida del 2022-12-20 es la mejor de las tres fases del reloj de 3 días. Son 16 semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es la ganadora de H047 con A de 15,25 USD y factor_B de 0,10 siempre (puntaje 11,815 con 168 semillas en H047), con los mismos datos. Cuenta como mejora una combinación con puntaje sobre 11,810 y 12 compras al año o más; la mejora esperada de la medida previa es de 0,1 a 0,25. Con 54 semillas el error del promedio es de unos 0,055 de puntaje, así que una diferencia de más de 0,12 sobre el control se toma como real; menos que eso es parte de la meseta. Mirar el promedio por factor_B de abajo (0,05 y 0,10), por factor_B de arriba (0,15, 0,20 y 0,25) y por posición (75, 90 y 95 %), por A, el valor final, la peor caída y la confiabilidad contra el control. Si la ganadora queda en 95 % de posición o en factor_B de arriba de 0,25, la siguiente pasa ese borde; si queda en 0,20 con 75 o 90 %, factor_B por posición es parte de la meseta y AMZN no tiene más palancas de este tipo.',
    'nivel_riesgo': 100,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 15,25 o 15,5 USD', 'inicial': 15.25, 'rango': (15.25, 15.5), 'opciones': [15.25, 15.5]},
        'factor_b': {'regla': 'factor_B de 0,05 o 0,10 mientras el precio está bajo el z % del rango visto, y de 0,15, 0,20 o 0,25 desde ahí (la de d)', 'inicial': 0.1, 'rango': (0.05, 0.25)},
        'perdida_max': {'regla': 'Pérdida máxima base de 85 USD fuera de la mitad de arriba del rango visto; dentro vale 74/85 de ese valor, nunca bajo 60 USD',
                        'inicial': 85.0, 'rango': (60.0, 100.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': ('Banda, segunda banda, peso total, factor_B por posición y fecha de partida: "p060_u030_q110_w998_l100_h200_z90@2022-12-20" es la banda de 6,0 % bajo el precio, con 3,0 % del peso en una segunda banda que va hasta 11 % bajo el precio, '
                       'el 99,8 % de los niveles en las bandas y el resto parejo, factor_B de 0,100 con el precio bajo el 90 % del rango visto y de 0,200 desde ahí, sin poner niveles hasta el 2022-12-20. Al azar (la semilla fija el sorteo)'),
              'azar': True, 'semilla': 0, 'semillas': 54, 'opciones': REGLAS_D},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.50
PM_ZONA_REL = 74.0 / 85.0
PM_MIN = 60.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    cuerpo, fecha = p.d.split('@')
    ancho_txt, u_txt, q_txt, w_txt, l_txt, h_txt, z_txt = cuerpo.split('_')
    fb_abajo = int(l_txt[1:]) / 1000
    fb_arriba = int(h_txt[1:]) / 1000
    peso = int(w_txt[1:]) / 1000
    ancho = int(ancho_txt[1:]) / 1000
    peso2 = int(u_txt[1:]) / 1000
    ancho2 = int(q_txt[1:]) / 1000
    pos = _posicion(e)
    pm = p.perdida_max
    fb = fb_arriba if (pos is not None and pos >= int(z_txt[1:]) / 100) else fb_abajo
    # El precio está en la mitad de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = max(PM_MIN, pm * PM_ZONA_REL)
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm, factor_b=fb)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    partes = [(peso - peso2, niv.tramo((1.0 - ancho) * e.precio, e.precio))]
    if peso2 > 0:
        partes.append((peso2, niv.tramo((1.0 - ancho2) * e.precio, (1.0 - ancho) * e.precio)))
    forma = niv.mezcla(*partes, (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm, factor_b=fb)
