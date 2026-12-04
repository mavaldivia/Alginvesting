"""
X5V4_escenario.py

Escenario `h_t` de X5 v4 (`[X5V4-B2]`): resumen de lo que pasa en el futuro [`t2`, `t2 + T`) de una iteración. A diferencia de
`s_t` (`X5V4_estado.py`), `h_t` SÍ mira hacia adelante: es la parte del dato que la red decisora no conoce y por la que
se promedia (`m` escenarios).

Se calcula sobre las velas de la iteración (`Iteracion.velas`, ya trasladadas a partir del cierre de `t`) o sobre las originales:
todo está en proporción al precio inicial `P0` (apertura de la primera vela), así que multiplicar las velas por `C_t / O_t2`
no cambia ningún valor (`tests/test_x5v4_escenario.py`). Depende solo de `t2` y de `T`, no de `t`, `N` ni de los soportes.

Fórmulas (velas k = 0..n−1 de la ventana, D = días de la ventana; r_k = ln(Close_k / Close_{k−1}), con Close_{−1} = P0):
  ret_T          = ln(Close_{n−1} / P0): retorno de todo el futuro
  vol_T          = √( Σ r_k² / D ): volatilidad diaria realizada (fracción del precio por día)
  mayor_caida_T  = mín(Low) / P0 − 1 (<= 0): lo más abajo que llegó el precio contra el punto de partida
  mayor_subida_T = máx(High) / P0 − 1 (>= 0)
  rango_T        = (máx High − mín Low) / P0
  dd_max_T       = mín_k( Close_k / máx(High hasta k) − 1 ) (<= 0): peor caída desde un máximo, en cualquier momento
  frac_bajo_T    = fracción de velas con Close < P0, en [0, 1]: tiempo bajo el precio inicial
  dia_min_T      = días hasta el mínimo de Low / D, en [0, 1]: 0 = la caída más honda es al principio
  eficiencia_T   = |ret_T| / Σ|r_k|, en [0, 1]: 1 = tendencia limpia, cerca de 0 = vaivén sin dirección
"""

import numpy as np
import pandas as pd

# Catálogo de candidatas que calcula `calcular_escenario`.
ESCENARIO = ('ret_T', 'vol_T', 'mayor_caida_T', 'mayor_subida_T', 'rango_T', 'dd_max_T', 'frac_bajo_T', 'dia_min_T',
             'eficiencia_T')

# Lista base aprobada por Mauricio (2026-12-04, `[X5V4-B2]`): una variable por grupo de redundancia (las otras 5 tienen |ρ| de 0,81
# a 0,96 con `ret_T`). Evidencia en `X5/verificaciones_v4/B2_resultados.md`.
ESCENARIO_BASE = ('ret_T', 'vol_T', 'dd_max_T', 'eficiencia_T')


def calcular_escenario(velas: pd.DataFrame, dias: float | None = None) -> pd.Series:
    """Una fila `h` para la ventana `velas` (H1 con Open/High/Low/Close, índice de fechas). `dias`: D de las fórmulas;
    por omisión, lo que cubre el índice (`n` velas por hora → `n / 24`)."""
    ap = float(velas['Open'].iloc[0])
    cierre = velas['Close'].to_numpy()
    alto, bajo = velas['High'].to_numpy(), velas['Low'].to_numpy()
    n = len(velas)
    if dias is None:
        dias = (velas.index[-1] - velas.index[0] + (velas.index[1] - velas.index[0])) / pd.Timedelta(days=1)
    r = np.diff(np.log(np.concatenate([[ap], cierre])))
    ret = float(np.log(cierre[-1] / ap))
    maximo_hasta = np.maximum.accumulate(alto)
    return pd.Series({
        'ret_T': ret,
        'vol_T': float(np.sqrt((r ** 2).sum() / dias)),
        'mayor_caida_T': float(bajo.min() / ap - 1),
        'mayor_subida_T': float(alto.max() / ap - 1),
        'rango_T': float((alto.max() - bajo.min()) / ap),
        'dd_max_T': float((cierre / maximo_hasta - 1).min()),
        'frac_bajo_T': float((cierre < ap).mean()),
        'dia_min_T': float(bajo.argmin() / n),
        'eficiencia_T': float(abs(ret) / np.abs(r).sum()),
    })[list(ESCENARIO)]


def calcular_escenarios(velas: pd.DataFrame, t2s, T: pd.Timedelta) -> pd.DataFrame:
    """`h` de cada `t2` de `t2s` sobre las velas originales `velas` (H1 indexadas por DateTime): la ventana es [t2, t2 + T)."""
    idx = velas.index
    ini = idx.searchsorted(pd.DatetimeIndex(t2s))
    fin = idx.searchsorted(pd.DatetimeIndex(t2s) + T)
    dias = T / pd.Timedelta(days=1)
    filas = [calcular_escenario(velas.iloc[i:j], dias) for i, j in zip(ini, fin)]
    return pd.DataFrame(filas, index=pd.DatetimeIndex(t2s))
