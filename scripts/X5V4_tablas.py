"""
X5V4_tablas.py

Tablas de entrenamiento de X5 v4 (`[X5V4-B3]`): une lo recolectado por `X5V4_recolectar.py` con el estado `s_t`, el
escenario `h_t` y `s_t2`, en las dos formas de entregar `η_t` (los soportes) a un modelo.

    caffeinate -i python scripts/X5V4_tablas.py --activo BTCUSD --semilla 0

Salida, en `resources/x5/v4/{ACTIVO}_s{SEMILLA}/entrenamiento/` (fuera de git):
  - `contexto.parquet`: una fila por (iteración `id`, configuración `config`). Es la tabla de la versión 1.
      * `t`, `t2`, `n` (cantidad de soportes sorteada).
      * `s_*`: `ESTADO_BASE` en `t`. `s2_*`: `ESTADO_BASE` en la última vela cerrada antes de `t2` (misma convención que
        `s_t`: el futuro parte con la apertura de `t2`, así que `s2` no puede incluir esa vela). `h_*`: `ESCENARIO_BASE`
        sobre [`t2`, `t2 + T`).
      * `y_t` rápido: `a`, `factor_b`, `perdida_max`, `tope` (NaN cuando `sin_tope`; rellenar según el modelo).
      * salidas: `resultado_usd` (ΔP&L), `caida_max_usd`, `quemada`; `exacta` = el tope no se activó y ningún salto
        cruzó 2 o más OE: solo ahí lo que rindió cada soporte no depende de los otros (con tope activado, una compra
        evitada en un soporte la hace otro), así que la versión 2 es una descomposición fiel solo en las `exacta`.
        La suma de los soportes de una configuración da `resultado_usd` siempre (es contabilidad).
      * versión 1: `n_tramo_0..9` = cuántos soportes hay en cada tramo de distancia al precio de `t` (`TRAMOS`).
  - `soportes_ml/lote_*.parquet` (mismos lotes que `soportes`): versión 2, una fila por (`id`, `config`, soporte). `j` es
    la posición de menor a mayor precio, `pos` = j / (soportes − 1), `distancia_t`, `gap_abajo` y `gap_arriba` (distancia al
    vecino, en proporción al precio de `t`; 0 en el extremo sin vecino) y lo que rindió cada soporte (`compras`,
    `cerrado_usd`, `abierto_usd`, `peor_flotante_usd`). No repite `s_t`, `h_t` ni `y_t`: se unen con `contexto` por
    (`id`, `config`), lo que evita copiarlos 27 millones de veces.
"""

import argparse
import os
from pathlib import Path

import numpy as np
import pandas as pd

import config as gc
import X4_v4_recolector as r
import X5V4_escenario as esc
import X5V4_estado as est

# Bordes interiores de los tramos de distancia (soporte / precio_t − 1); cada tramo es [borde, borde siguiente).
TRAMOS = (-0.60, -0.40, -0.25, -0.10, 0.0, 0.10, 0.25, 0.50, 1.00)
COLUMNAS_TRAMOS = [f'n_tramo_{k}' for k in range(len(TRAMOS) + 1)]


def contar_tramos(distancias) -> np.ndarray:
    """Cuántas `distancias` caen en cada tramo de `TRAMOS` (suma = len(distancias))."""
    return np.bincount(np.digitize(np.asarray(distancias, dtype=float), TRAMOS), minlength=len(TRAMOS) + 1)


def _en(tabla: pd.DataFrame, fechas, prefijo: str, anterior: bool = False) -> pd.DataFrame:
    """Filas de `tabla` en `fechas` (o en la vela anterior a cada una), con columnas `{prefijo}{nombre}`."""
    pos = tabla.index.searchsorted(pd.DatetimeIndex(fechas))
    if anterior:
        pos = pos - 1
    out = tabla.iloc[pos].add_prefix(prefijo)
    out.index = range(len(out))
    return out


def tabla_contexto(iteraciones: pd.DataFrame, configs: pd.DataFrame, velas: pd.DataFrame) -> pd.DataFrame:
    """Tabla de la versión 1 (ver el docstring del módulo). `velas`: H1 indexadas por DateTime."""
    it = iteraciones.sort_values('id').reset_index(drop=True)
    estado = est.calcular_estado(velas)[list(est.ESTADO_BASE)]
    hs = []
    for dias, grupo in it.groupby('T_dias'):
        h = esc.calcular_escenarios(velas, grupo['t2'], pd.Timedelta(days=dias))[list(esc.ESCENARIO_BASE)]
        h.index = grupo.index
        hs.append(h)
    base = pd.concat([
        it[['id', 't', 't2', 'n']],
        _en(estado, it['t'], 's_'),
        _en(estado, it['t2'], 's2_', anterior=True),
        pd.concat(hs).sort_index().add_prefix('h_'),
        pd.DataFrame([contar_tramos(np.asarray(s) / p - 1) for s, p in zip(it['soportes'], it['precio_t'])],
                     columns=COLUMNAS_TRAMOS),
    ], axis=1)
    c = configs.drop(columns=['curva_valor'], errors='ignore')
    c = c.assign(sin_tope=c['tope'].isna(), quemada=c['ts_quemado'].notna(),
                 exacta=~c['tope_activado'] & (c['compras_en_salto_multiple'] == 0))
    c = c[['id', 'config', 'a', 'factor_b', 'perdida_max', 'tope', 'sin_tope',
           'resultado_usd', 'caida_max_usd', 'quemada', 'exacta']]
    return base.merge(c, on='id', how='right', validate='one_to_many').sort_values(['id', 'config']).reset_index(drop=True)


def tabla_soportes(soportes: pd.DataFrame) -> pd.DataFrame:
    """Tabla de la versión 2 para un trozo de la tabla `soportes` con iteraciones completas."""
    s = soportes.sort_values(['id', 'config', 'soporte']).reset_index(drop=True)
    g = s.groupby(['id', 'config'], sort=False)['distancia_t']
    s['j'] = g.cumcount().astype('int16')
    s['pos'] = s['j'] / (g.transform('size') - 1)
    s['gap_abajo'] = (s['distancia_t'] - g.shift(1)).fillna(0.0)
    s['gap_arriba'] = (g.shift(-1) - s['distancia_t']).fillna(0.0)
    return s[['id', 'config', 'j', 'pos', 'distancia_t', 'gap_abajo', 'gap_arriba',
              'compras', 'cerrado_usd', 'abierto_usd', 'peor_flotante_usd']]


def _escribir(df: pd.DataFrame, destino: Path):
    tmp = destino.with_name(destino.name + '.tmp')
    df.to_parquet(tmp, index=False)
    os.replace(tmp, destino)


def construir(carpeta: Path, velas: pd.DataFrame) -> pd.DataFrame:
    """Escribe `contexto.parquet` y `soportes_ml/` en `carpeta/entrenamiento/`; devuelve `contexto`."""
    salida = carpeta / 'entrenamiento'
    (salida / 'soportes_ml').mkdir(parents=True, exist_ok=True)
    contexto = tabla_contexto(pd.read_parquet(carpeta / 'iteraciones'), pd.read_parquet(carpeta / 'configs'), velas)
    _escribir(contexto, salida / 'contexto.parquet')
    lotes = sorted((carpeta / 'soportes').glob('lote_*.parquet'))
    for k, archivo in enumerate(lotes, 1):
        _escribir(tabla_soportes(pd.read_parquet(archivo)), salida / 'soportes_ml' / archivo.name)
        if k % 250 == 0 or k == len(lotes):
            print(f'soportes_ml: {k}/{len(lotes)} lotes')
    return contexto


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--activo', default='BTCUSD')
    ap.add_argument('--semilla', type=int, default=0)
    args = ap.parse_args()
    velas_h1, _ = r.cargar_datos(args.activo)
    ctx = construir(Path(gc.CARPETA_X5_V4) / f'{args.activo}_s{args.semilla}', velas_h1)
    print(f'contexto: {ctx.shape}, NaN en entradas: {int(ctx.drop(columns=["tope"]).isna().sum().sum())}')
