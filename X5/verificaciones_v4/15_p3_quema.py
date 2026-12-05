"""[X5V4-P3] Dónde empieza la quema: tope de 0,5 a 3,0 y pérdida máxima de 150 a 400 (BTCUSD, `resources/x5/v4/BTCUSD_s1/`).

Misma regla de cuenta quemada que `12_c1_riesgo.py` (se reutiliza su `cargar`, apuntado a la semilla 1) y los mismos objetivos de
`X5V4_objetivo` que `14_biobjetivo.py`: P(quemar), P(casi quemar: el valor bajó de la mitad del capital), media y CVaR 10 % del ΔP&L.

Qué entrega:
  1. Por tramo de tope (0,25 de ancho + sin tope): quema, casi quema y ganancia, con todas las pérdidas máximas juntas.
  2. Por tramo de tope × tramo de pérdida máxima (3).
  3. Frontera (ninguna celda con menos riesgo y más ganancia) y la mejor celda para cada colchón aceptado.
  4. El tope más alto cuya quema sigue bajo `QUEMA_OK` (con `MIN_N` simulaciones), por tramo de pérdida máxima.
  5. Por año de `t2` (los años son lo independiente: ~4) de la celda elegida para el colchón de `COLCHON_REF`.

    caffeinate -i python X5/verificaciones_v4/15_p3_quema.py [semilla]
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

SEMILLA = int(sys.argv[1]) if len(sys.argv) > 1 else 1
CARPETA = Path(gc.CARPETA_X5_V4) / f'BTCUSD_s{SEMILLA}'
SALIDA = RAIZ / 'resources' / 'x5' / 'v4_c1'
TOPES = [0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5, 2.75, 3.0]
PM_CORTES = [149, 233, 317, 400]
COLCHONES = (0.10, 0.15, 0.20, 0.25, 0.30)
COLCHON_REF = 0.20
QUEMA_OK = 0.005
MIN_N = 300
pd.set_option('display.width', 220)
pd.set_option('display.max_rows', 200)


def cargar() -> pd.DataFrame:
    spec = importlib.util.spec_from_file_location('c1', RAIZ / 'X5' / 'verificaciones_v4' / '12_c1_riesgo.py')
    c1 = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, [sys.argv[0], str(SALIDA)]
    spec.loader.exec_module(c1)
    sys.argv = argv
    c1.CARPETA = CARPETA
    c = c1.cargar().merge(pd.read_parquet(CARPETA / 'configs', columns=['id', 'config', 'valor_min_usd']),
                          on=['id', 'config'], validate='one_to_one')
    tope = pd.cut(c['tope'], [TOPES[0] - 0.001] + TOPES[1:], labels=[f'{a:.2f}-{b:.2f}' for a, b in zip(TOPES[:-1], TOPES[1:])])
    c['tope_tramo'] = tope.astype(object).where(c['tope'].notna(), 'sin tope')
    c['pm_tramo'] = pd.cut(c['perdida_max'], PM_CORTES, labels=['150-233', '233-317', '317-400']).astype(str)
    c['celda'] = 'tope ' + c['tope_tramo'] + ' | PM ' + c['pm_tramo']
    return c


def tabla(d: pd.DataFrame, por) -> pd.DataFrame:
    t = pd.DataFrame({k: ob.evaluar(g['res'], g['quemada'], g['valor_min_usd']) for k, g in d.groupby(por)}).T
    t['n'] = t['n'].astype(int)
    return t


def main():
    d = cargar()
    print(f'{len(d):,} simulaciones ({d["id"].nunique():,} iteraciones), semilla {SEMILLA}\n')

    print('== Por tramo de tope (todas las pérdidas máximas juntas) ==')
    por_tope = tabla(d, 'tope_tramo')
    orden = [t for t in por_tope.index if t != 'sin tope'] + (['sin tope'] if 'sin tope' in por_tope.index else [])
    print(por_tope.loc[orden].round(3).to_string())

    cel = tabla(d, 'celda')
    print('\n== Por celda (tope × pérdida máxima) ==')
    print(cel.sort_values('p_quemar').round(3).to_string())

    print('\n== Frontera (menos riesgo de casi quemar -> más ganancia) ==')
    print(ob.frontera(cel[cel['n'] >= MIN_N]).round(3).to_string())

    print(f'\n== Tope más alto con quema <= {QUEMA_OK:.1%} (n >= {MIN_N}), por tramo de pérdida máxima ==')
    filas = []
    for pm, g in d[d['tope'].notna()].groupby('pm_tramo'):
        t = tabla(g, 'tope_tramo')
        t = t[(t['n'] >= MIN_N) & (t['p_quemar'] <= QUEMA_OK)]
        if t.empty:
            filas.append({'pm': pm, 'tope_tramo': 'ninguno'})
            continue
        top = t.index[-1]
        filas.append({'pm': pm, 'tope_tramo': top, **t.loc[top, ['n', 'p_quemar', 'p_casi', 'media', 'cvar10']].to_dict()})
    print(pd.DataFrame(filas).round(3).to_string(index=False))

    print('\n== Mejor celda según el colchón aceptado (P(casi quemar) máxima) ==')
    elegidas = []
    ok = cel[cel['n'] >= MIN_N]
    for p in COLCHONES:
        e = ob.elegir(ok, p)
        if e is None:
            continue
        elegidas.append({'colchon_max': p, 'celda': e.name, **e[['n', 'p_casi', 'p_quemar', 'media', 'cvar10']].to_dict()})
    print(pd.DataFrame(elegidas).round(3).to_string(index=False))

    ref = next((e for e in elegidas if e['colchon_max'] == COLCHON_REF), None)
    if ref:
        g = d[d['celda'] == ref['celda']]
        print(f'\n== Por año de t2: {ref["celda"]} (colchón {COLCHON_REF:.0%}) ==')
        print(tabla(g, 'anio').round(3).to_string())

    SALIDA.mkdir(parents=True, exist_ok=True)
    por_tope.to_csv(SALIDA / f'p3_tope_s{SEMILLA}.csv')
    cel.to_csv(SALIDA / f'p3_celdas_s{SEMILLA}.csv')


if __name__ == '__main__':
    main()
