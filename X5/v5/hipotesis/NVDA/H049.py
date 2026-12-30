# Zona de 30 % de arriba del rango visto, pérdida de 40 USD en ella y espera de 35 % de la ganadora de H048; cambian el ancho de la banda
# (w, en milésimas del precio) y el peso de los niveles que van en ella (f, en %). 'w60_f80' es el control, la ganadora de H048.
OPCIONES = ['z30_p40_e35_w60_f80'] + ['z30_p40_e35_w%d_f%d' % (w, f) for w in (60, 65, 70, 75) for f in (85, 88, 90, 92, 94)]

HIPOTESIS = {
    'id': 'H049',
    'activo': 'NVDA',
    'compara_con': 'H048',
    'cambio': 'El ancho de la banda de niveles y el peso de los niveles que van en ella, fijos en H048 (banda de 6 % bajo el precio con el 80 % de los niveles y el resto parejo), pasan a banda de 6,0, 6,5, 7,0 o 7,5 % con el 85, 88, 90, 92 o 94 % de los niveles en ella, más el control de H048 (6 % y 80 %). Ejemplo: con el precio en 200 USD y 250 niveles, H048 pone 200 entre 188 y 200 USD y 50 parejos entre el mínimo y el máximo visto; con banda de 7 % y 90 % pone 225 entre 186 y 200 USD y 25 parejos. Son 21 combinaciones con 98 semillas, 2.058 corridas. Lo demás es H048: nivel de riesgo 40, A de 7,5 USD, factor_B de 0,7, Δ de 48 horas, pérdida máxima de 65 USD (40 USD en el 30 % de arriba del rango visto) y espera de 35 % del rango visto antes de poner niveles.',
    'mecanismo': 'En NVDA la ganadora de H048 (3,858; 38.859 USD, caída de 33,9 %) está en una meseta de A, de Δ y de la zona de pérdida máxima; lo que queda por afinar es la forma de los niveles. Antes de formular se midió con 8 semillas, nivel 40, A de 7,5 USD, Δ de 48 horas y factor_B de 0,7 (valor final promedio en USD y peor caída promedio): Δ de 6, 12 y 24 horas 36.432 y 39 %, y de 30 a 48 horas 38.897 y 36 %, o sea que 48 es el borde de arriba de una meseta y no se gana bajándolo; ancho de 4, 5, 6, 7, 8 y 10 % con 80 %: 32.769 y 46 %, 34.934 y 41 %, 38.897 y 36 %, 39.879 y 36 %, 38.116 y 39 % y 33.346 y 41 %; peso de 60, 70, 80, 90 y 95 % con 6 %: 33.784 y 34 %, 36.655 y 34 %, 38.897 y 36 %, 40.736 y 40 % y 39.800 y 43 %; factor_B de 0,4, 0,5, 0,6, 0,7, 0,8, 0,9 y 1,0: 33.675 y 50 %, 35.676 y 49 %, 37.376 y 40 %, 38.897 y 36 %, 36.554 y 37 %, 35.232 y 39 % y 32.873 y 41 %, así que 0,7 es un máximo. Juntos el ancho y el peso: con 6,5 % y 80, 85 y 90 % da 39.269 y 37 %, 40.552 y 38 % y 42.453 y 37 %; con 7,0 % da 39.879 y 36 %, 40.976 y 37 % y 42.453 y 38 %; con 7,5 % da 38.992 y 37 %, 39.863 y 40 % y 41.586 y 39 %. Con 7 % y 85 %, factor_B de 0,65 y 0,75 dan 39.381 y 39.321 USD, y A de 7 y 8 USD dan 39.087 y 37.757 (contra 40.976 con 0,7 y 7,5 USD). O sea que subir el peso de la banda a 90 % con ancho de 6,5 a 7 % da unos 3.500 USD (9 %) más que H048 con 1 a 2 puntos más de caída. Son 8 semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'El control es w60_f80, la ganadora de H048 (3,858 con 68 semillas), con los mismos datos. Cuenta como mejora una combinación con puntaje sobre 3,858 y 12 compras al año o más; el criterio paga la mitad de la caída, así que 9 % más de valor final con 1 a 2 puntos más de caída debería subir el puntaje unas 0,2 a 0,4. Mirar el promedio por ancho (6,0 a 7,5 %) y por peso (85 a 94 %), el valor final, la peor caída, las cuentas hundidas y la confiabilidad contra el control. Si la ganadora está en peso de 94 % o de 85 %, o en ancho de 7,5 %, la siguiente pasa ese borde; si queda en el control, la forma de los niveles ya no es palanca en NVDA. Con 98 semillas por combinación y 21 combinaciones, una diferencia de menos de 0,15 de puntaje entre combinaciones vecinas es de ruido.',
    'nivel_riesgo': 40,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 7,5 USD', 'inicial': 7.5, 'rango': (7.5, 7.5)},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD; baja a 40 o 45 USD (la de d) en la zona de 30 % de arriba del rango visto', 'inicial': 65.0, 'rango': (40.0, 65.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': ('Pérdida máxima de la zona, espera, ancho y peso de la banda: "z30_p40_e35_w70_f90" es pérdida máxima de 40 USD con el precio en el 30 % de arriba del rango visto, '
                       'espera de 35 % del rango visto antes de poner niveles y niveles al azar con el 90 % en la banda del 7,0 % bajo el precio y el 10 % parejo (la semilla fija el sorteo)'),
              'azar': True, 'semilla': 0, 'semillas': 98, 'opciones': OPCIONES},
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
    z_txt, m_txt, e_txt, w_txt, f_txt = p.d.split('_')
    ancho = int(w_txt[1:]) / 1000
    peso = int(f_txt[1:]) / 100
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
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
