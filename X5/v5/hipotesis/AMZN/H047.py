import pandas as pd

# p: ancho de la banda bajo el precio en milésimas del precio ('p060' es 6,0 %). u: parte del peso en una segunda banda más abajo, en milésimas ('u030' es 3,0 %).
# q: hasta dónde llega la segunda banda, en milésimas del precio ('q110' es 11 %). w: peso total de los niveles que van en las bandas, en milésimas ('w995' es 99,5 %).
REGLAS_D = [f'p060_u{u:03d}_q110_w{w}@2022-12-20' for u in (30, 45) for w in (995, 998)]

HIPOTESIS = {
    'id': 'H047',
    'activo': 'AMZN',
    'compara_con': 'H046',
    'cambio': 'Se afina lo que dejó H046 con 168 semillas por combinación en vez de 56: A de 14,75, 15,00 o 15,25 USD (antes 15 fijo), el peso de la segunda banda de 3,0 o 4,5 % (la segunda banda va de 6 a 11 % bajo el precio) y el peso total de los niveles en las bandas de 99,5 o 99,8 % (el resto parejo). Ejemplo: con el precio en 150 USD y 250 niveles, H046 con 3,0 % en la segunda banda pone unos 7 niveles entre 133,5 y 141 USD, unos 241 entre 141 y 150 USD y 1 parejo; con peso total de 99,8 % pone 1 parejo menos de cada 2. Son 12 combinaciones con 168 semillas, 2.016 corridas, partiendo el 2022-12-20 como en H046. Lo demás es H046: nivel de riesgo 100, 250 niveles al azar, banda de 6 %, factor_B de 0,1, pérdida máxima base de 85 USD (74/85 de eso en la mitad de arriba del rango visto) y Δ de 3 días.',
    'mecanismo': 'En AMZN la ganadora de H046 (segunda banda de 3,0 % hasta 11 %, 11,692; 53.846 USD, caída de 43,7 %) está en una meseta: en H046 las 20 combinaciones con segunda banda dan de 11,21 a 11,74 y el control sin ella 11,46, con desvío entre semillas de 0,44 (96 semillas, error de 0,04). Antes de formular se midió con 16 semillas, partida del 2022-12-20 (valor final promedio en USD y peor caída): con peso total de 99,5 %, segunda banda de 0, 1, 2, 3 y 4,5 % hasta 11 o 12 %: 52.441 y 45,8 %, 53.318 y 44,1 %, 53.456 y 44,0 %, 53.348 y 43,9 % y 53.455 y 43,1 %; con peso total de 99,8 %: 53.321 y 44,2 %, 53.509 y 43,9 %, 53.532 y 43,7 %, 53.636 y 43,6 % y 53.025 y 43,8 %; con 99,9 %: 53.260, 53.424, 53.584, 53.525 y 53.409 USD, o sea que todo queda entre 53.000 y 53.600 con un error de unos 600 USD por celda. El resto de las palancas de la ganadora ya estaba plano: la pérdida máxima por valor de cuenta (6 semillas; con 100 a 200 USD hasta 4.000 a 20.000 USD de cuenta) da de 50.749 a 53.781 USD, con la caída de 43 a 48 %; el factor_B según la posición del precio (0,1 abajo y 0,2 arriba) da 54.512 y 42,5 % contra 53.348 y 43,9 % con 16 semillas, a la altura de lo que ya daba factor_B de 0,2 fijo en H045; un Δ de 4 a 8 días (4 semillas) da de 46.290 a 55.249 USD según la fase del reloj, con 53.660 y 43 % de caída para Δ de 3 días y el máximo de 55.249 (Δ de 7 días) con 50 % de caída; la fecha de partida solo cambia la fase del reloj (con 3 días hay tres valores, 53.400, 45.700 y 16.800 USD), y 2022-12-20 es la mejor. O sea que lo que queda es afinar con muchas semillas dentro de la meseta, y se mide con A de 14,75 y 15,25 USD porque en H041 A bajo 15 hundía la partida del 2024-01-02 y sobre 15,5 bajaba la de 2022, y no se midió entre 15 y 15,5. Son 16 semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es la ganadora de H046 (A de 15,00 USD, segunda banda de 3,0 %, peso total de 99,5 %, 11,692 con 96 semillas), con los mismos datos. Cuenta como mejora una combinación con puntaje sobre 11,692 y 12 compras al año o más. Mirar el promedio por semilla por A (14,75, 15,00 y 15,25), por peso de la segunda banda (3,0 y 4,5 %) y por peso total (99,5 y 99,8 %), la peor caída, las cuentas hundidas y la confiabilidad. Con 168 semillas por combinación el error del promedio es de unos 0,03 de puntaje, así que una diferencia de más de 0,1 se toma como real y una de menos de 0,1 como parte de la meseta; si la ganadora queda en A de 14,75 o de 15,25, la siguiente pasa ese borde (15,25 solo si no se hunde la cuenta). Si ninguna combinación pasa de 11,8, se anota que AMZN llegó a su meseta con esta familia de reparto y la próxima hipótesis cambia de palanca.',
    'nivel_riesgo': 100,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 14,75, 15,00 o 15,25 USD', 'inicial': 15.0, 'rango': (14.75, 15.25), 'opciones': [14.75, 15.0, 15.25]},
        'factor_b': {'regla': 'Siempre 0,1', 'inicial': 0.1, 'rango': (0.1, 0.1)},
        'perdida_max': {'regla': 'Pérdida máxima base de 85 USD fuera de la mitad de arriba del rango visto; dentro vale 74/85 de ese valor, nunca bajo 60 USD',
                        'inicial': 85.0, 'rango': (60.0, 100.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Banda, segunda banda, peso total y fecha de partida: "p060_u030_q110_w998@2022-12-20" es la banda de 6,0 % bajo el precio, con 3,0 % del peso en una segunda banda que va de 6 a 11 % bajo el precio, '
                       'con el 99,8 % de los niveles en las bandas y el resto parejo, sin poner niveles hasta el 2022-12-20. Al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 168, 'opciones': REGLAS_D},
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
    ancho_txt, u_txt, q_txt, w_txt = cuerpo.split('_')
    peso = int(w_txt[1:]) / 1000
    ancho = int(ancho_txt[1:]) / 1000
    peso2 = int(u_txt[1:]) / 1000
    ancho2 = int(q_txt[1:]) / 1000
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
    return Ajuste(niveles=niveles, perdida_max=pm)
