"""
X5V4_resumen.py

Resumen de una corrida de X5 v4 (`[X5V4-A6]`): velocidad, tamaño en disco, peso del tope y cuentas quemadas, para decidir
cuántas iteraciones recolectar. Solo lee `resources/x5/v4/{ACTIVO}_s{SEMILLA}/`; se puede correr con la recolección en
marcha (los lotes se escriben de forma atómica).

    python scripts/X5V4_resumen.py --activo BTCUSD --semilla 0 --procesos 6

La corrida no guarda cuánto tardó cada iteración: la velocidad sale de la hora en que terminó cada lote (mtime). Inicio =
mtime de `manifiesto.json` (se crea al arrancar); si la corrida se interrumpió y se retomó, pasar `--inicio "AAAA-MM-DD HH:MM"`.
"""

import argparse
import re
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

import config as gc
import X5_sampleo_config as cfg

TABLAS = ('iteraciones', 'configs', 'soportes')
_LOTE = re.compile(r'lote_(\d+)_(\d+)\.parquet$')
_GRUPOS_TOPE = [0.5, 2 / 3, 5 / 6, 1.0]
_ETIQUETAS_TOPE = ['tope 0.50-0.67', 'tope 0.67-0.83', 'tope 0.83-1.00']


def lotes_confirmados(carpeta: Path) -> pd.DataFrame:
    """Un lote por fila (`n` iteraciones, `fin` = hora en que terminó), en orden de término."""
    filas = []
    for p in (carpeta / 'configs').glob('lote_*.parquet'):
        m = _LOTE.search(p.name)
        filas.append({'n': int(m[2]) - int(m[1]), 'fin': p.stat().st_mtime})
    return pd.DataFrame(filas).sort_values('fin', ignore_index=True)


def segundos_por_iteracion(lotes: pd.DataFrame, inicio: float) -> tuple:
    """(desde el inicio, en régimen). El segundo excluye la partida (carga de datos y primer lote de cada proceso) y la
    mide entre el lote de la mitad y el último; `None` si hay menos de 4 lotes."""
    total = (lotes['fin'].iloc[-1] - inicio) / lotes['n'].sum()
    mitad = len(lotes) // 2
    resto = lotes.iloc[mitad + 1:]
    if len(lotes) < 4:
        return total, None
    return total, (lotes['fin'].iloc[-1] - lotes['fin'].iloc[mitad]) / resto['n'].sum()


def miles(n: int) -> str:
    return f'{n:,}'.replace(',', '.')


def bytes_por_tabla(carpeta: Path) -> dict:
    return {t: sum(p.stat().st_size for p in (carpeta / t).glob('lote_*.parquet')) for t in TABLAS}


def tabla_tope(c: pd.DataFrame) -> pd.DataFrame:
    """Por tramo de tope: cuántas configuraciones, cuántas lo activaron, cuántas cruzaron 2 o más OE en un salto, cuántas
    se habrían quemado y el resultado medio."""
    etiqueta = pd.cut(c['tope'], _GRUPOS_TOPE, labels=_ETIQUETAS_TOPE, include_lowest=True).astype(object)
    grupo = etiqueta.where(c['tope'].notna(), 'sin tope')
    g = c.assign(grupo=grupo, activo=c['tope_activado'], salto=c['compras_en_salto_multiple'] > 0,
                 quemada=c['ts_quemado'].notna()).groupby('grupo')
    t = pd.DataFrame({'configs': g.size(), '% tope activado': 100 * g['activo'].mean(),
                      '% salto múltiple': 100 * g['salto'].mean(), '% quemadas': 100 * g['quemada'].mean(),
                      'resultado medio USD': g['resultado_usd'].mean(), 'caída máx media USD': g['caida_max_usd'].mean(),
                      'max_oa mediana': g['max_oa'].median()})
    return t.reindex(['sin tope', *_ETIQUETAS_TOPE]).dropna(how='all')


def main():
    ap = argparse.ArgumentParser(description='Resumen de una corrida de X5 v4 (velocidad, tamaño, tope, quemadas).')
    ap.add_argument('--activo', default='BTCUSD')
    ap.add_argument('--semilla', type=int, default=0)
    ap.add_argument('--procesos', type=int, required=True, help='los de la corrida; da los segundos de CPU por iteración')
    ap.add_argument('--horas', type=float, default=30, help='presupuesto de cómputo para proyectar iteraciones')
    ap.add_argument('--inicio', type=datetime.fromisoformat, default=None)
    ap.add_argument('--destino', type=Path, default=gc.CARPETA_X5_V4)
    a = ap.parse_args()

    carpeta = Path(a.destino) / f'{a.activo}_s{a.semilla}'
    lotes = lotes_confirmados(carpeta)
    if lotes.empty:
        raise SystemExit(f'{carpeta}: aún no hay lotes confirmados.')
    it = pd.read_parquet(carpeta / 'iteraciones', columns=['id', 't2', 'T_dias', 'n'])
    c = pd.read_parquet(carpeta / 'configs', columns=[
        'id', 'config', 'tope', 'resultado_usd', 'caida_max_usd', 'max_oa', 'tope_activado', 'ts_quemado',
        'compras_en_salto_multiple', 'velas_sin_m1'])
    n_it = len(it)

    inicio = a.inicio.timestamp() if a.inicio else (carpeta / 'manifiesto.json').stat().st_mtime
    total, regimen = segundos_por_iteracion(lotes, inicio)
    ref = regimen or total
    print(f'{carpeta.name}: {n_it} iteraciones en {len(lotes)} lotes, {len(c)} configuraciones, '
          f'T = {sorted(it["T_dias"].unique())} días, N de {it["n"].min()} a {it["n"].max()}')

    print('\nVelocidad')
    print(f'  desde el inicio ({datetime.fromtimestamp(inicio):%d-%m %H:%M}): {total:.1f} s por iteración')
    print('  en régimen: ' + (f'{regimen:.1f} s por iteración' if regimen else 'pocos lotes para medirlo'))
    print(f'  CPU: {ref * a.procesos:.1f} s por iteración y proceso ({a.procesos} procesos)')
    n_horas = int(a.horas * 3600 / ref)
    print(f'  en {a.horas:g} h caben ~{miles(n_horas)} iteraciones (referencia del plan: 50.000)')

    print('\nTamaño en disco')
    pesos = bytes_por_tabla(carpeta)
    for t, b in pesos.items():
        print(f'  {t:<12} {b / 1e6:8.1f} MB  ({b / n_it / 1e3:.1f} KB por iteración)')
    por_it = sum(pesos.values()) / n_it
    print(f'  total {sum(pesos.values()) / 1e6:.1f} MB; {miles(n_horas)} iteraciones pesarían ~{por_it * n_horas / 1e9:.1f} GB; '
          f'50.000, ~{por_it * 50_000 / 1e9:.1f} GB')
    print(f'  filas de `soportes`: {miles(ds.dataset(carpeta / "soportes").count_rows())}')

    print('\nTope y cuentas quemadas (por configuración)')
    print(tabla_tope(c).to_string(float_format=lambda x: f'{x:.1f}'))
    quemada = c['ts_quemado'].notna()
    print(f'  iteraciones con al menos una configuración quemada: {100 * quemada.groupby(c["id"]).any().mean():.1f} %')
    dias = (c.loc[quemada, 'ts_quemado'] - c.loc[quemada, 'id'].map(it.set_index('id')['t2'])).dt.days
    if len(dias):
        print(f'  días hasta quemarse (mediana, mín, máx): {dias.median():.0f}, {dias.min()}, {dias.max()}')
    sin_tope_ni_salto = ~c['tope_activado'] & (c['compras_en_salto_multiple'] == 0)
    print(f'  configuraciones exactas para la opción "una fila por soporte" de [B3] (sin tope activado ni salto múltiple): '
          f'{100 * sin_tope_ni_salto.mean():.1f} %')

    print('\nControl')
    print(f'  ids repetidos: {it["id"].duplicated().sum()} | configuraciones por iteración distinta de {cfg.K_CONFIGS}: '
          f'{(c.groupby("id").size() != cfg.K_CONFIGS).sum()} | resultados vacíos: {c["resultado_usd"].isna().sum()} | '
          f'configuraciones con velas sin minutos: {(c["velas_sin_m1"] > 0).sum()}')


if __name__ == '__main__':
    main()
