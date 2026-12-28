"""
X5V5_x2_historia.py

Historia diaria de las métricas de X2 que no salen de las velas (`[X5V5-O1]`). Plan y calce medido contra el X2 real:
`docs/plans/x5v5_o1_x2_historia.md`.

`resources/x2/historia_{ACTIVO}.parquet` tiene una fila por día de la fuente, ya cerrado: fear_greed, mcap,
supply_ratio, vol_mcap y hash. Los dos momentum no se guardan: `X5V5_estado.py` los calcula desde las velas H1.
Volver a correrlo solo agrega días y rellena vacíos: un valor ya guardado no cambia aunque la fuente lo revise.

Uso:
    python scripts/X5V5_x2_historia.py BTCUSD
"""

import argparse
import sys
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).parent))

import config as gc  # noqa: E402

COLUMNAS = ['fear_greed', 'mcap', 'supply_ratio', 'vol_mcap', 'hash']
FUENTES = {'BTCUSD': {'coinmetrics': 'btc', 'yahoo': 'BTC-USD', 'emision_maxima': 21_000_000}}
DESDE = '2021-12-01'


def ruta(activo: str) -> Path:
    return gc.CARPETA_FUNDAMENTALS / f'historia_{activo}.parquet'


def leer(activo: str) -> pd.DataFrame:
    if not ruta(activo).exists():
        return pd.DataFrame(columns=COLUMNAS, index=pd.DatetimeIndex([]), dtype=float)
    return pd.read_parquet(ruta(activo))


def _pedir(url: str, **params) -> dict:
    r = requests.get(url, params=params, timeout=60)
    r.raise_for_status()
    return r.json()


def _fear_greed() -> pd.Series:
    datos = _pedir('https://api.alternative.me/fng/', limit=0)['data']
    fechas = pd.to_datetime([int(d['timestamp']) for d in datos], unit='s').normalize()
    return pd.Series([float(d['value']) for d in datos], index=fechas).sort_index()


def _coinmetrics(codigo: str) -> pd.DataFrame:
    datos = _pedir('https://community-api.coinmetrics.io/v4/timeseries/asset-metrics', assets=codigo,
                   metrics='CapMrktCurUSD,SplyCur,HashRate', start_time=DESDE, page_size=10000)['data']
    t = pd.DataFrame(datos).drop(columns='asset').set_index('time')
    t.index = pd.to_datetime(t.index).tz_localize(None)
    return t.apply(pd.to_numeric)


def _volumen_yahoo(ticker: str) -> pd.Series:
    import yfinance as yf

    y = yf.download(ticker, start=DESDE, progress=False, auto_adjust=False)
    if y.empty:
        raise RuntimeError(f'Yahoo no devolvió datos de {ticker}')
    y.columns = y.columns.get_level_values(0)
    return y['Volume'].astype(float)


def descargar(activo: str) -> pd.DataFrame:
    f = FUENTES[activo]
    cm = _coinmetrics(f['coinmetrics'])
    t = pd.DataFrame({
        'fear_greed': _fear_greed(),
        'mcap': cm['CapMrktCurUSD'],
        'supply_ratio': cm['SplyCur'] / f['emision_maxima'],
        'vol_mcap': _volumen_yahoo(f['yahoo']) / cm['CapMrktCurUSD'],
        'hash': cm['HashRate'],
    })[COLUMNAS]
    hoy = pd.Timestamp.now(tz='UTC').tz_localize(None).normalize()
    return t[(t.index >= DESDE) & (t.index < hoy)].sort_index()


def guardar(activo: str, nueva: pd.DataFrame) -> pd.DataFrame:
    """Une `nueva` con lo guardado (manda lo guardado) y escribe de forma atómica."""
    previa = leer(activo)
    total = nueva if previa.empty else previa.combine_first(nueva)
    total = total[COLUMNAS].sort_index()
    destino = ruta(activo)
    destino.parent.mkdir(parents=True, exist_ok=True)
    tmp = destino.with_suffix('.tmp')
    total.to_parquet(tmp)
    tmp.replace(destino)
    return total


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('activo', choices=sorted(FUENTES))
    args = ap.parse_args(argv)
    t = guardar(args.activo, descargar(args.activo))
    print(f'{args.activo}: {len(t)} días, de {t.index[0]:%Y-%m-%d} a {t.index[-1]:%Y-%m-%d}; vacíos por columna:')
    print(t.isna().sum().to_string())
    return 0


if __name__ == '__main__':
    sys.exit(main())
