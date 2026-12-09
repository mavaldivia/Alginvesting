"""[X5V4-Q3] Tope según cómo viene la cuenta contra la fija de la demo (BTCUSD). Criterio y reglas A, B y C: `decisiones.md` (X5V4-Q1).

Mismas iteraciones que `resources/x5/v4/BTCUSD_s{SEMILLA}/` (cada una es función de `(semilla, id)`: mismos `t`, `t2`, `N`, soportes y velas);
cambia solo el tope. La fija es la de la demo (`A`, `B`, pérdida máxima y `TOPE_OA_FRACCION` de `config.py`); A, B y C usan ese mismo tope como base.

    caffeinate -i python X5/verificaciones_v4/20_q3_regla_cuenta.py correr --semilla 0 --n 50000 --procesos 7
    caffeinate -i python X5/verificaciones_v4/20_q3_regla_cuenta.py analizar --semilla 0
    # confirmación de la ganadora con semilla nueva (BTCUSD_s2): correr/analizar con --semilla 2 --reglas fija,B

`correr` es reanudable (un archivo por lote en `resources/x5/v4_q3/BTCUSD_s{SEMILLA}/`, escritura atómica). `analizar` escribe los CSV en la misma carpeta.
"""
import argparse
import os
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / 'scripts'))
import config as gc  # noqa: E402
import reglas_ordenes as reglas  # noqa: E402
import X4_v4_recolector as r  # noqa: E402
import X5V4_objetivo as ob  # noqa: E402
import X5V4_recolectar as rec  # noqa: E402
import X5V4_sampleo as s  # noqa: E402

ACTIVO = 'BTCUSD'
SALIDA = RAIZ / 'resources' / 'x5' / 'v4_q3'
CAPITAL = 3000.0
NOMBRES = ('fija', 'A', 'B', 'C')
BOOTSTRAP = 5000
_LOTE = re.compile(r'lote_(\d+)_(\d+)\.parquet$')
_DATOS = None


def configuraciones(nombres) -> list:
    """Una `Params` por nombre; todas con A, B y pérdida máxima de la demo y el tope de la demo como base."""
    a, b, pm = gc.A[ACTIVO], gc.B[ACTIVO], gc.PERDIDA_MAX[ACTIVO]
    return [r.construir_params(ACTIVO, a, b / a, pm, gc.TOPE_OA_FRACCION, CAPITAL,
                               None if n == 'fija' else reglas.REGLAS_CUENTA[n]) for n in nombres]


def fila(it: s.Iteracion, nombre: str, res: dict) -> dict:
    """ΔP&L `res` con la misma regla de `12_c1_riesgo.cargar`: una cuenta quemada se cierra al valor de su día de quema."""
    v = np.array([CAPITAL] + rec.curva_diaria(res['curva'], it.t2, it.T.days))
    valor = res['curva']['valor'].to_numpy()
    quemada = res['ts_quemado'] is not None
    if quemada:
        dia = int(np.clip((res['ts_quemado'] - it.t2) // pd.Timedelta(days=1), 0, it.T.days - 1))
        delta = max(v[dia + 1], 0.0) - CAPITAL
    else:
        delta = float(res['resultado_usd'])
    return {'id': it.id, 'config': nombre, 't2': it.t2, 'res': delta, 'resultado_usd': float(res['resultado_usd']),
            'valor_min_usd': float(valor.min()), 'quemada': quemada, 'max_oa': res['max_oa'],
            'tope_activado': res['tope_activado'], 'n_compras': int(res['soportes']['compras'].sum())}


def _iniciar(datos=None):
    global _DATOS
    _DATOS = datos if datos is not None else r.cargar_datos(ACTIVO)


def _lote(carpeta: Path, semilla: int, nombres: tuple, i0: int, i1: int):
    velas, minutos = _DATOS
    params = configuraciones(nombres)
    filas = []
    for i in range(i0, i1):
        it = s.muestrear(velas, ACTIVO, semilla, i, k=0)._replace(configs=params)
        filas += [fila(it, n, x) for n, x in zip(nombres, s.correr(it, minutos))]
    destino = carpeta / f'lote_{i0:07d}_{i1:07d}.parquet'
    tmp = destino.with_name('.' + destino.name + '.tmp')
    pd.DataFrame(filas).to_parquet(tmp, index=False)
    os.replace(tmp, destino)


def correr(semilla: int, n: int, nombres: tuple, lote: int, procesos: int):
    carpeta = SALIDA / f'{ACTIVO}_s{semilla}'
    carpeta.mkdir(parents=True, exist_ok=True)
    hechos = {tuple(map(int, m.groups())) for f in carpeta.glob('lote_*.parquet') if (m := _LOTE.search(f.name))}
    lotes = [(i0, min(i0 + lote, n)) for i0 in range(0, n, lote) if (i0, min(i0 + lote, n)) not in hechos]
    faltan = sum(b - a for a, b in lotes)
    print(f'{carpeta.name}: {n - faltan}/{n} iteraciones hechas; faltan {faltan} ({procesos} procesos, {nombres})', flush=True)
    inicio, hechas = time.time(), 0

    def avance(k):
        nonlocal hechas
        hechas += k
        seg = time.time() - inicio
        resto = seg / hechas * (faltan - hechas)
        print(f'  {hechas}/{faltan} ({hechas / faltan:.0%}) | {seg / hechas:.2f} s por iteración | quedan {timedelta(seconds=int(resto))} '
              f'| termina ~{datetime.now() + timedelta(seconds=resto):%d-%m %H:%M}', flush=True)

    if procesos == 1:
        _iniciar()
        for i0, i1 in lotes:
            _lote(carpeta, semilla, nombres, i0, i1)
            avance(i1 - i0)
        return
    with ProcessPoolExecutor(procesos, initializer=_iniciar) as pool:
        futuros = {pool.submit(_lote, carpeta, semilla, nombres, i0, i1): i1 - i0 for i0, i1 in lotes}
        try:
            for f in as_completed(futuros):
                f.result()
                avance(futuros[f])
        except BaseException:
            pool.shutdown(wait=False, cancel_futures=True)
            raise


# ─── Análisis ──────────────────────────────────────────────────────────────────

def cargar(semilla: int) -> pd.DataFrame:
    d = pd.concat([pd.read_parquet(f) for f in sorted((SALIDA / f'{ACTIVO}_s{semilla}').glob('lote_*.parquet'))], ignore_index=True)
    d['anio'] = d['t2'].dt.year
    d['mes'] = d['t2'].dt.to_period('M').astype(str)
    d['casi'] = (d['valor_min_usd'] < ob.HOLGURA * CAPITAL).astype(float)
    return d


def intervalo(dif: pd.Series, mes: pd.Series, rng) -> tuple:
    """Media de `dif` e intervalo del 90 % por bootstrap en bloques de mes de `t2` (se remuestrean meses completos)."""
    g = pd.DataFrame({'dif': dif.to_numpy(), 'mes': mes.to_numpy()}).groupby('mes')['dif'].agg(['sum', 'count'])
    suma, cuenta = g['sum'].to_numpy(), g['count'].to_numpy()
    k = rng.integers(0, len(g), (BOOTSTRAP, len(g)))
    medias = suma[k].sum(axis=1) / cuenta[k].sum(axis=1)
    return float(dif.mean()), float(np.percentile(medias, 5)), float(np.percentile(medias, 95))


def analizar(semilla: int, nombres: tuple):
    d = cargar(semilla)
    rng = np.random.default_rng(0)
    ancho = d.pivot(index='id', columns='config', values='res')
    print(f'BTCUSD_s{semilla}: {ancho.shape[0]} iteraciones con todas las configuraciones ({", ".join(ancho.columns)})')
    if ancho.isna().any().any():
        sys.exit('hay iteraciones sin alguna configuración: completar con `correr`')

    print('\n== Por configuración ==')
    cab = {n: {**ob.evaluar(g['res'], g['quemada'], g['valor_min_usd']), 'quemadas': int(g['quemada'].sum()),
               'max_oa_prom': g['max_oa'].mean(), 'tope_act_%': 100 * g['tope_activado'].mean()} for n, g in d.groupby('config')}
    print(pd.DataFrame(cab).T.round(3).to_string())

    pivote = {c: d.pivot(index='id', columns='config', values=c) for c in ('res', 'casi')}
    meses = d[d['config'] == 'fija'].set_index('id')['mes']
    anios = d[d['config'] == 'fija'].set_index('id')['anio']
    filas = []
    for n in (x for x in nombres if x != 'fija'):
        dg = pivote['res'][n] - pivote['res']['fija']
        dc = pivote['casi'][n] - pivote['casi']['fija']
        m, lo, hi = intervalo(dg, meses, rng)
        mc, clo, chi = intervalo(dc, meses, rng)
        por_anio = dg.groupby(anios).mean()
        c = {'1 ganancia (límite inf > 0)': lo > 0, '2 sin quemadas': int(d[d['config'] == n]['quemada'].sum()) == 0,
             '3 p_casi (límite sup <= +1 pt)': chi <= 0.01, '4 mejor en >= 3 de 4 años': int((por_anio > 0).sum()) >= 3}
        gn = d[d['config'] == n]
        filas.append({'regla': n, 'dif_media': m, 'ic90_inf': lo, 'ic90_sup': hi, 'dif_p_casi_pt': 100 * mc, 'p_casi_ic90_sup_pt': 100 * chi,
                      'dif_cvar10': ob.evaluar(gn['res'], gn['quemada'], gn['valor_min_usd'])['cvar10']
                      - ob.evaluar(d[d['config'] == 'fija']['res'], d[d['config'] == 'fija']['quemada'],
                                   d[d['config'] == 'fija']['valor_min_usd'])['cvar10'],
                      **{f'dif_{a}': v for a, v in por_anio.items()}, **c, 'cumple_las_4': all(c.values())})
    out = pd.DataFrame(filas).set_index('regla')
    print('\n== Cada regla contra la fija (diferencia pareada, USD; intervalo del 90 % en bloques de mes) ==')
    print(out.round(3).T.to_string())
    out.to_csv(SALIDA / f'{ACTIVO}_s{semilla}' / 'q3_criterio.csv')
    pd.DataFrame(cab).T.to_csv(SALIDA / f'{ACTIVO}_s{semilla}' / 'q3_configs.csv')
    ok = out[out['cumple_las_4']]
    print('\nGanadora:', 'ninguna cumple las 4 condiciones' if ok.empty else ok['dif_media'].idxmax())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('paso', choices=('correr', 'analizar'))
    ap.add_argument('--semilla', type=int, default=0)
    ap.add_argument('--n', type=int, default=50000)
    ap.add_argument('--reglas', default=','.join(NOMBRES), help='configuraciones separadas por coma (incluye `fija`)')
    ap.add_argument('--lote', type=int, default=20)
    ap.add_argument('--procesos', type=int, default=max(1, (os.cpu_count() or 2) - 1))
    a = ap.parse_args()
    nombres = tuple(a.reglas.split(','))
    if 'fija' not in nombres or not set(nombres) <= set(NOMBRES):
        sys.exit(f'--reglas debe incluir `fija` y usar solo {NOMBRES}')
    if a.paso == 'correr':
        correr(a.semilla, a.n, nombres, a.lote, a.procesos)
    else:
        analizar(a.semilla, nombres)


if __name__ == '__main__':
    main()
