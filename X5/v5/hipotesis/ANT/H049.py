FECHAS = ['2026-11-20', '2026-11-24']
# La ganadora de H048 (Δ de 96 horas, banda de 3,0 %, A de 1,4 % del precio, 99,9 % de los niveles en la banda, pérdida máxima dividida por 4 en el 80 % de arriba del rango) y tres vecinas, pero con los niveles al azar
# en vez de en grilla regular: cada semilla sortea de nuevo dónde cae cada nivel dentro de la banda. Mide cuánto de 1,443 es la grilla y cuánto es la regla.
REGLAS_D = ['H96_W30_A14_F999_U80_R40_S0_Q90', 'H96_W30_A14_F999_U80_R60_S0_Q90', 'H96_W30_A14_F999_U85_R40_S0_Q90', 'H96_W30_A14_F998_U80_R40_S0_Q90']
OPCIONES_D = [f'{r}@{fecha}' for r in REGLAS_D for fecha in FECHAS]

REPARTO = ('250 o 235 niveles libres, más las OA abiertas, al azar (la semilla de cada corrida fija el sorteo). El 99,9 % va en una banda de 3,0 % bajo el precio (entre el 97 % del precio y el precio) y el 0,1 % restante va parejo entre el mínimo y el máximo visto. '
           'Se rehace cada 96 horas, sin poner niveles hasta la fecha de partida. Ejemplo: con el precio en 100 USD, unos 250 de los 250 niveles quedan entre 97 y 100 USD, cada uno en un punto distinto de la banda según la semilla, '
           'y casi ninguno parejo en el resto del rango visto.')

HIPOTESIS = {
    'id': 'H049',
    'activo': 'ANT',
    'compara_con': 'H048',
    'cambio': 'Los niveles de la ganadora de H048 dejan de ir en una grilla regular dentro de la banda de 3,0 % bajo el precio y pasan a repartirse al azar en ella (cada semilla sortea de nuevo dónde cae cada nivel), con la ganadora (Δ de 96 horas, A de 1,4 % del precio, 99,9 % de los niveles en la banda, pérdida máxima dividida por 4,0 en el 80 % de arriba del rango visto) y tres vecinas (división por 6,0, zona de 85 % y 99,8 % en la banda), N de 235 o 250, pérdida base de 1.500, 1.800 o 2.400 USD y dos fechas de partida (2026-11-20 y 2026-11-24). Ejemplo: con el precio en 100 USD y la banda entre 97 y 100 USD, la grilla regular pone 250 niveles cada 0,012 USD y con el azar cada semilla los pone en 250 puntos distintos entre 97 y 100 USD, así que dos semillas nunca tienen el mismo nivel de entrada. Son 48 combinaciones con 42 semillas, 2.016 corridas. Lo demás es H048: nivel de riesgo 30, factor_B de 1, banda de 3,0 % bajo el precio, A del mayor entre 1,5 USD y 1,4 % del precio, Δ de 96 horas y pérdida máxima dividida por R (U de 80 u 85 % de arriba del rango visto).',
    'mecanismo': 'En ANT H048 (1,443; 5.374 USD, caída de 3,0 %) quedó en una meseta de zona, división y pérdida base: sus 16 mejores combinaciones dan de 1,436 a 1,443, y el reloj de 96 horas y la fecha del 2026-11-20 dan los mejores valores (1,354 de mediana contra 0,909 con la del 2026-11-24 y 0,636 con la del 2026-11-19). Todo eso con una grilla regular de niveles y un solo camino de 32 días, así que no se sabe cuánto de 1,443 es la regla y cuánto es el punto exacto donde cae cada nivel de la grilla. Antes de formular se midió la ganadora de H048 con niveles al azar y 42 semillas (partida del 2026-11-20, N de 250, pérdida base de 1.500 USD): valor final promedio de 3.477 USD (de 3.389 a 4.776 USD), caída promedio de 2,6 % y puntaje promedio de 0,902 (de 0,867 a 1,267), contra 5.374 USD, 3,0 % y 1,443 con la grilla regular. O sea que la grilla regular vale unos 1.900 USD y 0,54 de puntaje sobre el promedio del azar, y ninguna de las 42 semillas llega a los 5.374 USD (la mejor da 4.776 USD). Con un solo camino de 32 días y 5.374 USD sobre 3.000 USD de capital no se puede saber cuál de las dos es la que se repetiría en otro periodo, así que esta hipótesis solo mide el tamaño de esa diferencia.',
    'comprobacion': 'El control es H048: la misma ganadora con la grilla regular (1,443). Cuenta como mejora una combinación con puntaje sobre 1,443 y 12 compras al año o más, y la medida previa no la espera: el promedio de las 42 semillas es de 0,90. Lo que se mira es el promedio de las 42 semillas de cada combinación contra 1,443: si queda sobre 1,2 el azar no cambia la regla y la ganadora de H048 es robusta; si queda entre 0,8 y 1,0 como en la medida previa, la regla de ANT (zona, división, A, banda) da algo del orden de 0,9 con niveles al azar y el excedente hasta 1,443 es el punto exacto de la grilla, o sea suerte; si queda bajo 0,8 la regla depende de la grilla. En los dos primeros casos la hipótesis siguiente mira la forma de la banda (ancho y peso) con niveles al azar y 42 semillas; en el tercero, ANT se deja con la grilla regular y se cierra. Mirar también el desvío entre semillas y la confiabilidad del promedio contra el control.',
    'nivel_riesgo': 30,
    'reglas': {
        'n': {'regla': 'De 235 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [235, 250]},
        'a': {'regla': 'A es el mayor entre 1,5 USD y un porcentaje del precio (de 1,3 a 1,7 %), recalculado en cada regeneración', 'inicial': 1.5, 'rango': (1.5, 6.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 1.200, 1.500, 1.800 o 2.400 USD; dividida por R (la de d) con el precio en el U % de arriba del rango visto (U de 50 a 90 %)',
                        'inicial': 1500.0, 'rango': (150.0, 3000.0), 'opciones': [1500.0, 1800.0, 2400.0]},
        'delta_h': {'regla': 'Δ fijo de 96 horas (4 días), según d (la primera usa 72 horas)', 'inicial': 72.0, 'rango': (72.0, 120.0)},
        'd': {'regla': ('"H96_W30_A14_F999_U85_R40_S0_Q90@2026-11-20" es Δ fijo de 96 horas (4 días), banda de 3,0 % bajo el precio con el 99,9 % de los niveles (el resto parejo) repartidos al azar (la semilla fija el sorteo), A de 1,4 % del precio (el mayor entre eso y 1,5 USD) recalculado en cada regeneración, '
                       'pérdida máxima dividida por 4,0 con el precio en el 85 % de arriba del rango visto, sin correr la banda ("S0_Q90", el precio no llega a 90 % del rango visto) y sin poner niveles hasta el 2026-11-20'),
              'azar': True, 'semilla': 0, 'semillas': 42, 'reparto': REPARTO, 'opciones': OPCIONES_D},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    cuerpo, fecha = p.d.split('@')
    horas, ancho, pct, f_txt, u_txt, r_txt, s_txt, q_txt = cuerpo.split('_')
    umbral = int(u_txt[1:]) / 100.0
    ratio = int(r_txt[1:]) / 10.0
    peso = int(f_txt[1:]) / 1000.0
    ancho = int(ancho[1:]) / 1000.0
    a = max(p.a, int(pct[1:]) / 1000.0 * e.precio)
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en el `umbral` de arriba del rango visto (posición desde 1 - umbral).
    if pos is not None and pos >= 1.0 - umbral:
        pm = p.perdida_max / ratio
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(a=a, perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    corrimiento = int(s_txt[1:]) / 1000.0 if (pos is not None and pos >= int(q_txt[1:]) / 100.0) else 0.0
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho - corrimiento) * e.precio, (1.0 - corrimiento) * e.precio)), (1.0 - peso, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles, a=a, perdida_max=pm,
                  delta_h=float(horas[1:]))
