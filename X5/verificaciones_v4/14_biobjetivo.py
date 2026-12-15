"""[X5V4-P4] Función biobjetivo: no quemar la cuenta + ganar lo más posible (`resources/x5/v4/{ACTIVO}_s{SEMILLA}/`; por defecto BTCUSD_s0).

Por celda (tope en tramos de 0,1 + sin tope, × pérdida máxima en 3 tramos) calcula `X5V4_objetivo.evaluar`: P(quemar), P(casi quemar:
el valor de la cuenta bajó de la mitad del capital), media y CVaR 10 % del ΔP&L. Luego la frontera (celdas que ninguna otra supera en
seguridad y ganancia a la vez), la mejor celda para distintos colchones aceptados y cómo se comportan en cada año de `t2`.

`--solo-entrena` deja fuera el examen final (`t` desde `X5V4_FECHA_INTOCABLE`, requiere `separacion.parquet`) y escribe
`p4_*_entrena.csv`.

Ojo: son ~4 años de mercado; los años son lo que de verdad es independiente. Mirar siempre la columna por año.

    caffeinate -i python X5/verificaciones_v4/14_biobjetivo.py [--activo ETHUSD] [--semilla 0] [--solo-entrena]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / 'scripts'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import X5V4_corrida as co  # noqa: E402
import X5V4_objetivo as ob  # noqa: E402
import X5V4_separacion as sep  # noqa: E402

CR = co.corrida()
CARPETA, SALIDA = CR.carpeta, CR.salida_c1
SOLO_ENTRENA = '--solo-entrena' in sys.argv
SUFIJO = '_entrena' if SOLO_ENTRENA else ''
COLCHONES = (0.10, 0.15, 0.20, 0.25, 0.30)
pd.set_option('display.width', 220)


def cargar() -> pd.DataFrame:
    """`res` (ΔP&L con la cuenta quemada cerrada al quemarse) sale del caché de `X5V4_corrida.py`."""
    r = co.resultado(CR)
    c = pd.read_parquet(CARPETA / 'configs', columns=['id', 'config', 'perdida_max', 'tope', 'valor_min_usd', 'ts_quemado'])
    t2 = pd.read_parquet(CARPETA / 'iteraciones', columns=['id', 't2'])
    d = c.merge(r, on=['id', 'config']).merge(t2, on='id')
    d['quemada'] = d['ts_quemado'].notna()
    d['anio'] = d['t2'].dt.year
    tr = CR.tramos
    d['tope_tramo'] = pd.cut(d['tope'], tr.tope_cortes, labels=[
        f'{co.num(a)}-{co.num(b)}'.replace('.', ',') for a, b in zip(tr.tope_bordes, tr.tope_bordes[1:])]).astype(object)
    d['tope_tramo'] = d['tope_tramo'].where(d['tope'].notna(), 'sin tope')
    d['pm_tramo'] = pd.cut(d['perdida_max'], tr.pm_cortes,
                           labels=[f'{a:.0f}-{b:.0f}' for a, b in zip(tr.pm_bordes, tr.pm_bordes[1:])]).astype(str)
    d['celda'] = 'tope ' + d['tope_tramo'] + ' | PM ' + d['pm_tramo']
    return d


def main():
    d = cargar()
    if SOLO_ENTRENA:
        asign = pd.read_parquet(CARPETA / 'entrenamiento' / 'separacion.parquet', columns=['id', 'parte'])
        d = sep.filas(d, asign, sep.ENTRENA)
    f = lambda g: ob.evaluar(g['res'], g['quemada'], g['valor_min_usd'])  # noqa: E731
    cel = pd.DataFrame({k: f(g) for k, g in d.groupby('celda')}).T
    cel[['n']] = cel[['n']].astype(int)
    print(f'== {CR.nombre}: {len(d):,} configuraciones ==')
    print('== Todas las celdas ==')
    print(cel.sort_values('p_casi').round(3).to_string())
    fr = ob.frontera(cel)
    print('\n== Frontera (menos riesgo de casi quemar -> más ganancia) ==')
    print(fr.round(3).to_string())

    print('\n== Mejor celda según cuánto colchón se acepta (P(casi quemar) máxima) ==')
    filas = []
    for p in COLCHONES:
        e = ob.elegir(cel, p)
        if e is None:
            print(f'  colchón {p}: ninguna celda lo cumple')
            continue
        g = d[d['celda'] == e.name]
        por_anio = g.groupby('anio').apply(lambda x: 100 * (x['valor_min_usd'] < ob.HOLGURA * ob.CAPITAL).mean(), include_groups=False)
        filas.append({'colchon_max': p, 'celda': e.name, 'p_casi': e['p_casi'], 'p_quemar': e['p_quemar'], 'media': e['media'],
                      'cvar10': e['cvar10'], **{f'casi_{a}%': round(v) for a, v in por_anio.items()}})
    t = pd.DataFrame(filas)
    print(t.round(3).to_string(index=False))
    SALIDA.mkdir(parents=True, exist_ok=True)
    cel.to_csv(SALIDA / f'p4_celdas{SUFIJO}.csv')
    t.to_csv(SALIDA / f'p4_elecciones{SUFIJO}.csv', index=False)


if __name__ == '__main__':
    main()
