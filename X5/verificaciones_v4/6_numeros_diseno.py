"""Suma de objetivos (piloto), traslado aditivo de velas y persistencia mensual de la volatilidad (BTCUSD)."""
import numpy as np
import pandas as pd

d = pd.read_csv('resources/x5/piloto/resultados.csv')
d = d[d.semilla == 1].assign(suma=lambda x: x.resultado_usd + x.cerrado_usd)
for mes, g in d.groupby('mes'):
    print(mes, 'configuraciones que pierden pero con suma > 0:', int(((g.resultado_usd < 0) & (g.suma > 0)).sum()),
          '| misma mejor configuracion:', g.resultado_usd.idxmax() == g.suma.idxmax())

x = pd.read_csv('Data/BTCUSD.csv', parse_dates=['DateTime']).drop_duplicates('DateTime')
x = x.sort_values('DateTime').set_index('DateTime')['2022-01-01':]
for t, t2 in [('2022-12-01', '2025-02-01'), ('2025-01-01', '2022-12-01')]:
    c, w = x[:t].Close.iloc[-1], x[t2:].iloc[:720]
    o = w.Open.iloc[0]
    print(f't={t} C={c:.0f} t2={t2} O={o:.0f} | caida real {100 * (w.Low.min() / o - 1):+.1f}% '
          f'| aditiva {100 * ((w.Low.min() - (o - c)) / c - 1):+.1f}% (precio minimo {w.Low.min() - (o - c):.0f})')

r = np.log(x.Close).diff()
vol = r.resample('MS').std().dropna()['2022-01-01':'2026-10-31']
ret = np.log(x.Close.resample('MS').last()).diff().dropna()
rng = np.random.default_rng(0)
azar = np.mean([np.corrcoef(vol.values, rng.permutation(vol.values))[0, 1] for _ in range(2000)])
print('meses', len(vol), '| corr vol mes/siguiente', round(vol.corr(vol.shift(-1)), 2),
      '| corr retorno', round(ret.corr(ret.shift(-1)), 2), '| vol con mes al azar', round(float(azar), 3))
