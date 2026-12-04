"""
X5V4_objetivo.py

Función biobjetivo de X5 v4 (`[X5V4-P4]`): una configuración rápida se juzga por dos cosas a la vez.
  1. Seguridad: no quemar la cuenta. `p_quemar` = fracción de futuros en que la cuenta se quema (stop-out o valor <= 0).
     Como con tope casi nunca se quema (1 de 167.000 simulaciones), se mide también `p_casi`: fracción de futuros en que el
     valor de la cuenta llegó a bajar de `HOLGURA` × capital en algún momento. Es el colchón: ocurre mucho más seguido y dice
     cuánto faltó para quemarse.
  2. Ganancia: `media` del ΔP&L a 365 días (cuenta quemada cerrada al quemarse, como en `[X5V4-C1a]`). `cvar10` se reporta de apoyo.
Los dos objetivos no se mezclan en un solo número: `frontera` entrega las configuraciones que ninguna otra supera en las dos cosas
y `elegir` toma la de mayor ganancia con un riesgo máximo aceptado (método de la restricción: el riesgo lo fija Mauricio, la
ganancia se maximiza).
"""

import numpy as np
import pandas as pd

CAPITAL = 3000.0
HOLGURA = 0.5  # "casi quemada": el valor de la cuenta bajó de la mitad del capital


def evaluar(res, quemada, valor_min, capital: float = CAPITAL, holgura: float = HOLGURA) -> dict:
    """Los objetivos de un conjunto de simulaciones (una configuración o una celda). `res`: ΔP&L; `quemada`: bool;
    `valor_min`: valor más bajo de la cuenta en cada una."""
    res, quemada, valor_min = np.asarray(res, float), np.asarray(quemada, bool), np.asarray(valor_min, float)
    k = max(1, int(np.ceil(0.10 * len(res))))
    return {'n': len(res), 'p_quemar': float(quemada.mean()), 'p_casi': float((valor_min < holgura * capital).mean()),
            'media': float(res.mean()), 'cvar10': float(np.sort(res)[:k].mean())}


def frontera(df: pd.DataFrame, riesgo: str = 'p_casi', ganancia: str = 'media') -> pd.DataFrame:
    """Filas no dominadas: ninguna otra tiene a la vez menos `riesgo` y más `ganancia`. Ordenadas de menos a más riesgo."""
    mejor, quedan = -np.inf, []
    for i, f in df.sort_values([riesgo, ganancia], ascending=[True, False]).iterrows():
        if f[ganancia] > mejor:
            quedan.append(i)
            mejor = f[ganancia]
    return df.loc[quedan]


def elegir(df: pd.DataFrame, riesgo_max: float, riesgo: str = 'p_casi', ganancia: str = 'media'):
    """La fila de mayor `ganancia` con `riesgo` <= `riesgo_max`; None si ninguna cumple."""
    ok = df[df[riesgo] <= riesgo_max]
    return None if ok.empty else ok.loc[ok[ganancia].idxmax()]
