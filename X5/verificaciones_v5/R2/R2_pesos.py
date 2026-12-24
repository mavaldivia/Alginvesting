"""
[X5V5-R2] Pesos del criterio de las seis acciones, con las combinaciones que hay hoy.

Misma regla que `[X5V5-R1]` (decisiones.md, 2026-12-23): `w_i = α_i / promedio(F_i)` sobre las combinaciones candidatas
del activo (las hipótesis vigentes: sin retiradas ni descartadas), de principio a fin. Sin semillas `F3` = 0 y `w3` no
pesa (Mauricio, 2026-12-24); si alguna combinación tiene semillas, `w3` sale de las que tienen más de una, con los `w1` y
`w2` nuevos. Sin `--aplicar` solo imprime; con `--aplicar` escribe los pesos en `X5/v5/fichas/{ACTIVO}.json`.

    caffeinate -i python X5/verificaciones_v5/R2/R2_pesos.py [--activo AMZN ...] [--aplicar]
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / 'scripts'))

import config as gc  # noqa: E402
import X5V5_activos as activos  # noqa: E402
import X5V5_metricas as mt  # noqa: E402

ACCIONES = ['AMZN', 'ANT', 'GOOGL', 'MSFT', 'NVDA', 'TSLA']
# Con una o dos combinaciones con semillas, `w3 = α3 / promedio(F3)` es el inverso de su propio error: esa hipótesis pierde
# justo `α3` de puntaje, sea cual sea su error (ANT H005: error de 0,004 y puntaje de 0,77 pasa a −0,23). Hasta juntar estas
# combinaciones `w3` no se calcula y queda en 1. BTCUSD y ETHUSD se fijaron con 78 o más.
MIN_COMBINACIONES_CON_SEMILLAS = 5


def candidatas(activo: str) -> list:
    """Una fila por combinación de cada hipótesis vigente: hipótesis, valor final de cada semilla y peor caída de cada semilla."""
    filas = []
    for carpeta in mt.corridas(activo):
        corrida = json.loads((carpeta / 'corrida.json').read_text(encoding='utf-8'))
        capital = corrida['partida']['capital']
        if (carpeta / 'corridas.parquet').exists():
            for combo, g in pd.read_parquet(carpeta / 'corridas.parquet').groupby('combinacion'):
                filas.append({'h': carpeta.name, 'combo': combo, 'capital': capital, 'v': g['valor_final'].to_numpy(float),
                              'c': g['peor_caida'].to_numpy(float)})
        else:
            m = mt.de_corrida(carpeta)
            filas.append({'h': carpeta.name, 'combo': 0, 'capital': capital, 'v': np.array([m['valor_final']]),
                          'c': np.array([m['peor_caida']])})
    return filas


def pesos(activo: str) -> dict:
    ficha = activos.ficha_de(activo)
    cand = candidatas(activo)
    f12 = [mt.objetivos(c['v'], c['c'], c['capital']) for c in cand]
    p1, p2 = float(np.mean([o['f1'] for o in f12])), float(np.mean([o['f2'] for o in f12]))
    a1, a2, a3 = ficha.alphas
    w1, w2 = a1 / p1, a2 / p2
    f3 = [mt.objetivos(c['v'], c['c'], c['capital'], w1, w2)['f3'] for c in cand if len(c['v']) > 1]
    p3 = float(np.mean(f3)) if len(f3) >= MIN_COMBINACIONES_CON_SEMILLAS else None
    return {'activo': activo, 'n_hipotesis': len({c['h'] for c in cand}), 'n_comb': len(cand), 'n_con_semillas': len(f3),
            'p': (p1, p2, p3), 'w': (w1, w2, a3 / p3 if p3 else 1.0), 'antes': (ficha.peso_valor, ficha.peso_caida, ficha.peso_error),
            'promedios_antes': tuple(ficha.promedios_criterio)}


def origen(r: dict) -> str:
    base = (f"`w1` y `w2`: promedio de F1 y F2 sobre las {r['n_comb']} combinaciones candidatas de sus {r['n_hipotesis']} hipótesis "
            'vigentes, en el periodo completo (2026-12-24, `[X5V5-R2]`). ')
    if r['p'][2] is None:
        n = r['n_con_semillas']
        base += 'Sin semillas `F3` vale 0 (una sola corrida, sin error) y `w3` no pesa (queda en 1)'
        if n:
            base += (f"; solo {n} combinación{'es' if n > 1 else ''} con semillas, y con tan pocas `w3` sería el inverso de su propio error")
        base += '. '
    else:
        base += (f"`w3`: promedio de F3 sobre las {r['n_con_semillas']} combinaciones con más de una semilla (con los `w1` y `w2` "
                 'ya fijados). ')
    return base + 'Pesos `w_i = α_i / promedio(F_i)` con α = (1, ½, 1) (`[X5V5-F17]`). Se vuelven a fijar si el loop junta bastantes más.'


def aplicar(r: dict) -> None:
    ruta = activos.ruta_ficha(r['activo'])
    d = json.loads(ruta.read_text(encoding='utf-8'))
    d['peso_valor'], d['peso_caida'], d['peso_error'] = r['w']
    d['promedios_criterio'] = [x for x in r['p'] if x is not None]
    d['origen_pesos'] = origen(r)
    ruta.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--activo', nargs='+', default=ACCIONES)
    ap.add_argument('--aplicar', action='store_true')
    args = ap.parse_args()
    print(f"{'activo':6} {'hip':>3} {'comb':>4} {'c/sem':>5} | {'prom F1':>8} {'prom F2':>8} {'prom F3':>8} | "
          f"{'w1 antes':>8} {'w1':>7} | {'w2 antes':>8} {'w2':>7} | {'w3':>7}")
    for a in args.activo:
        r = pesos(a)
        f3 = '—' if r['p'][2] is None else f"{r['p'][2]:.4f}"
        print(f"{a:6} {r['n_hipotesis']:>3} {r['n_comb']:>4} {r['n_con_semillas']:>5} | {r['p'][0]:8.4f} {r['p'][1]:8.4f} {f3:>8} | "
              f"{r['antes'][0]:8.4f} {r['w'][0]:7.4f} | {r['antes'][1]:8.4f} {r['w'][1]:7.4f} | {r['w'][2]:7.3f}")
        if args.aplicar:
            aplicar(r)
    return 0


if __name__ == '__main__':
    sys.exit(main())
