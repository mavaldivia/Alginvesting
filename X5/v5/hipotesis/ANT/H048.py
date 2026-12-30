FECHAS = ['2026-11-19', '2026-11-20', '2026-11-24']
# H = Δ en horas, W = ancho de la banda en milésimas del precio, A = A en milésimas del precio, F = parte de los niveles en la banda (en milésimas),
# U = qué parte de arriba del rango visto tiene la pérdida máxima dividida (en %: 'U85' es el 85 % de arriba), R = por cuánto se divide (en décimas: 'R40' es 4,0);
# 'S0_Q90' no corre la banda (el precio no llega a 90 % del rango visto).
OPCIONES_D = [f'H{horas}_W30_A{pct}_F{peso}_U{u}_R{r}_S0_Q90@{fecha}'
              for horas in (96, 108) for pct in (14, 15) for peso in (998, 999) for u in (50, 65, 75, 80, 85, 90) for r in (20, 30, 40, 60) for fecha in FECHAS]

HIPOTESIS = {
    'id': 'H048',
    'activo': 'ANT',
    'compara_con': 'H047',
    'cambio': 'La pérdida máxima, que baja a la mitad con el precio en el 50 % de arriba del rango visto desde H041, pasa a bajar con el precio en el 50 (el control), 65, 75, 80, 85 o 90 % de arriba del rango (o sea desde el 50, 35, 25, 20, 15 o 10 % del rango visto hacia arriba) y se divide por 2, 3, 4 o 6, cruzada con la pérdida máxima base de 1.200, 1.500, 1.800 o 2.400 USD. Ejemplo: con el rango visto entre 100 y 120 USD, una zona de 85 % de arriba empieza en 103 USD (el 15 % del rango); con 1.500 USD de base y división por 4 la pérdida máxima vale 1.500 USD con el precio bajo 103 USD y 375 USD desde ahí, y con 3.000 USD de cuenta y nivel 30 el cupo de OA es de floor(1,55 × 3.000 / 375) = 12 en vez de 3. Son 4.608 corridas deterministas: Δ de 96 o 108 horas, A de 1,4 o 1,5 %, parte en la banda de 99,8 o 99,9 %, 235 o 250 niveles, tres fechas de partida (2026-11-19, 11-20 y 11-24) y las 96 combinaciones de zona, división y pérdida base. Lo demás es H047: nivel de riesgo 30, banda de 3,0 % bajo el precio y factor_B de 1.',
    'mecanismo': 'En ANT la ganadora de H047 (1,418; 5.054 USD con caída de 1,5 %; Δ de 96 horas, parte en la banda de 99,9 %, pérdida máxima de 1.500 USD, partida del 2026-11-20) está en el máximo de las otras palancas: con la partida del 2026-11-20 y Δ de 96 horas la hora de partida entre el 11-17 y el 11-30 no da más de 5.054 USD (Δ de 72 y 108 horas dan 4.976 y 4.971 USD); A de 1,4 a 1,8 % del precio por posición del precio da 5.050 a 5.054 USD y factor_B de 0,5, 0,7 y 0,85 con el precio arriba da 5.025 a 5.029 USD (contra 5.054 con 1). Lo que no se había movido desde H041 es dónde baja la pérdida máxima a la mitad. Antes de formular se midió con la ganadora de H047, nivel 30 (puntaje de la ficha: 0,88 por valor final sobre 3.000 USD menos 4,56 por la peor caída), 540 combinaciones de zona, división y pérdida base: el mejor puntaje por zona de arriba de 70, 75, 80, 85, 90 y 95 % es 1,424, 1,435, 1,443, 1,451, 1,437 y 1,412 (la mediana, 1,251, 1,388, 1,407, 1,427, 1,392 y 1,271), contra 1,417 con 50 %; por división de 2, 3, 4, 6, 8 y 12: 1,436, 1,441, 1,443, 1,442, 1,430 y 1,451 (con medianas de 1,425, 1,411, 1,397, 1,271, 1,207 y 1,291), y por pérdida base de 900, 1.200, 1.500, 1.800 y 2.400 USD: 1,436, 1,451, 1,443, 1,442 y 1,442. Las mejores celdas son 5.374 USD con 3,0 % de caída (pérdida base 1.500, zona de 80 %, división por 4; 1,443), 5.339 USD con 2,8 % (2.400, 80 %, por 6; 1,442) y 5.303 USD con 2,5 % (1.800, 85 %, por 4; 1,442); la de 1,451 (1.200 USD, zona de 85 %, por 12) tiene 6.540 USD pero 10,3 % de caída y queda fuera de la grilla. O sea que una zona más ancha (de 75 a 90 %) con una división de 3 a 6 sube el puntaje de 0,02 a 0,03 sobre 1,417. En ANT hay un solo camino de 32 días y cada celda es un indicio, no una medida.',
    'comprobacion': 'El control es la ganadora de H047 (Δ de 96 horas, A de 1,4 %, parte en la banda de 99,9 %, 250 niveles, 1.500 USD de pérdida base, zona de 50 % con división por 2, partida del 2026-11-20: 1,418, 5.054 USD, caída de 1,5 %), que queda dentro de la grilla (zona de 50 %, división por 2,0). Cuenta como mejora una combinación con puntaje sobre 1,418 y 12 compras al año o más; la mejora esperada de la medida previa es de 0,02 a 0,03. Mirar el puntaje por zona (65 a 90 %), por división (2 a 6) y por pérdida base, el valor final, la peor caída y las compras. Si la ganadora queda en una zona de 90 % o en una división de 6 (no hay zonas bajo 50 %), la siguiente pasa ese borde (95 % bajó el puntaje en la medida previa y las divisiones sobre 6 suben la caída, así que se pasaría con cuidado); si queda en 75 a 85 % con división de 3 a 4, la zona de la pérdida máxima es parte de la meseta de ANT. Con ANT en un solo camino de 32 días, una diferencia de menos de 0,03 de puntaje entre combinaciones vecinas no se toma como real.',
    'nivel_riesgo': 30,
    'reglas': {
        'n': {'regla': 'De 235 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [235, 250]},
        'a': {'regla': 'A es el mayor entre 1,5 USD y un porcentaje del precio (de 1,3 a 1,7 %), recalculado en cada regeneración', 'inicial': 1.5, 'rango': (1.5, 6.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 1.200, 1.500, 1.800 o 2.400 USD; dividida por R (la de d) con el precio en el U % de arriba del rango visto (U de 50 a 90 %)',
                        'inicial': 1500.0, 'rango': (150.0, 3000.0), 'opciones': [1200.0, 1500.0, 1800.0, 2400.0]},
        'delta_h': {'regla': 'Δ fijo de 96 o 108 horas (4 a 4,5 días), según d (la primera usa 72 horas)', 'inicial': 72.0, 'rango': (72.0, 120.0)},
        'd': {'regla': ('"H96_W30_A14_F999_U85_R40_S0_Q90@2026-11-20" es Δ fijo de 96 horas (4 días), banda de 3,0 % bajo el precio con el 99,9 % de los niveles (el resto parejo), A de 1,4 % del precio (el mayor entre eso y 1,5 USD) recalculado en cada regeneración, '
                       'pérdida máxima dividida por 4,0 con el precio en el 85 % de arriba del rango visto, sin correr la banda ("S0_Q90", el precio no llega a 90 % del rango visto) y sin poner niveles hasta el 2026-11-20'),
              'azar': False, 'semilla': None, 'opciones': OPCIONES_D},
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
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles, a=a, perdida_max=pm,
                  delta_h=float(horas[1:]))
