"""
[X5V5-D7] Cuánto alarga una hipótesis con modelo (H900, regresión lineal múltiple) con los datos reales de BTCUSD.

Mide, sin tocar la memoria ni `resources/x5/v5/` (todo va a una carpeta temporal):
  1. Una corrida sin modelo (`fijo`, que es H019 con piso50_95) contra una con modelo (`rlm`), misma semilla, con el
     modelo reentrenado cada 24 horas (lo que trae H900) y cada 120 horas (el Δ de la hipótesis).
  2. Cuánto de la diferencia es la política (ver variables, entrenar, predecir) y cuánto el motor.
  3. Que `fijo` da en datos reales lo mismo que H019 piso50_95 semilla 0.
  4. Las 6 corridas de H900 por `X5V5_correr.correr` con 4 procesos, que es como las corre el loop.
La primera corrida de un proceso paga el calentamiento (datos de minutos); se hace una de calentamiento y no se cuenta.

    caffeinate -i conda run -n revenAI python X5/verificaciones_v5/D7/D7_tiempo.py
"""

import shutil
import sys
import tempfile
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / 'scripts'))

import X5V5_correr as c  # noqa: E402  (antes que pandas y numpy: fija VECLIB_MAXIMUM_THREADS)
import pandas as pd  # noqa: E402
import X5V5_activos as activos  # noqa: E402
import X5V5_hipotesis as h  # noqa: E402

REALES = RAIZ / 'X5' / 'v5' / 'hipotesis' / 'BTCUSD'
D7 = Path(__file__).resolve().parent / 'hipotesis' / 'BTCUSD'


def armar_carpeta(tmp: Path) -> Path:
    destino = tmp / 'hipotesis' / 'BTCUSD'
    destino.mkdir(parents=True)
    shutil.copy(REALES / 'H000.py', destino / 'H000.py')
    shutil.copy(D7 / 'H900.py', destino / 'H900.py')
    fuente = (REALES / 'H019.py').read_text(encoding='utf-8')
    (destino / 'H019.py').write_text(fuente.replace("'compara_con': 'H018'", "'compara_con': 'H000'"), encoding='utf-8')
    return tmp / 'hipotesis'


def valores_de(cargada, d, semilla):
    return next(x.valores for x in h.plan_de(cargada.declaracion) if x.valores.d == d and x.valores.semilla == semilla)


def correr_una(cargada, d, semilla, datos, medir=None):
    sim, _, _ = c._armar(cargada, valores_de(cargada, d, semilla), datos)
    if medir is not None:
        politica = sim.politica
        sim.politica = lambda e: medir(politica, e)
    t0 = time.perf_counter()
    sim.correr(datos[0])
    return time.perf_counter() - t0, sim


def main():
    ficha = activos.ficha_de('BTCUSD')
    t0 = time.perf_counter()
    datos = c._cargar('BTCUSD', ficha.inicio)
    print(f'Datos cargados en {time.perf_counter() - t0:.1f} s: {len(datos[0])} velas H1 desde {datos[0].index[0]} '
          f'hasta {datos[0].index[-1]}')

    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        carpeta = armar_carpeta(tmp)
        modelo, h019 = h.cargar('BTCUSD', 'H900', carpeta), h.cargar('BTCUSD', 'H019', carpeta)
        m = modelo.politica.__globals__

        correr_una(h019, 'piso50_95', 0, datos)   # calentamiento
        seg_h019, sim_h019 = correr_una(h019, 'piso50_95', 0, datos)
        seg_fijo, sim_fijo = correr_una(modelo, 'fijo', 0, datos)

        en_politica = {'total': 0.0, 'llamadas': 0}

        def medir(politica, e):
            t1 = time.perf_counter()
            r = politica(e)
            en_politica['total'] += time.perf_counter() - t1
            en_politica['llamadas'] += 1
            return r

        entrenos = {'n': 0, 'seg': 0.0, 'ejemplos': 0}
        visto = type(m['_VISTO'])
        original = visto._entrenar

        def entrenar(self):
            t1 = time.perf_counter()
            original(self)
            entrenos['n'] += 1
            entrenos['seg'] += time.perf_counter() - t1
            entrenos['ejemplos'] = len(self.metas)

        visto._entrenar = entrenar
        resultados = {}
        for cada in (24, 120):
            m['REENTRENAR'] = cada
            en_politica.update(total=0.0, llamadas=0)
            entrenos.update(n=0, seg=0.0, ejemplos=0)
            seg, sim = correr_una(modelo, 'rlm', 0, datos, medir)
            resultados[cada] = (seg, sim, dict(en_politica), dict(entrenos))
        visto._entrenar = original
        m['REENTRENAR'] = 24

        iguales = [x[2] for x in sim_fijo.curva] == [x[2] for x in sim_h019.curva]
        print(f'\n1. H019 piso50_95 semilla 0: {seg_h019:.1f} s, valor final {sim_h019.curva[-1][2]:,.0f} USD')
        print(f'   fijo (H900 sin modelo):   {seg_fijo:.1f} s, valor final {sim_fijo.curva[-1][2]:,.0f} USD; '
              f'curva {"igual" if iguales else "DISTINTA"} a la de H019')
        for cada, (seg, sim, pol, ent) in resultados.items():
            print(f'   rlm, reentrena cada {cada:>3} h: {seg:.1f} s ({seg / seg_fijo:.2f} veces fijo, +{seg - seg_fijo:.1f} s), '
                  f'valor final {sim.curva[-1][2]:,.0f} USD')
            print(f'      política: {pol["llamadas"]} llamadas, {pol["total"]:.1f} s ({pol["total"] / seg:.0%} de la corrida); '
                  f'{ent["n"]} reentrenamientos con hasta {ent["ejemplos"]} ejemplos, {ent["seg"]:.1f} s '
                  f'({ent["seg"] / max(ent["n"], 1) * 1000:.1f} ms cada uno)')
            usado = pd.Series([hora[9] for hora in sim.horas]).value_counts().to_dict()
            print(f'      A usado por la rlm: {usado} horas')

        t1 = time.perf_counter()
        destino = c.correr('BTCUSD', 'H900', tmp / 'destino', carpeta, datos=datos, procesos=4)
        seg_lote = time.perf_counter() - t1
        corridas = pd.read_parquet(destino / 'corridas.parquet')
        print(f'\n4. correr H900 completa (6 corridas, 4 procesos): {seg_lote:.1f} s')
        print(corridas.groupby('combinacion')[['puntaje', 'valor_final', 'peor_caida', 'compras']].mean().round(3)
              .to_string())


if __name__ == '__main__':
    main()
