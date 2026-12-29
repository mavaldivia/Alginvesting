import pandas as pd

PARTIDAS = ['2022-09-20', '2023-06-05', '2024-01-02', '2024-07-01', '2025-01-02', '2025-07-01']
# Control de 100 USD fijos (m100) y tramo desde 73 a 77 % con pérdida máxima de 3.000 (el borde de H042), 4.500, 6.000 o 9.000 USD.
REGLAS_D = ['u%d_n8_w70_q85_m100' % u for u in (62, 65)] + [
    'u%d_n8_w70_q%d_m%d' % (u, q, m) for u in (62, 65) for q in (73, 74, 75, 76, 77) for m in (3000, 4500, 6000, 9000)]
OPCIONES_D = [r + '@' + f for r in REGLAS_D for f in PARTIDAS]

HIPOTESIS = {
    'id': 'H043',
    'activo': 'MSFT',
    'compara_con': 'H042',
    'cambio': 'La pérdida máxima de arriba pasa el borde de H042 (3.000 USD, lo más alto que se probó): sube a 4.500, 6.000 o 9.000 USD, con 3.000 de control, y el tramo de arriba se afina de a un punto, desde el 73, 74, 75, 76 o 77 % del rango visto (H042 solo miró 72, 75 y 78 %). Ejemplo: con el rango visto entre 300 y 500 USD, el 75 % es 450 USD; con el precio en 480 la pérdida máxima es de 6.000 USD y con el precio en 400, de 100 USD. Umbral de la banda de 62 o 65 %, banda angosta de 8 % y ancha de 70 %, más el control de 100 USD fijos para cada umbral, en las seis partidas de H042 (2022-09-20, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01) y 10 semillas: 42 reglas por 6 partidas, 2.520 corridas. Lo demás es H042: 150 niveles al azar con el 99 % en la banda, A de 38 USD, factor_B de 0,5, Δ de 13 días y nivel de riesgo 14. Los datos llegan ahora al 2026-12-29 (H042 corrió hasta el 12-22).',
    'mecanismo': 'En H042 la pérdida máxima de arriba subió parejo hasta 3.000 USD (promedio por valor de 500, 1.000, 2.000 y 3.000 USD: 4,03, 4,34, 4,55 y 4,62) y ese es el borde de lo probado, así que el siguiente paso es pasarlo. Con la cuenta en 3.000 USD el tope de OA arriba del tramo es 5, 2, 1 y 0 con 500, 1.000, 2.000 y 3.000 USD (0,99 por la cuenta dividida por la pérdida máxima), o sea que con 3.000 USD ya no se compra arriba del 75 % mientras la cuenta no pase de unos 3.030 USD. Pasar de 3.000 puede dar lo mismo mientras la cuenta sea chica, y cambiar cuando crece: la ganadora de H042 llega a 40.000 USD y con 6.000 USD de pérdida máxima el tope sería de unas 6 OA arriba en vez de 13. No se sabe si eso importa; es lo que se mide. El tramo de a un punto responde a la meseta de H042 entre 72 y 78 %, donde 75 % fue el mejor y no se miró entre medio. Se mantienen los dos umbrales porque con 62 % no se quema ninguna de las 10 semillas de la partida del 2025-07-01 y con 65 % se queman todas, aunque el criterio elige 65 %. Los datos nuevos son tres sesiones más; se espera que cambien poco y no se separa su efecto: la ganadora de H042 está dentro de la grilla (umbral de 65 %, tramo desde 75 %, 3.000 USD, partida del 2022-09-20) y es la comparación limpia. Un solo camino de precios.',
    'comprobacion': 'El control es la ganadora de H042 corrida sobre los datos nuevos (umbral de 65 %, tramo desde 75 %, 3.000 USD, partida del 2022-09-20) y el control de 100 USD fijos de cada umbral. Cuenta como mejora una combinación con puntaje sobre el de esa ganadora en esta misma tanda y 12 compras al año o más. Mirar por pérdida máxima (3.000, 4.500, 6.000 y 9.000 USD) el promedio de las seis partidas y el de la partida del 2025-07-01 con umbral de 62 %, las cuentas quemadas y la peor caída; y por tramo (73 a 77 %) si hay meseta o un solo pico en 75 %. Si 4.500 a 9.000 USD dan igual o menos que 3.000, el borde era un máximo; si suben, la zona de arriba sigue siendo una zona donde casi no conviene comprar y el límite no está acá.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 150 niveles libres, más las OA abiertas', 'inicial': 150, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 38 USD', 'inicial': 38.0, 'rango': (38.0, 38.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 100 USD (el piso de la ficha); con el precio en el tramo de arriba del rango visto sube a 3.000, 4.500, 6.000 o 9.000 USD (el tramo y el valor van en d)', 'inicial': 100.0, 'rango': (100.0, 9000.0)},
        'delta_h': {'regla': 'Cada 13 días', 'inicial': 312.0, 'rango': (312.0, 312.0)},
        'd': {'regla': 'Umbral, banda angosta, banda ancha, tramo de arriba con su pérdida máxima y fecha de partida: "u62_n8_w70_q75_m6000@2024-07-01" es banda de 8 % bajo el precio mientras el precio esté hasta en el 62 % de abajo del rango visto y de 70 % si está más arriba, con pérdida máxima de 6.000 USD cuando el precio está desde el 75 % del rango visto (100 USD en el resto; "m100" es 100 USD siempre), sin poner niveles hasta el 2024-07-01. El 99 % de los niveles va en la banda y el resto parejo; los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': OPCIONES_D},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


PESO = 0.99
PM_BASE = 100.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    regla, fecha = p.d.split('@')
    umbral_txt, angosta_txt, ancha_txt, q_txt, m_txt = regla.split('_')
    umbral = int(umbral_txt[1:]) / 100
    pos = _posicion(e)
    # Con el precio hasta en el `umbral` de abajo del rango visto la banda es angosta; arriba, ancha.
    ancho = int(angosta_txt[1:]) / 100 if (pos is None or pos <= umbral) else int(ancha_txt[1:]) / 100
    peso = PESO
    # La pérdida máxima sube con el precio desde el `q` % del rango visto y vuelve a 100 USD cuando baja de ahí.
    pm = float(m_txt[1:]) if (pos is not None and pos >= int(q_txt[1:]) / 100) else PM_BASE
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles, perdida_max=pm)
