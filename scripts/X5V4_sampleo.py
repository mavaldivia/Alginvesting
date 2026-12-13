"""
X5V4_sampleo.py

Sampleo de una iteración de X5 v4 (`[X5V4-A4]`): qué simular, sin simularlo ni guardarlo (eso es `X5V4_recolectar.py`,
`[X5V4-A5]`).
Horizonte, rangos y cantidades se leen de `X5_sampleo_config` (`de_activo`: BTCUSD y los rangos propios de cada activo).

Una iteración sortea, con un generador propio de (`semilla`, `i`) (reproducible, reanudable y paralelizable):
  1. `t`: vela donde "estamos" (la última cerrada), entre `t1 = t0 + 2 meses` y `tF`. Usa solo datos con índice <= t.
  2. `t2`: de dónde se toma el futuro, entre `t1` y `tF − T`. Es la única parte que mira datos posteriores a `t`.
  3. `N` y los soportes `η_t`: N precios iid uniformes en [min(Low), max(High)] de las velas hasta `t`, ordenados.
  4. `k` configuraciones rápidas (`G_fast`) sobre ese mismo (`t`, `t2`, `N`, `η_t`).
  5. Las velas de [`t2`, `t2 + T`) multiplicadas por `C_t / O_t2`, para que partan en el cierre de `t` y conserven los
     porcentajes. Conservan su fecha original en el índice: con ella `Minutos` busca los minutos reales de cada hora.
La cuenta parte con `CAPITAL` USD, cerrado 0 y sin posiciones, y los soportes quedan fijos durante `T`.
"""

from typing import NamedTuple

import numpy as np
import pandas as pd

import X4_v4_recolector as r
import X5_sampleo_config as cfg

OHLC = ['Open', 'High', 'Low', 'Close']


class Iteracion(NamedTuple):
    id: int
    semilla: int
    t: pd.Timestamp
    t2: pd.Timestamp
    soportes: list
    configs: list        # `Params` de X4_v4_recolector, una por configuración rápida
    velas: pd.DataFrame  # OHLC trasladado, indexado por la fecha original
    factor: float        # C_t / O_t2
    T: pd.Timedelta
    precio_t: float      # C_t, cierre de la vela t


def muestrear(velas: pd.DataFrame, activo: str, semilla: int, i: int, k: int | None = None) -> Iteracion:
    """`velas`: H1 indexadas por DateTime (`X4_v4_recolector.cargar_datos`)."""
    c = cfg.de_activo(activo)
    k = c['K_CONFIGS'] if k is None else k
    T = pd.Timedelta(days=c['T_DIAS'])
    rng = np.random.default_rng([semilla, i])
    idx = velas.index
    primera = idx.searchsorted(idx[0] + pd.DateOffset(months=c['MESES_PREVIOS']))
    ultima_t2 = idx.searchsorted(idx[-1] - T, side='right') - 1
    pos_t = int(rng.integers(primera, len(idx)))
    pos_t2 = int(rng.integers(primera, ultima_t2 + 1))

    n = int(rng.integers(c['N_RANGO'][0], c['N_RANGO'][1] + 1))
    pasado = velas.iloc[:pos_t + 1]
    soportes = np.sort(rng.uniform(pasado['Low'].min(), pasado['High'].max(), n)).tolist()

    configs = []
    for _ in range(k):
        a = rng.uniform(*c['A_RANGO'])
        factor_b = rng.uniform(*c['FACTOR_B_RANGO'])
        perdida_max = rng.uniform(*c['PERDIDA_MAX_RANGO'])
        tope = None if rng.random() < c['P_SIN_TOPE'] else rng.uniform(*c['TOPE_RANGO'])
        configs.append(r.construir_params(activo, a, factor_b, perdida_max, tope, c['CAPITAL']))

    t2 = idx[pos_t2]
    precio_t = float(velas['Close'].iloc[pos_t])
    factor = precio_t / float(velas['Open'].iloc[pos_t2])
    futuro = velas[(idx >= t2) & (idx < t2 + T)][OHLC] * factor
    return Iteracion(i, semilla, idx[pos_t], t2, soportes, configs, futuro, factor, T, precio_t)


def correr(it: Iteracion, minutos: r.Minutos | None) -> list:
    """Un resultado del simulador por configuración, todas con los mismos soportes y velas."""
    return [r.Simulador(it.soportes, p, minutos).correr(it.velas) for p in it.configs]
