import pandas as pd

PARTIDAS = ['2022-09-20', '2023-06-05', '2024-01-02', '2024-07-01', '2025-01-02', '2025-07-01']
# La ganadora de H043 (umbral de 65 %, no comprar desde el 76 % del rango; con 3.000 USD o más el tope de OA de ese tramo es 0)
# con la pérdida máxima base b de 100 a 130 USD, que con el nivel de riesgo fija el cupo de OA.
BASES = (100, 105, 110, 115, 120, 130)
REGLAS_D = ['u65_n8_w70_q76_m6000_b%d' % b for b in BASES]
OPCIONES_D = [r + '@' + f for r in REGLAS_D for f in PARTIDAS]

HIPOTESIS = {
    'id': 'H045',
    'activo': 'MSFT',
    'compara_con': 'H044',
    'cambio': 'El nivel de riesgo sube de 14 a 38 (el cupo de OA pasa de 0,99 a 1,83 veces la cuenta dividida por la pérdida máxima) y la pérdida máxima base, la que rige fuera del tramo de arriba del rango, deja de ser fija en 100 USD: vale 100, 105, 110, 115, 120 o 130 USD, una por combinación. Ejemplo: con 3.000 USD de cuenta y 110 USD el cupo es de floor(1,83 × 3.000 / 110) = 49 OA, contra floor(0,99 × 3.000 / 100) = 29 en H044; con 100 USD son 54 OA y con 130 USD, 42. Con el precio desde el 76 % del rango visto la pérdida máxima sigue en 6.000 USD y el cupo es 0, como en H043 (no se compra arriba del 76 %). Son 6 pérdidas máximas en las seis partidas de H044 (2022-09-20, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01) y 56 semillas: 36 combinaciones y 2.016 corridas. Lo demás es la ganadora de H043: 150 niveles al azar con el 99 % en la banda de 8 % (hasta el 65 % del rango visto) o de 70 % (sobre eso), A de 38 USD, factor_B de 0,5 y Δ de 13 días. Los datos llegan al 2026-12-29, igual que en H044.',
    'mecanismo': 'En MSFT el nivel de riesgo solo se miró con 10 y 14 (H015: con 20 niveles, A de 12 USD y pérdida máxima de 200 USD casi no movía nada, 1,058 contra 1,016) y no con la regla de hoy, donde la pérdida máxima de 100 USD deja un cupo de 29 OA con 3.000 USD. Comprobación antes de formular (3 semillas por celda, A de 38 USD, Δ de 13 días, 150 niveles; valor final promedio en USD, peor caída y cuentas hundidas, o sea con valor final bajo 3.000 USD, en las partidas del 2022-09-20, 2023-06-05, 2024-01-02, 2024-07-01, 2025-01-02 y 2025-07-01): con la regla de 65 % y 76 % y 100 USD, nivel 14 (cupo de 29) da 40.470 (28 %), 22.913 (49 %), 22.973 (55 %), 24.827 (42 %), 20.384 (52 %) y 1.710 (64 %, las 3 hundidas); nivel 20 (cupo de 36) 43.278, 25.484, 24.042, 29.016, 24.397 y 2.079; nivel 30 (cupo de 46) 44.131 (28 %), 28.887 (49 %), 26.144 (46 %), 32.102 (43 %), 29.948 (48 %) y 1.646, sin ninguna hundida nueva; con nivel 45 (cupo de 62) 44.901 la de 2022 pero las otras cinco pierden semillas (1.978, 19.651, 1.910, 12.134 y 1.984 USD, con 3, 1, 3, 2 y 3 hundidas de 3), y con nivel 70 (cupo de 88) se hunde todo salvo 2022 (17.713). O sea que subir el cupo de 29 a 46 sube las cinco partidas que no se hunden (la del 2025-01-02 de 20.384 a 29.948 USD, la del 2024-07-01 de 24.827 a 32.102) y la de 2022 solo 9 % (de 40.470 a 44.131), y el borde está entre 46 y 62 OA. Con la regla de 62 % y 75 % (la que no hunde la partida del 2025-07-01 con nivel 14: 9.077) el nivel 20 sigue sin hundidas (31.242, 19.069, 22.490, 22.608, 24.414 y 10.141) pero con nivel 30 se hunden 2 de 3 en 2023-06-05 (9.810) y las 3 en 2025-07-01 (1.646), así que esa regla no aguanta más cupo. Con nivel 38 (cupo de 54 con 100 USD) y pérdida base de 100, 110, 120 y 130 USD (cupos de 54, 49, 45 y 42): 44.560, 44.262, 43.933 y 43.331 USD en 2022 (caída de 28 % en las cuatro); 30.796, 29.574, 28.227 y 27.843 en 2023-06-05; 27.867, 26.780, 25.646 y 24.677 en 2024-01-02; 33.637, 32.747, 31.753 y 30.989 en 2024-07-01; 21.810 (1 hundida de 3), 30.639, 29.622 y 28.569 en 2025-01-02, y 1.893, 1.767, 1.598 y 1.799 en 2025-07-01, hundida en las 3 semillas con las cuatro pérdidas. La partida del 2025-07-01 no se arregla con el cupo (ya estaba hundida con nivel 14: 1.710). Son tres semillas por celda y cada número es un indicio y no una medida.',
    'comprobacion': 'No hay control con el mismo nivel de riesgo, porque el nivel es uno por hipótesis; se compara con la ganadora de H043 (65 % y 76 %, A de 38 USD, Δ de 13 días, 100 USD, nivel 14, puntaje 10,762 con 10 semillas; 40.955 USD y caída de 27,7 %) y con H044 (10,741 con 9 semillas). Cuenta como mejora una combinación con puntaje sobre 10,762 y 12 compras al año o más. Como el criterio premia la mejor combinación y esa es de la partida de 2022, mirar por partida: promedio por semilla por pérdida base (100 a 130 USD), las cuentas hundidas (valor final bajo 3.000 USD), la peor caída y el mínimo entre las cinco partidas que no son la del 2025-07-01 (que se espera hundida con todas), contra los números de nivel 14 de arriba. Si gana 100 USD (borde de más cupo, 54 OA) y la partida del 2025-01-02 vuelve a hundirse en alguna semilla, la mejor es la menos robusta de las seis y la siguiente mide el cupo entre 49 y 54 OA; si gana 130 USD (borde de arriba) la siguiente lo pasa. Si el puntaje no pasa de 10,762 con ninguna pérdida base, el nivel de riesgo vuelve a 14 y el cupo no se vuelve a subir sin otra regla.',
    'nivel_riesgo': 38,
    'reglas': {
        'n': {'regla': 'Siempre 150 niveles libres, más las OA abiertas', 'inicial': 150, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 38 USD', 'inicial': 38.0, 'rango': (38.0, 38.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima base de 100 a 130 USD (la de d); con el precio en el tramo de arriba del rango visto sube a 6.000 USD', 'inicial': 100.0, 'rango': (100.0, 6000.0)},
        'delta_h': {'regla': 'Cada 13 días', 'inicial': 312.0, 'rango': (312.0, 312.0)},
        'd': {'regla': ('Umbral, banda angosta, banda ancha, tramo de arriba con su pérdida máxima, pérdida base y fecha de partida: "u65_n8_w70_q76_m6000_b110@2024-07-01" es banda de 8 % bajo el precio mientras el precio esté hasta en el 65 % de abajo del rango visto y de 70 % si está más arriba, '
                       'con pérdida máxima de 6.000 USD cuando el precio está desde el 76 % del rango visto (cupo 0) y de 110 USD en el resto, sin poner niveles hasta el 2024-07-01. '
                       'El 99 % de los niveles va en la banda y el resto parejo; los niveles son al azar (la semilla fija el sorteo)'),
              'azar': True, 'semilla': 0, 'semillas': 56, 'opciones': OPCIONES_D},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


PESO = 0.99


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    regla, fecha = p.d.split('@')
    umbral_txt, angosta_txt, ancha_txt, q_txt, m_txt, b_txt = regla.split('_')
    pm_base = float(b_txt[1:])
    umbral = int(umbral_txt[1:]) / 100
    pos = _posicion(e)
    # Con el precio hasta en el `umbral` de abajo del rango visto la banda es angosta; arriba, ancha.
    ancho = int(angosta_txt[1:]) / 100 if (pos is None or pos <= umbral) else int(ancha_txt[1:]) / 100
    peso = PESO
    # La pérdida máxima sube con el precio desde el `q` % del rango visto y vuelve a 100 USD cuando baja de ahí.
    pm = float(m_txt[1:]) if (pos is not None and pos >= int(q_txt[1:]) / 100) else pm_base
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles, perdida_max=pm)
