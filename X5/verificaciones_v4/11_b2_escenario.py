"""[X5V4-B2] Evidencia para elegir las variables del escenario h_t (BTCUSD, `scripts/X5V4_escenario.py`).

Pregunta: ¿qué variables del futuro [t2, t2 + T) explican el resultado de las configuraciones, y cuáles hacen que la mejor
configuración cambie? (La red decisora solo sirve si la mejor configuración depende de lo que pasa después.)

Cuatro cosas:
  1. Valores de cada variable en tres futuros conocidos (caída de 2022, calma de 2023, alza de 2024).
  2. Redundancia: pares con |Spearman| > 0,85 entre las variables, sobre todas las velas posibles como t2.
  3. Relación con el nivel del resultado: Spearman contra el ΔP&L medio y la caída máxima media de las configuraciones de cada
     iteración recolectada.
  4. Relación con la elección: en cada iteración se mira qué configuración ganó (mayor ΔP&L entre las 5) y se correlaciona su
     A, su factor_B y su pérdida máxima con cada variable; también la fracción de iteraciones en que ganó una con tope.
     Si ninguna variable mueve a la ganadora, la mejor configuración es la misma en todos los futuros: no hay dinamismo por aquí.
Cada Spearman se da en total y por año de t2; "años" cuenta en cuántos años sale con el mismo signo que el total.
Ojo: con T = 365 días los futuros de t2 cercanos se solapan casi por completo y los años son 4: el tamaño efectivo de muestra
es de unos pocos. Sirve para descartar y ordenar, no para demostrar.

    caffeinate -i python X5/verificaciones_v4/11_b2_escenario.py [carpeta_salida]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))

import config as gc  # noqa: E402
import X4_v4_recolector as r  # noqa: E402
import X5V4_escenario as esc  # noqa: E402

T = pd.Timedelta(days=365)
CARPETA = Path(gc.CARPETA_X5_V4) / 'BTCUSD_s0'
SALIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('resources/x5/v4_b2')
SALIDA.mkdir(parents=True, exist_ok=True)


def spearman(x: pd.DataFrame, y: pd.DataFrame) -> pd.DataFrame:
    rx, ry = x.rank(), y.rank()
    return pd.DataFrame({c: rx.corrwith(ry[c]) for c in y.columns})


def con_anios(x: pd.DataFrame, y: pd.DataFrame, anio: pd.Series) -> pd.DataFrame:
    total = spearman(x, y)
    por_anio = {a: spearman(x[anio == a], y[anio == a]) for a in sorted(anio.unique())}
    mismo = sum((np.sign(p) == np.sign(total)).astype(int) for p in por_anio.values())
    out = pd.DataFrame(index=total.index)
    for c in y.columns:
        out[c] = [f'{rho:+.2f} ({k}/{len(por_anio)})' for rho, k in zip(total[c], mismo[c])]
    return out


velas = r.cargar_datos('BTCUSD')[0]
idx = velas.index
primera = idx.searchsorted(idx[0] + pd.DateOffset(months=2))
ultima_t2 = idx.searchsorted(idx[-1] - T, side='right') - 1
t2s = idx[primera:ultima_t2 + 1]
h = esc.calcular_escenarios(velas, t2s, T)
h.to_csv(SALIDA / 'escenario_por_t2.csv')

print('\n=== 1. Tres futuros conocidos (t2 → [t2, t2 + 365 d))')
for f in ('2022-06-18', '2023-06-01', '2024-03-14'):
    print(f'  {f}: ' + ', '.join(f'{k} {v:+.2f}' for k, v in h.loc[idx[idx.searchsorted(pd.Timestamp(f))]].items()))

print(f'\n=== 2. Redundancia: pares con |Spearman| > 0,85 ({len(h):,} velas como t2)')
rho = h.corr(method='spearman')
for a, b, v in sorted([(a, b, rho.loc[a, b]) for i, a in enumerate(rho.columns) for b in rho.columns[i + 1:]
                       if abs(rho.loc[a, b]) > 0.85], key=lambda p: -abs(p[2])):
    print(f'  {a:<15} {b:<15} {v:+.2f}')
rho.to_csv(SALIDA / 'redundancia_spearman.csv')

c = pd.read_parquet(CARPETA / 'configs')
it = pd.read_parquet(CARPETA / 'iteraciones', columns=['id', 't2']).set_index('id')
medio = c.groupby('id')[['resultado_usd', 'caida_max_usd']].mean().join(it).set_index('t2').sort_index()
gana = c.loc[c.groupby('id')['resultado_usd'].idxmax()].set_index('id').join(it).set_index('t2').sort_index()
gana['con_tope'] = gana['tope'].notna().astype(float)
h_it = h.loc[medio.index]
anio = pd.Series(medio.index.year, index=medio.index)

print(f'\n=== 3. Relación con el nivel del resultado ({len(medio):,} iteraciones recolectadas)')
nivel = con_anios(h_it, medio, anio)
print(nivel.to_string())
nivel.to_csv(SALIDA / 'escenario_vs_nivel.csv')

print('\n=== 4. Relación con la configuración ganadora de cada iteración')
eleccion = con_anios(h_it, gana[['a', 'factor_b', 'perdida_max', 'con_tope']], anio)
print(eleccion.to_string())
eleccion.to_csv(SALIDA / 'escenario_vs_ganadora.csv')
print('\nDistribución de la ganadora (todas las iteraciones):')
print(gana[['a', 'factor_b', 'perdida_max', 'con_tope']].describe().loc[['mean', '25%', '50%', '75%']].round(2).to_string())

print('\n=== 5. ¿Cambia el efecto de cada parámetro según el futuro? (efecto sobre el ΔP&L de una desviación estándar del parámetro,')
print('       dentro de cada iteración, en USD, por tercil de la variable; res_medio = ΔP&L medio del tercil)')
c = c.join(it, on='id').join(h, on='t2')
c['con_tope'] = c['tope'].notna().astype(float)
for p in ('a', 'factor_b', 'perdida_max', 'con_tope'):
    c[p + '_c'] = c[p] - c.groupby('id')[p].transform('mean')
c['res_c'] = c['resultado_usd'] - c.groupby('id')['resultado_usd'].transform('mean')
efectos = []
for var in ('ret_T', 'dd_max_T', 'vol_T'):
    tercil = pd.qcut(c[var], 3, labels=['bajo', 'medio', 'alto'])
    for g, d in c.groupby(tercil, observed=True):
        x = d[['a_c', 'factor_b_c', 'perdida_max_c', 'con_tope_c']].to_numpy()
        beta = np.linalg.lstsq(x / x.std(axis=0), d['res_c'].to_numpy(), rcond=None)[0]
        efectos.append({'variable': var, 'tercil': g, 'a': beta[0], 'factor_b': beta[1], 'perdida_max': beta[2],
                        'con_tope': beta[3], 'res_medio': d['resultado_usd'].mean()})
efectos = pd.DataFrame(efectos).round(0).set_index(['variable', 'tercil'])
print(efectos.to_string())
efectos.to_csv(SALIDA / 'efecto_parametros_por_tercil.csv')

print('\n=== 6. ¿Generaliza a un año no visto? R² del ΔP&L medio dejando un año de t2 fuera (modelo de árboles; años 2022 a 2025)')
from sklearn.ensemble import HistGradientBoostingRegressor  # noqa: E402
subconjuntos = {'ret': ['ret_T'], 'ret+dd': ['ret_T', 'dd_max_T'], 'ret+dd+vol': ['ret_T', 'dd_max_T', 'vol_T'],
                'ret+dd+vol+eficiencia': ['ret_T', 'dd_max_T', 'vol_T', 'eficiencia_T'], 'las 9': list(esc.ESCENARIO)}
m = medio.join(h, how='left')
anios = sorted(set(m.index.year))
for nombre, cols in subconjuntos.items():
    r2 = []
    for a in anios:
        tr, te = m.index.year != a, m.index.year == a
        p = HistGradientBoostingRegressor(max_depth=3, max_iter=150, learning_rate=0.05).fit(
            m.loc[tr, cols], m.loc[tr, 'resultado_usd']).predict(m.loc[te, cols])
        y = m.loc[te, 'resultado_usd']
        r2.append(1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum())
    print(f'  {nombre:<24} ' + ' '.join(f'{a}: {v:+.2f}' for a, v in zip(anios, r2)) + f'   media {np.mean(r2):+.2f}')
print(f'\nTablas en {SALIDA}/')
