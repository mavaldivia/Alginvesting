"""
cobertura_datos.py

Hasta qué fecha llegan en este equipo los datos de cada activo (`[X5V5-O2]`): velas H1 y M1, X2, historia de X2 y X3.
Marca con `*` lo atrasado y, de X3, contrasta los 26 indicadores del estado contra un cálculo aparte.

Atrasado:
  - velas H1/M1: más de `--dias` días (4) antes de hoy.
  - X2: su último día es anterior al día previo a la última vela H1.
  - historia de X2: su último día es anterior a dos días antes de la última vela H1 (la fuente solo da días cerrados).
    Los activos sin historia (`[X5V5-O3]` a `O5`) salen con `—` y no se marcan.
  - X3 se calcula desde las velas H1 (`X5V5_estado.py`), así que llega hasta donde lleguen ellas.

Uso:
    python scripts/cobertura_datos.py [--dias 4] [--sin-x3]
Sale con código 1 si hay algo marcado.
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

sys.path.insert(0, str(Path(__file__).parent))

import config as gc  # noqa: E402
import X3_technical_features as x3  # noqa: E402
import X5V5_estado as estado  # noqa: E402
import X5V5_x2_historia as historia  # noqa: E402

TOLERANCIA_X3 = 1e-6


# ─── X3 calculado aparte (sin pandas rolling/ewm) ────────────────────────────

def _ewm(x: np.ndarray, alfa: float) -> np.ndarray:
    out = np.full(len(x), np.nan)
    previo = np.nan
    for i, v in enumerate(x):
        if not np.isnan(v):
            previo = v if np.isnan(previo) else previo + alfa * (v - previo)
        out[i] = previo
    return out


def _ventana(x: np.ndarray, w: int, f) -> np.ndarray:
    out = np.full(len(x), np.nan)
    if len(x) >= w:
        out[w - 1:] = f(sliding_window_view(x, w))
    return out


def _atras(x: np.ndarray, k: int) -> np.ndarray:
    out = np.full(len(x), np.nan)
    out[k:] = x[:-k]
    return out


def x3_aparte(high: np.ndarray, low: np.ndarray, close: np.ndarray) -> dict:
    v = gc.X3_VENTANAS
    out = {}
    with np.errstate(divide='ignore', invalid='ignore'):
        for w in v['sma']:
            out[f'sma_{w}'] = _ventana(close, w, lambda m: m.mean(axis=1))
            out[f'sma_dist_{w}'] = 1 - out[f'sma_{w}'] / close
        for w in v['ema']:
            out[f'ema_{w}'] = _ewm(close, 2 / (w + 1))
            out[f'ema_dist_{w}'] = 1 - out[f'ema_{w}'] / close

        w = v['rsi']
        delta = close - _atras(close, 1)
        sube = _ewm(np.where(np.isnan(delta), np.nan, np.maximum(delta, 0)), 1 / w)
        baja = _ewm(np.where(np.isnan(delta), np.nan, np.maximum(-delta, 0)), 1 / w)
        out[f'rsi_{w}'] = np.where(baja == 0, np.nan, 100 * sube / (sube + baja))

        rapida, lenta, senal = v['macd']
        out['macd'] = _ewm(close, 2 / (rapida + 1)) - _ewm(close, 2 / (lenta + 1))
        out['macd_signal'] = _ewm(out['macd'], 2 / (senal + 1))
        out['macd_hist'] = out['macd'] - out['macd_signal']

        w = v['atr']
        previo = _atras(close, 1)
        rango = np.fmax(high - low, np.fmax(np.abs(high - previo), np.abs(low - previo)))
        out[f'atr_{w}'] = _ewm(rango, 1 / w)
        out['atr_pct'] = out[f'atr_{w}'] / close

        w, k = v['bb']
        media = _ventana(close, w, lambda m: m.mean(axis=1))
        desvio = _ventana(close, w, lambda m: np.sqrt(((m - m.mean(axis=1, keepdims=True)) ** 2).mean(axis=1)))
        out['bb_width'] = 2 * k * desvio / media
        out['bb_pos'] = (close - (media - k * desvio)) / (2 * k * desvio)

        for w in v['roc']:
            out[f'roc_{w}'] = close / _atras(close, w) - 1

        retorno = np.log(close) - np.log(_atras(close, 1))
        for w, nombre in zip(v['vol'], ('vol_24h', 'vol_7d')):
            out[nombre] = _ventana(retorno, w, lambda m: m.std(axis=1, ddof=1)) * np.sqrt(8760)

        for w in v['drawdown']:
            out[f'drawdown_{w}'] = close / _ventana(close, w, lambda m: m.max(axis=1)) - 1

        for w in v['trend_slope']:
            x = np.arange(w) - (w - 1) / 2
            out[f'trend_slope_{w}'] = _ventana(close, w, lambda m: m @ x / (x @ x)) * w / close
    return out


def contrastar_x3(h1: pd.DataFrame) -> list:
    """Indicadores del estado que no calzan con el cálculo aparte; vacío si calzan todos."""
    df = h1.sort_values('DateTime').drop_duplicates('DateTime').reset_index(drop=True)
    tabla = x3._calcular_todos_indicadores(df, set()).drop(columns=estado.X3_CON_SOPORTES + ['datetime'])
    aparte = x3_aparte(*(df[c].to_numpy(dtype=float) for c in ('High', 'Low', 'Close')))
    if set(tabla.columns) != set(aparte):
        return sorted(set(tabla.columns) ^ set(aparte))
    malos = []
    for c in tabla.columns:
        a, b = tabla[c].to_numpy(dtype=float), aparte[c]
        # pandas acumula redondeo en la desviación móvil: en ventanas casi planas `bb_pos` difiere cerca de 3e-8.
        if not np.allclose(a, b, rtol=TOLERANCIA_X3, atol=TOLERANCIA_X3, equal_nan=True):
            malos.append(c)
    return malos


# ─── Cobertura ───────────────────────────────────────────────────────────────

def _ultimo_dia(carpeta: Path, activo: str):
    ruta = carpeta / f'{activo}.parquet'
    if not ruta.exists():
        return None
    return pd.read_parquet(ruta, columns=['DateTime'])['DateTime'].max().normalize()


def fechas(activo: str) -> dict:
    h1 = _ultimo_dia(gc.CARPETA_DATA, activo)
    periodos = estado._leer_historial_x2(activo)
    diaria = historia.leer(activo)
    return {
        'H1': h1,
        'M1': _ultimo_dia(gc.CARPETA_DATA_MINUTO, activo),
        'X2': max(pd.Timestamp(p['periodo_fin']) for p in periodos) if periodos else None,
        'X2 historia': diaria.dropna(how='all').index.max() if len(diaria) else None,
        'X3': h1,
    }


def atrasadas(activo: str, f: dict, hoy: pd.Timestamp, dias: int) -> set:
    h1 = f['H1']
    limite_velas = hoy.normalize() - pd.Timedelta(days=dias)
    malas = {c for c in ('H1', 'M1', 'X3') if f[c] is None or f[c] < limite_velas}
    referencia = h1 if h1 is not None else limite_velas
    if f['X2'] is None or f['X2'] < referencia - pd.Timedelta(days=1):
        malas.add('X2')
    if activo in historia.FUENTES and (f['X2 historia'] is None
                                       or f['X2 historia'] < referencia - pd.Timedelta(days=2)):
        malas.add('X2 historia')
    return malas


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--dias', type=int, default=4)
    ap.add_argument('--sin-x3', action='store_true', help='no contrastar los indicadores de X3')
    args = ap.parse_args(argv)

    hoy = pd.Timestamp.now()
    columnas = ['H1', 'M1', 'X2', 'X2 historia', 'X3']
    print(f'{"activo":<8}' + ''.join(f'{c:<14}' for c in columnas) + ('' if args.sin_x3 else 'indicadores X3'))
    marcados = 0
    for activo in gc.VALORES:
        f = fechas(activo)
        malas = atrasadas(activo, f, hoy, args.dias)
        linea = f'{activo:<8}'
        for c in columnas:
            texto = '—' if f[c] is None else f'{f[c]:%Y-%m-%d}'
            linea += f'{texto + (" *" if c in malas else ""):<14}'
        if not args.sin_x3 and f['H1'] is not None:
            malos = contrastar_x3(estado._leer_h1(activo))
            linea += 'calzan' if not malos else 'no calzan: ' + ', '.join(malos)
            marcados += bool(malos)
        print(linea)
        marcados += len(malas)
    print(f'\n{marcados} marcas (* = atrasado, referencia {hoy:%Y-%m-%d}).' if marcados else '\nTodo al día.')
    return 1 if marcados else 0


if __name__ == '__main__':
    sys.exit(main())
