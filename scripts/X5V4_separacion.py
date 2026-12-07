"""
X5V4_separacion.py

Separación por tiempo de las iteraciones de X5 v4 (`[X5V4-B4]`): entrenamiento (con sus bloques de validación) y examen final
intocable.

    caffeinate -i python scripts/X5V4_separacion.py --activo BTCUSD --semilla 0

Regla (Mauricio, 2026-12-06): se separa por `t`, el "hoy" de cada iteración, nunca al azar.
  - `t` desde `X5V4_FECHA_INTOCABLE` (config.py): examen final. Se usa una sola vez, al terminar.
  - `t` anterior: entrenamiento, partido en `X5V4_BLOQUES_VALIDACION` bloques de tiempo de igual cantidad de iteraciones.
    En cada pliegue de validación cruzada se valida con un bloque y se entrena con los demás.
  - No hay hueco ni purga: que los futuros `[t2, t2 + T)` de dos iteraciones se traslapen no importa. Lo que sí se exige
    siempre es `t2 <= último día de datos - T`, que ya cumple el sampleo (`X5V4_sampleo.py`).
  - Todas las configuraciones de una iteración (`id`) quedan en la misma parte: se asigna por `id`, no por fila.
  - Como `t2` sale de toda la historia, los futuros del examen pueden haber aparecido en el entrenamiento; el examen
    prueba decisiones con un "hoy" que el modelo no vio, no futuros nunca vistos.

Salida: `resources/x5/v4/{ACTIVO}_s{SEMILLA}/entrenamiento/separacion.parquet` (`id`, `t`, `parte`, `bloque`; `bloque` = -1 en
el examen final).
"""

import argparse

import numpy as np
import pandas as pd

import config as gc

ENTRENA = 'entrena'
INTOCABLE = 'intocable'


def asignar(contexto: pd.DataFrame, fecha_intocable=gc.X5V4_FECHA_INTOCABLE,
            n_bloques: int = gc.X5V4_BLOQUES_VALIDACION) -> pd.DataFrame:
    """Una fila por `id` de `contexto` (columnas `id` y `t`) con `parte` (`ENTRENA`/`INTOCABLE`) y `bloque` (0 a n_bloques − 1
    dentro del entrenamiento, en orden de `t`; −1 en el examen final)."""
    its = contexto[['id', 't']].drop_duplicates('id').sort_values(['t', 'id']).reset_index(drop=True)
    es_examen = its['t'] >= pd.Timestamp(fecha_intocable)
    its['parte'] = np.where(es_examen, INTOCABLE, ENTRENA)
    n_ent = int((~es_examen).sum())
    its['bloque'] = -1
    its.loc[~es_examen, 'bloque'] = np.arange(n_ent) * n_bloques // n_ent
    return its


def pliegues(asignacion: pd.DataFrame):
    """Un par (ids de entrenamiento, ids de validación) por bloque; el examen final nunca aparece."""
    ent = asignacion[asignacion['parte'] == ENTRENA]
    for b in range(int(ent['bloque'].max()) + 1):
        yield ent.loc[ent['bloque'] != b, 'id'].to_numpy(), ent.loc[ent['bloque'] == b, 'id'].to_numpy()


def filas(contexto: pd.DataFrame, asignacion: pd.DataFrame, parte: str, *, examen_final: bool = False) -> pd.DataFrame:
    """Filas de `contexto` de la `parte` pedida. El examen final exige `examen_final=True` (se usa una sola vez)."""
    if parte == INTOCABLE and not examen_final:
        raise ValueError('el examen final se usa una sola vez: pasar examen_final=True solo al terminar')
    return contexto[contexto['id'].isin(asignacion.loc[asignacion['parte'] == parte, 'id'])]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[1])
    ap.add_argument('--activo', required=True)
    ap.add_argument('--semilla', type=int, required=True)
    args = ap.parse_args()
    carpeta = gc.CARPETA_X5_V4 / f'{args.activo}_s{args.semilla}' / 'entrenamiento'
    asignacion = asignar(pd.read_parquet(carpeta / 'contexto.parquet', columns=['id', 't']))
    asignacion.to_parquet(carpeta / 'separacion.parquet', index=False)
    print(f'examen final: t desde {gc.X5V4_FECHA_INTOCABLE}')
    print(asignacion.groupby(['parte', 'bloque'])['t'].agg(iteraciones='size', desde='min', hasta='max').to_string())


if __name__ == '__main__':
    main()
