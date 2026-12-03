"""[X5V4-B1] Evidencia para elegir las variables del estado s_t (BTCUSD, `scripts/X5V4_estado.py`).

Pregunta: ¿qué variables medidas en t2 dicen algo del futuro [t2, t2 + T) y del resultado de las configuraciones?
(En la recolección `t` y `t2` son independientes: `s_t` solo se relaciona con el futuro a través de `s_t2`, que es lo que
se mide aquí. `[X5V4-B5]` usa esa relación para dar más peso a los futuros que parten de un estado parecido.)

Tres cosas por variable candidata:
  1. Redundancia: pares con |Spearman| > 0,85 entre variables (en todas las velas posibles).
  2. Relación con el futuro: Spearman contra el retorno, la volatilidad diaria, la mayor caída y la mayor subida de las
     velas [t2, t2 + T), sobre todas las velas posibles como t2 (no solo las 25.000 sorteadas).
  3. Relación con el resultado: Spearman contra el ΔP&L medio de las configuraciones de cada iteración recolectada.
Cada Spearman se calcula en total y por año de t2; "años" cuenta en cuántos años sale con el mismo signo que el total.
Ojo: con T = 365 días los futuros de t2 cercanos se solapan casi por completo y los años calendario son 4: el tamaño
efectivo de muestra es de unos pocos, no de decenas de miles. Sirve para descartar y ordenar, no para demostrar.

    caffeinate -i python X5/verificaciones_v4/10_b1_estado.py [carpeta_salida]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))

import config as gc  # noqa: E402
import X4_v4_recolector as r  # noqa: E402
import X5V4_estado as e  # noqa: E402

T_DIAS = 365
CARPETA = Path(gc.CARPETA_X5_V4) / 'BTCUSD_s0'
SALIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('resources/x5/v4_b1')
SALIDA.mkdir(parents=True, exist_ok=True)


def futuros(velas: pd.DataFrame, posiciones: np.ndarray) -> pd.DataFrame:
    """Retorno, volatilidad diaria, mayor caída y mayor subida de las velas [t2, t2 + T), para cada t2 (en proporciones:
    no cambian al multiplicar las velas por C_t / O_t2)."""
    idx, ap, cierre = velas.index, velas['Open'].to_numpy(), velas['Close'].to_numpy()
    alto, bajo = velas['High'].to_numpy(), velas['Low'].to_numpy()
    r2 = np.concatenate([[0.0], np.diff(np.log(cierre)) ** 2])
    acum = np.concatenate([[0.0], np.cumsum(r2)])
    fin = idx.searchsorted(idx[posiciones] + pd.Timedelta(days=T_DIAS))
    filas = []
    for i, j in zip(posiciones, fin):
        filas.append((np.log(cierre[j - 1] / ap[i]), np.sqrt((acum[j] - acum[i + 1]) / T_DIAS),
                      bajo[i:j].min() / ap[i] - 1, alto[i:j].max() / ap[i] - 1))
    return pd.DataFrame(filas, index=idx[posiciones], columns=['ret_T', 'vol_T', 'mayor_caida_T', 'mayor_subida_T'])


def spearman(x: pd.DataFrame, y: pd.DataFrame) -> pd.DataFrame:
    """Spearman de cada columna de `x` contra cada columna de `y` (mismo índice)."""
    rx, ry = x.rank(), y.rank()
    return pd.DataFrame({c: rx.corrwith(ry[c]) for c in y.columns})


def con_anios(x: pd.DataFrame, y: pd.DataFrame, anio: pd.Series) -> pd.DataFrame:
    """Spearman total y en cuántos años (de los que hay) coincide el signo con el total."""
    total = spearman(x, y)
    por_anio = {a: spearman(x[anio == a], y[anio == a]) for a in sorted(anio.unique())}
    mismo = sum((np.sign(p) == np.sign(total)).astype(int) for p in por_anio.values())
    out = pd.DataFrame(index=total.index)
    for c in y.columns:
        out[c] = [f'{rho:+.2f} ({k}/{len(por_anio)})' for rho, k in zip(total[c], mismo[c])]
    return out


velas = r.cargar_datos('BTCUSD')[0]
estado = e.calcular_estado(velas)
idx = velas.index
primera = idx.searchsorted(idx[0] + pd.DateOffset(months=2))
ultima_t2 = idx.searchsorted(idx[-1] - pd.Timedelta(days=T_DIAS), side='right') - 1
pos = np.arange(primera, ultima_t2 + 1)
s = estado.iloc[pos]
h = futuros(velas, pos)
anio = pd.Series(s.index.year, index=s.index)

print(f'\n=== 1. Redundancia: pares con |Spearman| > 0,85 (todas las velas desde t1, {len(estado.loc[idx[primera]:]):,} filas)')
rho = estado.loc[idx[primera]:].corr(method='spearman')
pares = [(a, b, rho.loc[a, b]) for i, a in enumerate(rho.columns) for b in rho.columns[i + 1:] if abs(rho.loc[a, b]) > 0.85]
for a, b, v in sorted(pares, key=lambda p: -abs(p[2])):
    print(f'  {a:<14} {b:<14} {v:+.2f}')
rho.to_csv(SALIDA / 'redundancia_spearman.csv')

print(f'\n=== 2. Relación con el futuro [t2, t2 + {T_DIAS} d), {len(s):,} velas como t2 (Spearman total, años con el mismo signo)')
fut = con_anios(s, h, anio)
print(fut.to_string())
fut.to_csv(SALIDA / 'estado_vs_futuro.csv')

c = pd.read_parquet(CARPETA / 'configs', columns=['id', 'resultado_usd', 'caida_max_usd'])
it = pd.read_parquet(CARPETA / 'iteraciones', columns=['id', 't2']).set_index('id')
res = c.groupby('id')[['resultado_usd', 'caida_max_usd']].mean().join(it).set_index('t2').sort_index()
s_it = estado.loc[res.index]
print(f'\n=== 3. Relación con el resultado medio de las configuraciones ({len(res):,} iteraciones recolectadas)')
rs = con_anios(s_it, res, pd.Series(res.index.year, index=res.index))
print(rs.to_string())
rs.to_csv(SALIDA / 'estado_vs_resultado.csv')
print(f'\nTablas en {SALIDA}/')
