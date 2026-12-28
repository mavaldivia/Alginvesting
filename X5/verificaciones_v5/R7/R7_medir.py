"""
[X5V5-R7] Cuánto demora hoy un backtesting de cada activo, con 8 procesos en paralelo, para fijar `SEG_BACKTESTING`.

El simulador es entre 1,3 y 3,5 veces más rápido desde `[X5V5-R6]`, pero `SEG_BACKTESTING` (X5V5_activos.py) sigue con los
tiempos de antes y por eso `rango_corridas` deja caber menos corridas de las que caben.

Qué hace, sin tocar la memoria ni `resources/x5/v5/` (solo lee sus `corridas.parquet`):
  1. Por activo, de las hipótesis con variantes ya corridas elige las corridas que más pesan: las que llegaron a más OA a la vez
     (lo que más alarga un backtesting), las de Δ más corto (el generador regenera la grilla más seguido) y las de más niveles.
  2. Las vuelve a correr con el código de hoy en una pool de `--procesos` procesos (lo mismo que hace `X5V5_correr`), cada una con
     sus métricas, y anota cuánto toma cada una con todos los procesos ocupados. Una ronda de calentamiento no se cuenta (la
     primera corrida de un proceso paga el calentamiento de los minutos).
  3. En BTCUSD, además, las corridas con modelo (`rlm`) de la hipótesis de prueba H900 de `[X5V5-D7]`, que alargan la corrida.
  4. Propone `SEG_BACKTESTING` = el promedio de lo medido, redondeado hacia arriba a medio segundo: el tope de 2 horas supone
     rondas de `PROCESOS` corridas, y un promedio es lo que pesa en una tanda de cientos de corridas. Cuánto cabe con eso sale
     de la misma cuenta de `X5V5_hipotesis.corridas_que_caben`.

    caffeinate -i conda run -n revenAI python X5/verificaciones_v5/R7/R7_medir.py
    caffeinate -i conda run -n revenAI python X5/verificaciones_v5/R7/R7_medir.py --activos BTCUSD ETHUSD

Guarda `R7_resultados.json` junto a este archivo (un activo medido de nuevo reemplaza su parte) y lo imprime.
"""

import argparse
import importlib.util
import json
import math
import statistics
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / 'scripts'))

import X5V5_correr as c  # noqa: E402  (antes que pandas y numpy: fija VECLIB_MAXIMUM_THREADS)
import pandas as pd  # noqa: E402
import X5V5_activos as activos  # noqa: E402
import X5V5_hipotesis as h  # noqa: E402
import config as gc  # noqa: E402

D7_TIEMPO = RAIZ / 'X5' / 'verificaciones_v5' / 'D7' / 'D7_tiempo.py'
SALIDA = Path(__file__).resolve().parent / 'R7_resultados.json'
ACTIVOS = list(activos.SEG_BACKTESTING)
POR_CRITERIO = 8     # corridas que aporta cada criterio de peso (hay solapes entre ellos)

_TAREAS: dict = {}   # lo que heredan los procesos de la pool (fork)
_DATOS: tuple = ()


def _medir(clave: str) -> tuple:
    """Una corrida con sus métricas, como `X5V5_correr._una` pero sin escribir nada. Devuelve (clave, segundos)."""
    cargada, valores = _TAREAS[clave]
    t0 = time.perf_counter()
    sim, params, decl = c._armar(cargada, valores, _DATOS)
    res = sim.correr(_DATOS[0])
    c._metricas(cargada.activo, c._tablas(sim, res), res, params, decl)
    return clave, time.perf_counter() - t0


def elegir(activo: str) -> list:
    """[(clave, cargada, Corrida, fila)] de las corridas más pesadas de las hipótesis ya corridas del activo."""
    filas = []
    for ruta in sorted((gc.CARPETA_X5_V5 / activo).glob('H*/corridas.parquet')):
        id_ = ruta.parent.name
        try:
            cargada = h.cargar(activo, id_)
        except h.HipotesisInvalida as e:
            print(f'  {activo} {id_}: no se carga ({e}); se salta')
            continue
        plan = h.plan_de(cargada.declaracion)
        tabla = pd.read_parquet(ruta)
        for fila in tabla.to_dict('records'):
            filas.append((cargada, plan[int(fila['indice'])], fila))
    criterios = [lambda x: (-x[2]['max_oa'], -x[2]['n']),
                 lambda x: (x[2]['delta_h'], -x[2]['n'], -x[2]['max_oa']),
                 lambda x: (-x[2]['n'], -x[2]['max_oa'])]
    elegidas, vistas = [], set()
    for criterio in criterios:
        for cargada, corrida, fila in sorted(filas, key=criterio)[:POR_CRITERIO]:
            clave = f'{cargada.id}#{corrida.indice}'
            if clave not in vistas:
                vistas.add(clave)
                elegidas.append((clave, cargada, corrida, fila))
    return elegidas


def con_modelo_d7() -> list:
    """[(clave, cargada, Corrida)] de las corridas `rlm` de H900 (BTCUSD), con las hipótesis de las que depende armadas aparte."""
    espec = importlib.util.spec_from_file_location('d7_tiempo', D7_TIEMPO)
    d7 = importlib.util.module_from_spec(espec)
    espec.loader.exec_module(d7)
    tmp = Path(tempfile.mkdtemp(prefix='r7_d7_'))
    carpeta = d7.armar_carpeta(tmp)
    minimo, h.MIN_CORRIDAS = h.MIN_CORRIDAS, 1   # H900 es de prueba, con 6 corridas: el mínimo de `[X5V5-R4]` no es para ella
    try:
        cargada = h.cargar('BTCUSD', 'H900', carpeta)
    finally:
        h.MIN_CORRIDAS = minimo
    return [(f'H900#{x.indice}', cargada, x) for x in h.plan_de(cargada.declaracion) if x.valores.d == 'rlm']


def medir_activo(activo: str, procesos: int) -> dict:
    global _DATOS
    ficha = activos.ficha_de(activo)
    t0 = time.perf_counter()
    _DATOS = c._cargar(activo, ficha.inicio)
    print(f'\n{activo}: datos en {time.perf_counter() - t0:.1f} s ({len(_DATOS[0])} velas H1)', flush=True)

    elegidas = elegir(activo)
    if not elegidas:
        raise SystemExit(f'{activo}: no hay hipótesis con variantes ya corridas que medir')
    _TAREAS.clear()
    meta = {}
    for clave, cargada, corrida, fila in elegidas:
        _TAREAS[clave] = (cargada, corrida.valores)
        meta[clave] = {'hipotesis': cargada.id, 'indice': corrida.indice, 'n': fila['n'], 'a': fila['a'],
                       'factor_b': fila['factor_b'], 'delta_h': fila['delta_h'], 'max_oa': int(fila['max_oa']),
                       'compras': int(fila['compras']), 'modelo': False}
    if activo == 'BTCUSD':
        for clave, cargada, corrida in con_modelo_d7():
            v = corrida.valores
            _TAREAS[clave] = (cargada, v)
            meta[clave] = {'hipotesis': cargada.id, 'indice': corrida.indice, 'n': v.n, 'a': v.a, 'factor_b': v.factor_b,
                           'delta_h': v.delta_h, 'max_oa': None, 'compras': None, 'modelo': True}
    claves = list(_TAREAS)
    calentamiento = sorted((k for k in claves if not meta[k]['modelo']), key=lambda k: meta[k]['max_oa'])[:procesos]
    print(f'{activo}: {len(claves)} corridas a medir con {procesos} procesos (más {len(calentamiento)} de calentamiento)', flush=True)

    medidas = {}
    ini = time.perf_counter()
    with ProcessPoolExecutor(max_workers=procesos, mp_context=get_context('fork')) as pool:
        list(pool.map(_medir, calentamiento))
        print(f'  calentamiento listo en {time.perf_counter() - ini:.1f} s', flush=True)
        ini = time.perf_counter()
        for clave, seg in pool.map(_medir, claves):
            medidas[clave] = seg
            print(f'  {clave:>10}  {seg:6.1f} s  (n {meta[clave]["n"]:.0f}, A {meta[clave]["a"]:g}, Δ {meta[clave]["delta_h"]:g} h, '
                  f'OA máx {meta[clave]["max_oa"]}{", modelo rlm" if meta[clave]["modelo"] else ""})', flush=True)
    tanda = time.perf_counter() - ini

    sin_modelo = [s for k, s in medidas.items() if not meta[k]['modelo']]
    con_modelo = [s for k, s in medidas.items() if meta[k]['modelo']]
    media = statistics.fmean(sin_modelo)
    propuesta = max(math.ceil(media * 2) / 2, 0.5)
    caben = max((int(h.HORAS_MAX * 3600 / propuesta) - 1) * h.PROCESOS, 1)   # lo mismo que `h.corridas_que_caben`
    resultado = {
        'activo': activo, 'procesos': procesos, 'corridas': len(sin_modelo), 'tanda_s': round(tanda, 1),
        'segundos': {'media': round(media, 2), 'mediana': round(statistics.median(sin_modelo), 2),
                     'max': round(max(sin_modelo), 2), 'min': round(min(sin_modelo), 2)},
        'seg_backtesting_antes': activos.SEG_BACKTESTING[activo], 'seg_backtesting_propuesto': propuesta,
        'caben_antes': h.corridas_que_caben(activo), 'caben_propuesto': caben,
        'rango_propuesto': [min(h.MIN_CORRIDAS, caben), min(h.MAX_CORRIDAS, caben)],
        'con_modelo': ({'corridas': len(con_modelo), 'media': round(statistics.fmean(con_modelo), 2),
                        'max': round(max(con_modelo), 2)} if con_modelo else None),
        'por_corrida': [{'clave': k, 'segundos': round(s, 2), **meta[k]} for k, s in medidas.items()]}
    print(f'{activo}: promedio {media:.1f} s por corrida (máximo {max(sin_modelo):.1f}); SEG_BACKTESTING {resultado["seg_backtesting_antes"]:g}'
          f' -> {propuesta:g}; caben {resultado["caben_antes"]} -> {caben}'
          + (f'; con modelo rlm (n {meta[next(k for k in meta if meta[k]["modelo"])]["n"]:.0f}, no comparable con las de arriba): '
             f'promedio {resultado["con_modelo"]["media"]:.1f} s, máximo {resultado["con_modelo"]["max"]:.1f}' if con_modelo else ''), flush=True)
    return resultado


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[1], formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--activos', nargs='+', default=ACTIVOS, choices=ACTIVOS)
    ap.add_argument('--procesos', type=int, default=h.PROCESOS)
    ap.add_argument('--salida', type=Path, default=SALIDA)
    args = ap.parse_args(argv)
    if args.procesos != h.PROCESOS:
        print(f'Aviso: `SEG_BACKTESTING` supone {h.PROCESOS} procesos y se mide con {args.procesos}.')
    todo = json.loads(args.salida.read_text(encoding='utf-8')) if args.salida.exists() else {}
    for activo in args.activos:
        todo[activo] = medir_activo(activo, args.procesos)
        args.salida.write_text(json.dumps(todo, indent=1, ensure_ascii=False), encoding='utf-8')
    print(f'\nResultados en {args.salida}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
