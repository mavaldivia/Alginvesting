"""
X5V5_estado.py

Tabla `S_t` de X5 v5 (`[X5V5-A4]`): una fila por vela H1 con lo que se sabe del mercado de un activo.

La fila de la vela `t` trae lo del instante `t`: su OHLC y volumen y los indicadores de X3 calculados con su cierre. No
mira nada posterior (cada columna usa solo velas ≤ `t`). El atraso va en quien la lee: el motor, al abrir la hora `t`,
toma la última fila anterior a `t` (`Motor._estado`), o sea la vela que ya cerró.

Columnas:
  - Precio: Open, High, Low, Close, Tick_Volume de la vela.
  - X3: los indicadores de `X3_technical_features.py`, importados y sin los tres que dependen de soportes
    (`dist_nearest_support`, `dist_floor_support`, `density_2pct`), porque en v5 los niveles son de la hipótesis.
  - X2: `x2_score`, `x2_score_cross`, `x2_score_tendencia`, `x2_score_media_7d` y `x2_antiguedad_dias`. X2 se publica
    una vez al día, a una hora que el historial no guarda; por eso el score de un día entra recién en las filas del día
    siguiente, y la antigüedad cuenta los días desde el último día que cubrió ese score (1 = publicado ayer). No se
    interpola entre días: sería usar el score del día siguiente. `x2_score_media_7d` es el promedio de los días con
    dato entre los 7 que terminan en ese último día cubierto. Antes del primer dato (2026-06-25) queda vacío.
  - Historia de X2 (`[X5V5-O1]`): `x2_fear_greed`, `x2_mcap`, `x2_supply_ratio`, `x2_vol_mcap`, `x2_hash`
    (de `X5V5_x2_historia.py`), `x2_momentum_7d` y `x2_momentum_30d` (cambio en % del último cierre del día, desde las
    velas H1), cada una con su antigüedad (`..._dias`). Misma regla: el día `d` entra desde `d + 1`. Solo para los
    activos con archivo de historia; en los demás quedan vacías. `x2_hash` no es el `hash` que anotaba X2.
El estado de la cuenta (valor, saldo, OA, caída) no está aquí: depende de la hipótesis y lo agrega el motor.

Uso:
    python scripts/X5V5_estado.py revisar BTCUSD
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))

import config as gc  # noqa: E402
import X3_technical_features as x3  # noqa: E402
import X5V5_x2_historia as historia  # noqa: E402

COLUMNAS_PRECIO = ['Open', 'High', 'Low', 'Close', 'Tick_Volume']
X3_CON_SOPORTES = ['dist_nearest_support', 'dist_floor_support', 'density_2pct']
COLUMNAS_X2 = ['x2_score', 'x2_score_cross', 'x2_score_tendencia', 'x2_score_media_7d', 'x2_antiguedad_dias']
DIAS_MEDIA_X2 = 7
DIAS_MOMENTUM = (7, 30)
METRICAS_X2 = historia.COLUMNAS + [f'momentum_{k}d' for k in DIAS_MOMENTUM]
COLUMNAS_HISTORIA_X2 = [c for m in METRICAS_X2 for c in (f'x2_{m}', f'x2_{m}_dias')]
_CAMPOS_X2 = {'x2_score': 'score', 'x2_score_cross': 'score_cross', 'x2_score_tendencia': 'score_tendencia'}


def _leer_h1(activo: str) -> pd.DataFrame:
    ruta = gc.CARPETA_DATA / f'{activo}.parquet'
    if not ruta.exists():
        raise FileNotFoundError(f'Sin datos de {activo} en {ruta}')
    return pd.read_parquet(ruta)


def _leer_historial_x2(activo: str) -> list:
    ruta = gc.CARPETA_FUNDAMENTALS / 'x2_history.json'
    if not ruta.exists():
        return []
    with open(ruta, encoding='utf-8') as f:
        return [p for p in json.load(f) if p['activo'] == activo]


def _media_diaria_x2(periodos: list) -> pd.Series:
    """Promedio de los últimos `DIAS_MEDIA_X2` días de calendario con dato, para cada día entre el primero y el último."""
    dias = {d: p['score'] for p in periodos for d in pd.date_range(p['periodo_inicio'], p['periodo_fin'])}
    serie = pd.Series(dias, dtype=float).sort_index()
    return serie.reindex(pd.date_range(serie.index[0], serie.index[-1])).rolling(DIAS_MEDIA_X2, min_periods=1).mean()


def _x2_por_hora(horas: pd.DatetimeIndex, periodos: list) -> pd.DataFrame:
    """X2 que rige en cada hora: el último periodo que empezó antes del día de la hora (el día `d − 1` ya terminó)."""
    out = pd.DataFrame(np.nan, index=horas, columns=COLUMNAS_X2)
    if not periodos:
        return out
    periodos = sorted(periodos, key=lambda p: p['periodo_inicio'])
    inicios = pd.to_datetime([p['periodo_inicio'] for p in periodos]).values.astype('datetime64[D]')
    fines = pd.to_datetime([p['periodo_fin'] for p in periodos]).values.astype('datetime64[D]')
    dia = horas.normalize().values.astype('datetime64[D]')
    ayer = dia - np.timedelta64(1, 'D')
    k = np.searchsorted(inicios, ayer, side='right') - 1
    hay = k >= 0
    kk = k[hay]
    ultimo_cubierto = np.minimum(fines[kk], ayer[hay])
    out.loc[hay, 'x2_score_media_7d'] = _media_diaria_x2(periodos).reindex(pd.DatetimeIndex(ultimo_cubierto)).to_numpy()
    for col, campo in _CAMPOS_X2.items():
        out.loc[hay, col] = np.array([periodos[i].get(campo, np.nan) for i in kk], dtype=float)
    out.loc[hay, 'x2_antiguedad_dias'] = (dia[hay] - ultimo_cubierto).astype(int)
    return out


def _historia_por_hora(horas: pd.DatetimeIndex, cierres: pd.Series, diaria: pd.DataFrame) -> pd.DataFrame:
    """Cada métrica en su último día con dato anterior al día de la hora, y cuántos días tiene."""
    out = pd.DataFrame(np.nan, index=horas, columns=COLUMNAS_HISTORIA_X2)
    if diaria.empty:
        return out
    cierre_dia = cierres.resample('D').last()
    series = {m: diaria[m] for m in historia.COLUMNAS}
    for k in DIAS_MOMENTUM:
        series[f'momentum_{k}d'] = cierre_dia.pct_change(k, fill_method=None) * 100
    dia = horas.normalize()
    ayer = dia - pd.Timedelta('1D')
    for metrica, serie in series.items():
        serie = serie.dropna().sort_index()
        k = serie.index.searchsorted(ayer, side='right') - 1
        hay = k >= 0
        out.loc[hay, f'x2_{metrica}'] = serie.to_numpy()[k[hay]]
        out.loc[hay, f'x2_{metrica}_dias'] = (dia[hay] - serie.index[k[hay]]).days
    return out


def tabla_estado(activo: str, h1: pd.DataFrame | None = None, historial_x2: list | None = None,
                 historia_x2: pd.DataFrame | None = None) -> pd.DataFrame:
    """`S_t` de `activo`: índice = apertura de cada vela H1. Lo que no se pasa se lee de disco."""
    h1 = _leer_h1(activo) if h1 is None else h1
    periodos = _leer_historial_x2(activo) if historial_x2 is None else [p for p in historial_x2 if p['activo'] == activo]

    df = h1.copy()
    df['DateTime'] = pd.to_datetime(df['DateTime'])
    df = df.sort_values('DateTime').drop_duplicates('DateTime').reset_index(drop=True)

    indicadores = x3._calcular_todos_indicadores(df, set()).drop(columns=X3_CON_SOPORTES)
    indicadores = indicadores.set_index('datetime')
    indicadores.index.name = 'DateTime'
    precios = df.set_index('DateTime')[COLUMNAS_PRECIO]
    fundamentales = _x2_por_hora(precios.index, periodos)
    diaria = historia.leer(activo) if historia_x2 is None else historia_x2
    metricas = _historia_por_hora(precios.index, precios['Close'], diaria)
    return pd.concat([precios, indicadores, fundamentales, metricas], axis=1)


def revisar(activo: str) -> dict:
    t = tabla_estado(activo)
    grupos = {
        'precio': COLUMNAS_PRECIO,
        'X3': [c for c in t.columns if c not in COLUMNAS_PRECIO + COLUMNAS_X2 + COLUMNAS_HISTORIA_X2],
        'X2': COLUMNAS_X2,
        'X2 historia': COLUMNAS_HISTORIA_X2,
    }
    return {
        'activo': activo, 'filas': len(t), 'desde': t.index[0], 'hasta': t.index[-1],
        'grupos': {g: {'columnas': len(cs),
                       'primera_fila_completa': t[cs].dropna().index.min(),
                       'vacios': int(t[cs].isna().sum().sum())} for g, cs in grupos.items()},
    }


def imprimir_revision(r: dict) -> None:
    print(f'{r["activo"]}: {r["filas"]} filas, de {r["desde"]} a {r["hasta"]}')
    for g, d in r['grupos'].items():
        primera = d['primera_fila_completa']
        print(f'  {g}: {d["columnas"]} columnas, primera fila completa {primera if pd.notna(primera) else "ninguna"},'
              f' {d["vacios"]} vacíos')


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('comando', choices=['revisar'])
    ap.add_argument('activo')
    args = ap.parse_args(argv)
    imprimir_revision(revisar(args.activo))
    return 0


if __name__ == '__main__':
    sys.exit(main())
