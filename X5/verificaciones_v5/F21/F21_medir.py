import sys, json
from pathlib import Path
raiz = Path.cwd(); sys.path.insert(0, str(raiz / 'scripts'))
sys.path.insert(0, str(raiz / 'X5/verificaciones_v5/W7'))
import numpy as np, pandas as pd
import X5V5_metricas as mt, X5V5_activos as act
import W7_rehacer as w7

filas = []
for a in w7.ORDEN:
    v = pd.read_parquet(raiz / f'Data/{a}.parquet'); v['DateTime'] = pd.to_datetime(v['DateTime'])
    v = v[v.DateTime >= pd.Timestamp(act.ficha_de(a).inicio)].sort_values('DateTime')
    t, lo, hi = v.DateTime.values, np.minimum.accumulate(v.Low.values), np.maximum.accumulate(v.High.values)
    for c in sorted((raiz / f'resources/x5/v5/{a}').glob('H*')):
        try:
            m = mt.de_corrida(c)
            u = pd.read_parquet(c / 'actualizaciones.parquet', columns=['ts_efectiva', 'niveles'])
        except Exception as e:
            print(a, c.name, 'ERROR', e); continue
        cvs = []
        for ts, n in zip(u.ts_efectiva, u.niveles):
            i = np.searchsorted(t, np.datetime64(ts)) - 1
            if i < 0 or n is None or len(n) == 0: continue
            n = np.asarray(n, float)
            p = np.concatenate(([min(lo[i], n.min())], np.sort(n), [max(hi[i], n.max())]))
            h = np.diff(p); cvs.append(h.std() / h.mean())
        filas.append(dict(activo=a, h=c.name, puntaje=m['puntaje'], compras=m['compras'], nueva=w7.con_la_regla(c),
                          cv_max=max(cvs), cv_med=float(np.median(cvs))))
d = pd.DataFrame(filas).sort_values(['activo', 'puntaje'], ascending=[True, False])
d.to_csv(sys.argv[1], index=False)
print(d.round(2).to_string(index=False))
for u in (0.5, 1, 2, 3):
    print('umbral', u, d[d.cv_max <= u].groupby('activo').size().to_dict())
