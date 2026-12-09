"""Cifras calculadas para `X5/X5V4_historia.pdf` (2026-12-08). Solo lee `resources/x5/v4/BTCUSD_s{0,1}/` y `Data/`.

  1. Zonas de riesgo según N (cantidad de soportes) y resultado de las configuraciones parecidas a la demo, por año de `t2`.
     La cuenta quemada se cierra al quemarse (misma regla de `12_c1_riesgo.py`).
  2. Cuenta gruesa del spread: costo por operación con la columna `Spread` (punto 0,01 USD, 0,01 BTC) y cierres por año simulado.

    caffeinate -i python X5/verificaciones_v4/informe_historia_cifras.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
CAPITAL = 3000.0


def cargar() -> pd.DataFrame:
    partes = []
    for s in ('s0', 's1'):
        base = RAIZ / 'resources' / 'x5' / 'v4' / f'BTCUSD_{s}'
        it = pd.read_parquet(base / 'iteraciones', columns=['id', 't2', 'n'])
        c = pd.read_parquet(base / 'configs', columns=['id', 'config', 'a', 'tope', 'perdida_max', 'resultado_usd',
                                                      'valor_min_usd', 'ts_quemado', 'n_cierres', 'curva_valor'])
        c = c.merge(it, on='id')
        res = c['resultado_usd'].to_numpy().copy()
        for i in np.flatnonzero(c['ts_quemado'].notna().to_numpy()):
            f = c.iloc[i]
            dia = int(np.clip((pd.Timestamp(f['ts_quemado']) - f['t2']) // pd.Timedelta(days=1), 0, 364))
            res[i] = max(f['curva_valor'][dia], 0) - CAPITAL
        c['res'] = res
        partes.append(c.drop(columns='curva_valor'))
    d = pd.concat(partes, ignore_index=True)
    d['quema'] = 100.0 * d['ts_quemado'].notna()
    d['casi'] = 100.0 * (d['valor_min_usd'] < CAPITAL / 2)
    return d


def main():
    d = cargar()
    d['N'] = pd.cut(d['n'], [39, 70, 100, 130, 160, 180], labels=['40-70', '71-100', '101-130', '131-160', '161-180'])
    zona = pd.cut(d['tope'], [0.49, 1.0, 1.5, 9], labels=['verde', 'amarilla', 'roja']).astype(object)
    d['zona'] = zona.where(d['tope'].notna(), 'sin tope')
    medidas = dict(n=('res', 'size'), quema=('quema', 'mean'), casi=('casi', 'mean'), ganancia=('res', 'mean'))
    print('== Zonas según N ==')
    print(d.groupby(['zona', 'N'], observed=True).agg(**medidas).round(1).to_string())

    demo = d[d['tope'].between(0.75, 1.0) & d['perdida_max'].between(225, 300) & (d['n'] >= 160)]
    print('\n== Parecidas a la demo (tope 0,75-1,0; pérdida máxima 225-300; N 160-180), por año de t2 ==')
    print(demo.groupby(demo['t2'].dt.year).agg(**medidas).round(1).to_string())
    print('total:', len(demo), round(demo['quema'].mean(), 1), round(demo['casi'].mean(), 1), round(demo['res'].mean()))

    velas = pd.read_parquet(RAIZ / 'Data' / 'BTCUSD.parquet')
    print('\n== Spread mediano por año (puntos de 0,01 USD) ==')
    print(velas.groupby(pd.to_datetime(velas['DateTime']).dt.year)['Spread'].median().to_string())
    m = d[d['a'].between(2, 4) & d['tope'].between(0.75, 1.0) & (d['n'] >= 160)]
    print(f'\ncierres por año simulado (A 2-4, tope 0,75-1,0, N 160-180): media {m["n_cierres"].mean():.0f}, '
          f'mediana {m["n_cierres"].median():.0f}; resultado medio {m["resultado_usd"].mean():.0f} USD (n = {len(m)})')


if __name__ == '__main__':
    main()
