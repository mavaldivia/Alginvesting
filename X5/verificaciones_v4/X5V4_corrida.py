"""[X5V4-F4d] Qué corrida leen los análisis de X5 v4: `--activo` y `--semilla` (por defecto BTCUSD y 0).

Entrega la carpeta de la corrida, dónde escribir, los tramos de tope y de pérdida máxima (salen de los rangos sorteados, en
`manifiesto.json`) y el caché de `res` (ΔP&L con la cuenta quemada cerrada al quemarse, regla de `12_c1_riesgo.py`).
BTCUSD_s0 sigue escribiendo en `resources/x5/v4_c1/` y `v4_c2/`; las demás, en una subcarpeta con su nombre.
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(RAIZ / 'scripts'))
import config as gc  # noqa: E402

SALIDAS = RAIZ / 'resources' / 'x5'
# Con tope sobre 1,0: fino donde empieza la quema (`P3_resultados.md`: 0 % hasta 1,0; ~19 % desde 2,5).
TOPES_ANCHOS = [0.75, 1.0, 1.25, 1.5, 2.5]


def tramos(rangos: dict) -> SimpleNamespace:
    """Cortes (para `pd.cut`), valor representativo y bordes de cada tramo. Tope hasta 1,0: 5 tramos parejos; más ancho:
    `TOPES_ANCHOS`. Pérdida máxima: 3 tramos parejos."""
    (t0, t1), (p0, p1) = rangos['TOPE_RANGO'], rangos['PERDIDA_MAX_RANGO']
    if t1 <= 1.0:
        tope = [round(float(x), 3) for x in np.linspace(t0, t1, 6)]
    else:
        tope = [t0] + [x for x in TOPES_ANCHOS if t0 < x < t1] + [t1]
    pm = [p0, round(p0 + (p1 - p0) / 3), round(p0 + 2 * (p1 - p0) / 3), p1]
    return SimpleNamespace(
        tope_bordes=tope, tope_cortes=[t0 - 0.001] + tope[1:], tope_max=t1,
        tope_medios=[round((a + b) / 2, 3) for a, b in zip(tope, tope[1:])],
        pm_bordes=pm, pm_cortes=[p0 - 1] + pm[1:], pm_medios=[(a + b) / 2 for a, b in zip(pm, pm[1:])])


def num(x: float) -> str:
    """Borde de un tramo de tope: un decimal, o dos si hacen falta."""
    return f'{x:.1f}' if round(x, 1) == round(x, 2) else f'{x:.2f}'


def corrida(argv: list | None = None) -> SimpleNamespace:
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument('--activo', default='BTCUSD')
    ap.add_argument('--semilla', type=int, default=0)
    a = ap.parse_known_args(sys.argv[1:] if argv is None else argv)[0]
    nombre = f'{a.activo}_s{a.semilla}'
    sub = '' if nombre == 'BTCUSD_s0' else nombre
    carpeta = Path(gc.CARPETA_X5_V4) / nombre
    rangos = json.loads((carpeta / 'manifiesto.json').read_text())['sampleo_config']
    return SimpleNamespace(nombre=nombre, carpeta=carpeta, salida_c1=SALIDAS / 'v4_c1' / sub,
                           salida_c2=SALIDAS / 'v4_c2' / sub, tramos=tramos(rangos))


def resultado(cr: SimpleNamespace) -> pd.DataFrame:
    """(`id`, `config`, `res`). Lee `salida_c1/c_res.parquet`; si falta o no cubre toda la corrida, lo vuelve a armar."""
    cache = cr.salida_c1 / 'c_res.parquet'
    n = ds.dataset(cr.carpeta / 'configs', format='parquet').count_rows()
    if cache.exists():
        r = pd.read_parquet(cache, columns=['id', 'config', 'res'])
        if len(r) == n:
            return r
    spec = importlib.util.spec_from_file_location('c1', AQUI / '12_c1_riesgo.py')
    c1 = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, sys.argv[:1]  # `12` toma su primer argumento como carpeta de salida
    try:
        spec.loader.exec_module(c1)
    finally:
        sys.argv = argv
    c1.CARPETA = cr.carpeta
    # `13_politica_tabulada.py` también lee este caché en BTCUSD_s0 y usa los tramos de `12`
    columnas = ['id', 'config', 'res', 'res_90'] + (['p_bin', 't_bin'] if cr.nombre == 'BTCUSD_s0' else [])
    r = c1.cargar()[columnas]
    cr.salida_c1.mkdir(parents=True, exist_ok=True)
    r.to_parquet(cache)
    return r[['id', 'config', 'res']]
