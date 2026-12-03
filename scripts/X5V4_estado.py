"""
X5V4_estado.py

Estado `s_t` de X5 v4 (`[X5V4-B1]`): resumen del mercado en `t` con solo datos conocidos en `t`.

Convención de `t`: la de `X5V4_sampleo`, `t` es la última vela cerrada, y `s_t` usa velas con fecha <= `t`. Es la
"información hasta t−1" de la propuesta (ahí `t` es el instante en que abre la vela siguiente).

Todas las variables son:
  - causales: la fila de la vela `t` se calcula con las velas de [t − ventana, t], nunca con las posteriores
    (`tests/test_x5v4_estado.py` borra el futuro y comprueba que no cambia ningún valor);
  - en tiempo, no en velas: las ventanas son días corridos (`rolling('30D')`);
  - en proporción al precio, no en dólares.

Las ventanas son de 7, 30 y 56 días: el sampleo parte `MESES_PREVIOS` = 2 meses (59 días) después del primer dato, y una
ventana más larga no estaría completa en los primeros `t`. Donde no está completa, la variable queda en NaN.

Fórmulas (r_k = ln(Close_k / Close_{k−1}); D = días de la ventana; todas en la vela `t`):
  vol_D          = √( Σ r_k² / D ), con k en la ventana: volatilidad diaria realizada (fracción del precio por día)
  vol_ratio      = ln(vol_7 / vol_56): volatilidad reciente contra la de fondo (> 0: se agita)
  ret_D          = ln(Close_t / Close_{t−D}): retorno de los últimos D días
  dist_sma_D     = Close_t / media(Close en la ventana) − 1: distancia a la media móvil
  dd_D           = Close_t / máx(High en la ventana) − 1: caída desde el máximo (<= 0)
  dias_max_D     = días desde el máximo de la ventana / D, en [0, 1]: 0 = el máximo es ahora
  rango_D        = (máx High − mín Low) / Close_t sobre la ventana
  pos_rango_D    = (Close_t − mín Low) / (máx High − mín Low), en [0, 1]: 1 = en el máximo del rango
  vol_rel        = ln( media(Tick_Volume 7 días) / media(Tick_Volume 56 días) ): volumen reciente contra el de fondo
"""

import numpy as np
import pandas as pd

VENTANAS = (7, 30, 56)

# Lista base aprobada por Mauricio (2026-12-03, `[X5V4-B1]`, opción A): una variable por familia más la volatilidad de fondo.
# El resto de `calcular_estado` es el catálogo de candidatas para ampliar si aportan; evidencia en
# `X5/verificaciones_v4/B1_resultados.md`.
ESTADO_BASE = ('vol_7d', 'vol_56d', 'rango_30d', 'vol_rel', 'dd_30d')


def _completa(serie: pd.Series, dias: int) -> pd.Series:
    """NaN donde la ventana de `dias` días aún no tiene su historia completa."""
    return serie.where(serie.index >= serie.index[0] + pd.Timedelta(days=dias))


def _dias_desde_max(alto: pd.Series, dias: int) -> pd.Series:
    """Días desde el máximo de High de la ventana (el más reciente si hay empates), sobre `dias`."""
    atras = alto.rolling(f'{dias}D').apply(lambda w: len(w) - 1 - np.flatnonzero(w == w.max())[-1], raw=True)
    posicion = np.arange(len(alto)) - atras.fillna(0).to_numpy().astype(int)
    fechas = alto.index.to_numpy()
    return pd.Series((fechas - fechas[posicion]) / np.timedelta64(dias, 'D'), index=alto.index)


def calcular_estado(velas: pd.DataFrame) -> pd.DataFrame:
    """Una fila por vela con todas las variables candidatas de `s_t`. `velas`: H1 indexadas por DateTime, con
    High/Low/Close/Tick_Volume (`X4_v4_recolector.cargar_datos`)."""
    cierre, alto, bajo, ticks = velas['Close'], velas['High'], velas['Low'], velas['Tick_Volume']
    r2 = np.log(cierre).diff() ** 2
    columnas = {}

    def agregar(nombre: str, serie: pd.Series, dias: int):
        columnas[nombre] = _completa(serie, dias)

    for d in VENTANAS:
        w = f'{d}D'
        antes = cierre.reindex(cierre.index - pd.Timedelta(days=d), method='ffill').to_numpy()
        maximo, minimo = alto.rolling(w).max(), bajo.rolling(w).min()
        agregar(f'vol_{d}d', np.sqrt(r2.rolling(w).sum() / d), d)
        agregar(f'ret_{d}d', np.log(cierre / antes), d)
        agregar(f'dist_sma_{d}d', cierre / cierre.rolling(w).mean() - 1, d)
        agregar(f'dd_{d}d', cierre / maximo - 1, d)
        agregar(f'dias_max_{d}d', _dias_desde_max(alto, d), d)
        agregar(f'rango_{d}d', (maximo - minimo) / cierre, d)
        agregar(f'pos_rango_{d}d', (cierre - minimo) / (maximo - minimo), d)
    agregar('vol_ratio', np.log(columnas['vol_7d'] / columnas['vol_56d']), VENTANAS[-1])
    agregar('vol_rel', np.log(ticks.rolling('7D').mean() / ticks.rolling('56D').mean()), VENTANAS[-1])
    return pd.DataFrame(columnas)
