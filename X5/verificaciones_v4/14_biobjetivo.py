"""[X5V4-P4] Función biobjetivo: no quemar la cuenta + ganar lo más posible (BTCUSD, `resources/x5/v4/BTCUSD_s0/`).

Por celda (tope en tramos de 0,1 + sin tope, × pérdida máxima en 3 tramos) calcula `X5V4_objetivo.evaluar`: P(quemar), P(casi quemar:
el valor de la cuenta bajó de la mitad del capital), media y CVaR 10 % del ΔP&L. Luego la frontera (celdas que ninguna otra supera en
seguridad y ganancia a la vez), la mejor celda para distintos colchones aceptados y cómo se comportan en cada año de `t2`.

Ojo: son ~4 años de mercado; los años son lo que de verdad es independiente. Mirar siempre la columna por año.

    caffeinate -i python X5/verificaciones_v4/14_biobjetivo.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / 'scripts'))
import config as gc  # noqa: E402
import X5V4_objetivo as ob  # noqa: E402

CARPETA = Path(gc.CARPETA_X5_V4) / 'BTCUSD_s0'
SALIDA = RAIZ / 'resources' / 'x5' / 'v4_c1'
COLCHONES = (0.10, 0.15, 0.20, 0.25, 0.30)
pd.set_option('display.width', 220)


def cargar() -> pd.DataFrame:
    """Usa el caché de `13_politica_tabulada.py` (`res`: ΔP&L con la cuenta quemada cerrada al quemarse)."""
    r = pd.read_parquet(SALIDA / 'c_res.parquet', columns=['id', 'config', 'res'])
    c = pd.read_parquet(CARPETA / 'configs', columns=['id', 'config', 'perdida_max', 'tope', 'valor_min_usd', 'ts_quemado'])
    t2 = pd.read_parquet(CARPETA / 'iteraciones', columns=['id', 't2'])
    d = c.merge(r, on=['id', 'config']).merge(t2, on='id')
    d['quemada'] = d['ts_quemado'].notna()
    d['anio'] = d['t2'].dt.year
    d['tope_tramo'] = pd.cut(d['tope'], [0.499, 0.6, 0.7, 0.8, 0.9, 1.0],
                             labels=['0,5-0,6', '0,6-0,7', '0,7-0,8', '0,8-0,9', '0,9-1,0']).astype(object)
    d['tope_tramo'] = d['tope_tramo'].where(d['tope'].notna(), 'sin tope')
    d['pm_tramo'] = pd.cut(d['perdida_max'], [99, 167, 233, 300], labels=['100-167', '167-233', '233-300']).astype(str)
    d['celda'] = 'tope ' + d['tope_tramo'] + ' | PM ' + d['pm_tramo']
    return d


def main():
    d = cargar()
    f = lambda g: ob.evaluar(g['res'], g['quemada'], g['valor_min_usd'])  # noqa: E731
    cel = pd.DataFrame({k: f(g) for k, g in d.groupby('celda')}).T
    cel[['n']] = cel[['n']].astype(int)
    print('== Todas las celdas ==')
    print(cel.sort_values('p_casi').round(3).to_string())
    fr = ob.frontera(cel)
    print('\n== Frontera (menos riesgo de casi quemar -> más ganancia) ==')
    print(fr.round(3).to_string())

    print('\n== Mejor celda según cuánto colchón se acepta (P(casi quemar) máxima) ==')
    filas = []
    for p in COLCHONES:
        e = ob.elegir(cel, p)
        g = d[d['celda'] == e.name]
        por_anio = g.groupby('anio').apply(lambda x: 100 * (x['valor_min_usd'] < ob.HOLGURA * ob.CAPITAL).mean(), include_groups=False)
        filas.append({'colchon_max': p, 'celda': e.name, 'p_casi': e['p_casi'], 'p_quemar': e['p_quemar'], 'media': e['media'],
                      'cvar10': e['cvar10'], **{f'casi_{a}%': round(v) for a, v in por_anio.items()}})
    t = pd.DataFrame(filas)
    print(t.round(3).to_string(index=False))
    cel.to_csv(SALIDA / 'p4_celdas.csv')
    t.to_csv(SALIDA / 'p4_elecciones.csv', index=False)


if __name__ == '__main__':
    main()
