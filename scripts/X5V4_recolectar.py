"""
X5V4_recolectar.py

Recolector de X5 v4 (`[X5V4-A5]`): corre las iteraciones de `X5V4_sampleo` con el simulador de `X4_v4_recolector` y las
guarda en `resources/x5/v4/{ACTIVO}_s{SEMILLA}/` (fuera de git).

    caffeinate -i python scripts/X5V4_recolectar.py --activo BTCUSD --semilla 0 --n 500 --procesos 6

Repetir el mismo comando retoma donde quedó; con un `--n` mayor, agrega iteraciones.

Qué se guarda (tres tablas Parquet, una carpeta cada una; se leen con `pd.read_parquet(carpeta / 'configs')`):
  - `iteraciones`: una fila por iteración: id, semilla, activo, versión del código, `t`, `t2`, `T_dias`, `n`,
    `factor` (C_t / O_t2), `precio_t` (C_t) y `soportes` (η_t, en precios de `t`).
  - `configs`: una fila por (iteración, configuración rápida `config`): los parámetros (`a`, `factor_b`, `perdida_max`,
    `tope`; NaN = sin tope), el resultado en USD respecto del capital (`resultado_usd` = ΔP&L, `cerrado_usd`,
    `abierto_usd`), `valor_min_usd` y `caida_max_usd` (valor de la cuenta y mayor caída desde un máximo, ambos medidos
    en los cierres horarios, no dentro de la hora), `max_oa`, `tope_activado`, `ts_quemado` (NaT = no se habría
    quemado), `n_compras` y `n_cierres` (para cobrar spread después), contadores del simulador y `curva_valor`: valor de
    la cuenta al cierre de cada día desde `t2` (`T_dias` valores; un día sin velas repite el anterior).
  - `soportes`: una fila por (iteración, configuración, soporte): `soporte`, `distancia_t` (soporte / precio_t − 1),
    `compras`, `cerrado_usd`, `abierto_usd` y `peor_flotante_usd`.

Cómo se reanuda y se paraleliza: el trabajo se parte en lotes de iteraciones consecutivas; cada lote lo corre un proceso
y escribe un archivo `lote_{i0}_{i1}.parquet` (i1 excluido) en cada tabla, siempre vía archivo temporal y `os.replace`.
`configs` se escribe al final: un lote existe solo si está en `configs`, y lo que quede a medias en las otras tablas se
borra al arrancar. Como cada iteración es función de (semilla, id), repetir un lote da lo mismo.

`manifiesto.json` guarda el activo, la semilla y los parámetros de `X5_sampleo_config`: si cambian entre corridas, se
corta en vez de mezclar iteraciones con reglas distintas (la versión del código queda por iteración).
"""

import argparse
import json
import os
import re
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

import config as gc
import X4_v4_recolector as r
import X5_sampleo_config as cfg
import X5V4_sampleo as s

TABLAS = ('iteraciones', 'soportes', 'configs')  # `configs` va última: confirma el lote
_LOTE = re.compile(r'lote_(\d+)_(\d+)\.parquet$')
_DATOS = None  # (velas, minutos) del proceso; los carga `_iniciar`


# ─── Qué se guarda ─────────────────────────────────────────────────────────────

def curva_diaria(curva: pd.DataFrame, t2: pd.Timestamp, dias: int) -> list:
    """Valor de la cuenta al cierre de cada día desde `t2` (día k = [t2 + k, t2 + k + 1) días). Sin velas, el anterior."""
    dia = ((curva['ts'] - t2) // pd.Timedelta(days=1)).to_numpy()
    cierre = pd.Series(curva['valor'].to_numpy()).groupby(dia).last()
    return cierre.reindex(range(dias)).ffill().to_numpy().tolist()


def filas_iteracion(it: s.Iteracion, resultados: list, version: str) -> tuple:
    """(fila de `iteraciones`, filas de `configs`, DataFrame de `soportes`) de una iteración ya simulada."""
    dias = it.T.days
    iteracion = {'id': it.id, 'semilla': it.semilla, 'activo': it.configs[0].activo, 'version': version, 't': it.t,
                 't2': it.t2, 'T_dias': dias, 'n': len(it.soportes), 'factor': it.factor, 'precio_t': it.precio_t,
                 'soportes': list(it.soportes)}
    configs, soportes = [], []
    for c, (p, res) in enumerate(zip(it.configs, resultados)):
        valor = res['curva']['valor'].to_numpy()
        pico = np.maximum.accumulate(np.concatenate([[p.capital], valor]))[1:]
        configs.append({
            'id': it.id, 'config': c, 'a': p.a, 'factor_b': p.b / p.a, 'perdida_max': p.perdida_max,
            'tope': np.nan if p.tope is None else p.tope,
            'resultado_usd': float(res['resultado_usd']), 'cerrado_usd': float(res['cerrado_usd']),
            'abierto_usd': float(res['abierto_usd']),  # float: si todo el lote es 0, pandas lo guarda int64 y rompe la lectura
            'valor_min_usd': float(valor.min()), 'caida_max_usd': float((pico - valor).max()),
            'max_oa': res['max_oa'], 'tope_activado': res['tope_activado'],
            'ts_quemado': pd.NaT if res['ts_quemado'] is None else res['ts_quemado'],
            'n_compras': int(res['soportes']['compras'].sum()),
            'n_cierres': int(res['operaciones']['ts_cierre'].notna().sum()),
            'compras_en_salto_multiple': res['compras_en_salto_multiple'],
            'velas_con_minutos': res['velas_con_minutos'], 'velas_sin_m1': res['velas_sin_m1'],
            'curva_valor': curva_diaria(res['curva'], it.t2, dias),
        })
        sop = res['soportes']
        soportes.append(sop.assign(id=it.id, config=c, distancia_t=sop['soporte'] / it.precio_t - 1)[
            ['id', 'config', 'soporte', 'distancia_t', 'compras', 'cerrado_usd', 'abierto_usd', 'peor_flotante_usd']])
    return iteracion, configs, pd.concat(soportes, ignore_index=True)


# ─── Carpeta de la corrida: manifiesto, lotes y reanudación ────────────────────

def version_codigo() -> str:
    """Commit actual; con `+sin_commit` si hay cambios sin commitear en `scripts/`."""
    def git(*args):
        return subprocess.run(['git', *args], cwd=gc.BASE_DIR, capture_output=True, text=True).stdout.strip()
    return (git('rev-parse', '--short', 'HEAD') or 'desconocida') + ('+sin_commit' if git('status', '--porcelain',
                                                                                         '--', 'scripts') else '')


def abrir_corrida(carpeta: Path, activo: str, semilla: int):
    """Crea la carpeta y su manifiesto; si ya existe y el sampleo cambió, no sigue."""
    esperado = {'activo': activo, 'semilla': semilla,
                'sampleo_config': json.loads(json.dumps({k: v for k, v in vars(cfg).items() if k.isupper()}))}
    for tabla in TABLAS:
        (carpeta / tabla).mkdir(parents=True, exist_ok=True)
    ruta = carpeta / 'manifiesto.json'
    if not ruta.exists():
        _escribir_atomico(ruta, json.dumps(esperado, indent=2))
        return
    previo = json.loads(ruta.read_text())
    if previo != esperado:
        distintos = [k for k in esperado if previo.get(k) != esperado[k]]
        raise ValueError(f'{ruta} no coincide con la corrida actual en {distintos}: las iteraciones nuevas se '
                         f'sortearían con reglas distintas. Usa otra semilla o borra la carpeta.')


def _escribir_atomico(ruta: Path, texto: str):
    tmp = ruta.with_name('.' + ruta.name + '.tmp')
    tmp.write_text(texto)
    os.replace(tmp, ruta)


def lotes_hechos(carpeta: Path) -> list:
    """[(i0, i1)] de los lotes confirmados (i1 excluido)."""
    return sorted((int(m[1]), int(m[2])) for p in (carpeta / 'configs').glob('lote_*.parquet')
                  if (m := _LOTE.search(p.name)))


def limpiar_huerfanos(carpeta: Path):
    """Borra temporales y lotes de `iteraciones`/`soportes` que no llegaron a confirmarse en `configs`."""
    confirmados = {p.name for p in (carpeta / 'configs').glob('lote_*.parquet')}
    for tabla in TABLAS:
        for p in (carpeta / tabla).iterdir():
            if p.name.startswith('.lote_') or (p.name.startswith('lote_') and p.name not in confirmados):
                p.unlink()


def pendientes(n: int, hechos: list, lote: int) -> list:
    """[(i0, i1)] de lotes de a lo más `lote` iteraciones consecutivas que cubren los ids de [0, n) aún no hechos."""
    hecho = np.zeros(n, dtype=bool)
    for i0, i1 in hechos:
        hecho[i0:i1] = True
    lotes, i = [], 0
    while i < n:
        if hecho[i]:
            i += 1
            continue
        j = i
        while j < n and not hecho[j] and j - i < lote:
            j += 1
        lotes.append((i, j))
        i = j
    return lotes


def _guardar(carpeta: Path, i0: int, i1: int, tablas: dict):
    nombre = f'lote_{i0:07d}_{i1:07d}.parquet'
    for tabla in TABLAS:
        destino = carpeta / tabla / nombre
        tmp = destino.with_name('.' + nombre + '.tmp')  # oculto: pandas no lo lee como parte de la tabla
        tablas[tabla].to_parquet(tmp, index=False)
        os.replace(tmp, destino)


# ─── Ejecución ─────────────────────────────────────────────────────────────────

def _iniciar(activo: str, datos: tuple | None = None):
    global _DATOS
    _DATOS = datos if datos is not None else r.cargar_datos(activo)


def _correr_lote(carpeta: Path, activo: str, semilla: int, version: str, i0: int, i1: int):
    velas, minutos = _DATOS
    iteraciones, configs, soportes = [], [], []
    for i in range(i0, i1):
        it = s.muestrear(velas, activo, semilla, i)
        a, b, c = filas_iteracion(it, s.correr(it, minutos), version)
        iteraciones.append(a)
        configs += b
        soportes.append(c)
    _guardar(carpeta, i0, i1, {'iteraciones': pd.DataFrame(iteraciones), 'configs': pd.DataFrame(configs),
                               'soportes': pd.concat(soportes, ignore_index=True)})


def ejecutar(destino: Path, activo: str, semilla: int, n: int, lote: int = 20, procesos: int = 1,
             datos: tuple | None = None, version: str | None = None) -> Path:
    """Completa las iteraciones [0, n) de (activo, semilla). `datos` = (velas, minutos) solo se usa con 1 proceso (con
    más, cada proceso carga los suyos)."""
    carpeta = Path(destino) / f'{activo}_s{semilla}'
    abrir_corrida(carpeta, activo, semilla)
    limpiar_huerfanos(carpeta)
    lotes = pendientes(n, lotes_hechos(carpeta), lote)
    faltan = sum(i1 - i0 for i0, i1 in lotes)
    print(f'{carpeta.name}: {n - faltan}/{n} iteraciones hechas; faltan {faltan} en {len(lotes)} lotes '
          f'({procesos} procesos)', flush=True)
    if not lotes:
        return carpeta
    version = version or version_codigo()
    inicio, hechas = time.time(), 0

    def avance(k: int):
        nonlocal hechas
        hechas += k
        seg = time.time() - inicio
        resto = seg / hechas * (faltan - hechas)
        fin = datetime.now() + timedelta(seconds=resto)
        print(f'  {hechas}/{faltan} ({hechas / faltan:.0%}) | {seg / hechas:.1f} s por iteración | quedan '
              f'{timedelta(seconds=int(resto))} | termina ~{fin:%d-%m %H:%M}', flush=True)

    if procesos == 1:
        _iniciar(activo, datos)
        for i0, i1 in lotes:
            _correr_lote(carpeta, activo, semilla, version, i0, i1)
            avance(i1 - i0)
        return carpeta

    with ProcessPoolExecutor(procesos, initializer=_iniciar, initargs=(activo,)) as pool:
        futuros = {pool.submit(_correr_lote, carpeta, activo, semilla, version, i0, i1): i1 - i0 for i0, i1 in lotes}
        try:
            for f in as_completed(futuros):
                f.result()
                avance(futuros[f])
        except BaseException:
            pool.shutdown(wait=False, cancel_futures=True)  # sin esto seguiría con todos los lotes pendientes
            raise
    return carpeta


def main():
    ap = argparse.ArgumentParser(description='Corre y guarda iteraciones de X5 v4.')
    ap.add_argument('--activo', default='BTCUSD')
    ap.add_argument('--semilla', type=int, default=0)
    ap.add_argument('--n', type=int, required=True, help='iteraciones totales (ids 0 a n-1)')
    ap.add_argument('--lote', type=int, default=20, help='iteraciones por archivo y por tarea')
    ap.add_argument('--procesos', type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument('--destino', type=Path, default=gc.CARPETA_X5_V4)
    a = ap.parse_args()
    ejecutar(a.destino, a.activo, a.semilla, a.n, a.lote, a.procesos)


if __name__ == '__main__':
    main()
