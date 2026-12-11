"""[X5V4-P7] Zonas de `NIVEL_RIESGO` rehechas con N de 160 a 180 soportes (BTCUSD, `s1` + `s2`; `s0` como segunda mirada).

Criterio anotado antes de calcular en `docs/context/decisiones.md` (2026-12-10). Misma regla de cuenta quemada y mismos
objetivos que `15_p3_quema.py` (se reutiliza su `cargar`, apuntado a cada semilla).

Qué entrega:
  1. Quema, casi quema y ganancia por tramo de tope (0,125 hasta 2,0 y 0,25 sobre eso) con N de 160 a 180, `s1` + `s2`.
  2. Zonas (verde ≤ 0,5 %, amarilla ≤ 10 %, roja > 10 % de quema) y su resumen, con la tabla de P3 al lado.
  3. Robustez: quema por año de `t2` (tramo frágil si > 70 % de las quemadas sale de un año), mitades de N (160-170, 171-180)
     y `s0` (pérdida máxima 150 a 300, topes hasta 1,0).

    caffeinate -i python X5/verificaciones_v4/22_p7_zonas.py
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / 'scripts'))
import config as gc  # noqa: E402
import X5V4_objetivo as ob  # noqa: E402

SALIDA = RAIZ / 'resources' / 'x5' / 'v4_c1'
BORDES = list(np.arange(0.5, 2.0001, 0.125)) + [2.25, 2.5, 2.75, 3.0, 3.5, 4.0]
QUEMA_VERDE = 0.005
QUEMA_AMARILLA = 0.10
FRAGIL = 0.70
MIN_N = 300
N_MIN = 160
pd.set_option('display.width', 220)
pd.set_option('display.max_rows', 200)


def cargar_semilla(semilla: int) -> pd.DataFrame:
    spec = importlib.util.spec_from_file_location('c1', RAIZ / 'X5' / 'verificaciones_v4' / '12_c1_riesgo.py')
    c1 = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, [sys.argv[0], str(SALIDA)]
    spec.loader.exec_module(c1)
    sys.argv = argv
    carpeta = Path(gc.CARPETA_X5_V4) / f'BTCUSD_s{semilla}'
    c1.CARPETA = carpeta
    c = c1.cargar().merge(pd.read_parquet(carpeta / 'configs', columns=['id', 'config', 'valor_min_usd']),
                          on=['id', 'config'], validate='one_to_one')
    n = pd.read_parquet(carpeta / 'iteraciones', columns=['id', 'n'])
    c = c.merge(n, on='id', validate='many_to_one')
    c['semilla'] = semilla
    return c[c['n'] >= N_MIN]


def con_tramos(d: pd.DataFrame, bordes) -> pd.DataFrame:
    d = d[d['tope'].notna()].copy()
    d['tramo'] = pd.cut(d['tope'], bordes, include_lowest=True)
    return d.dropna(subset=['tramo'])


def tabla(d: pd.DataFrame, por='tramo') -> pd.DataFrame:
    t = pd.DataFrame({k: ob.evaluar(g['res'], g['quemada'], g['valor_min_usd'])
                      for k, g in d.groupby(por, observed=True)}).T
    t['n'] = t['n'].astype(int)
    t['quemadas'] = (t['p_quemar'] * t['n']).round().astype(int)
    return t


def zona(p_quema: float) -> str:
    return 'verde' if p_quema <= QUEMA_VERDE else ('amarilla' if p_quema <= QUEMA_AMARILLA else 'roja')


def nivel(tope: float) -> float:
    return (tope - 0.5) / 3.5 * 100


def main():
    s0, s1, s2 = (cargar_semilla(s) for s in (0, 1, 2))
    d = pd.concat([s1, s2], ignore_index=True)
    print(f'N >= {N_MIN}: s1 {len(s1):,} sims ({s1["id"].nunique():,} it.), s2 {len(s2):,} ({s2["id"].nunique():,}), '
          f's0 {len(s0):,} ({s0["id"].nunique():,}); juntas s1+s2: {len(d):,}\n')

    # 1. tramos y zonas
    dt = con_tramos(d, BORDES)
    t = tabla(dt)
    t['zona'] = t['p_quemar'].map(zona)
    t['nivel_desde'] = [nivel(i.left) for i in t.index]
    t['nivel_hasta'] = [nivel(i.right) for i in t.index]
    print('== Por tramo de tope, N 160-180, s1+s2 (todas las pérdidas máximas juntas) ==')
    print(t.drop(columns=['cvar10']).round(3).to_string())

    # robustez 1: por año
    por_anio = {}
    frag = {}
    for k, g in dt.groupby('tramo', observed=True):
        q = g[g['quemada']]
        por_anio[k] = (q.groupby('anio').size().reindex([2022, 2023, 2024, 2025], fill_value=0))
        frag[k] = bool(len(q) > 0 and q.groupby('anio').size().max() / len(q) > FRAGIL)
    pa = pd.DataFrame(por_anio).T
    pa.columns = [f'quemadas_{c}' for c in pa.columns]
    pa['fragil'] = pd.Series(frag)
    print('\n== Cuentas quemadas por año de t2 (frágil: > 70 % en un solo año) ==')
    print(pa.to_string())

    # robustez 2: mitades de N
    print('\n== Quema por mitad de N (160-170 | 171-180) ==')
    ta = tabla(dt[dt['n'] <= 170])
    tb = tabla(dt[dt['n'] > 170])
    mit = pd.DataFrame({'n_160_170': ta['n'], 'quema_160_170': ta['p_quemar'], 'zona_160_170': ta['p_quemar'].map(zona),
                        'n_171_180': tb['n'], 'quema_171_180': tb['p_quemar'], 'zona_171_180': tb['p_quemar'].map(zona)})
    mit['cambia'] = mit['zona_160_170'] != mit['zona_171_180']
    print(mit.round(4).to_string())

    # robustez 3: s0 contra s1+s2, topes hasta 1,0, pérdida máxima 150-300
    b10 = [b for b in BORDES if b <= 1.0001]
    a = tabla(con_tramos(d[d['perdida_max'].between(150, 300)], b10))
    z = tabla(con_tramos(s0[s0['perdida_max'].between(150, 300)], b10))
    cmp = pd.DataFrame({'n_s1s2': a['n'], 'quema_s1s2': a['p_quemar'], 'zona_s1s2': a['p_quemar'].map(zona),
                        'n_s0': z['n'], 'quema_s0': z['p_quemar'], 'zona_s0': z['p_quemar'].map(zona),
                        'casi_s1s2': a['p_casi'], 'casi_s0': z['p_casi']})
    print('\n== s0 contra s1+s2 (pérdida máxima 150-300, topes hasta 1,0) ==')
    print(cmp.round(4).to_string())

    # 2. zonas resumidas
    print('\n== Zonas (promedio sobre las simulaciones de la zona; rango entre sus tramos) ==')
    filas = []
    dz = dt.copy()
    dz['zona'] = dz['tramo'].map(t['zona'])
    for zn in ('verde', 'amarilla', 'roja'):
        g = dz[dz['zona'] == zn]
        if g.empty:
            continue
        tr = t[t['zona'] == zn]
        e = ob.evaluar(g['res'], g['quemada'], g['valor_min_usd'])
        filas.append({'zona': zn, 'tope_desde': g['tope'].min(), 'tope_hasta': g['tope'].max(),
                      'nivel_desde': nivel(tr.index[0].left), 'nivel_hasta': nivel(tr.index[-1].right),
                      'n': e['n'], 'quema': e['p_quemar'], 'quema_min': tr['p_quemar'].min(), 'quema_max': tr['p_quemar'].max(),
                      'casi': e['p_casi'], 'casi_min': tr['p_casi'].min(), 'casi_max': tr['p_casi'].max(),
                      'ganancia': e['media']})
    zonas = pd.DataFrame(filas)
    print(zonas.round(3).to_string(index=False))

    SALIDA.mkdir(parents=True, exist_ok=True)
    t.to_csv(SALIDA / 'p7_tramos.csv')
    pa.to_csv(SALIDA / 'p7_anios.csv')
    mit.to_csv(SALIDA / 'p7_mitades_n.csv')
    cmp.to_csv(SALIDA / 'p7_s0_vs_s1s2.csv')
    zonas.to_csv(SALIDA / 'p7_zonas.csv', index=False)


if __name__ == '__main__':
    main()
