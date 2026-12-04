"""[X5V4-C1] Qué cambia al elegir objetivo y riesgo (BTCUSD, todas las iteraciones recolectadas en `resources/x5/v4/BTCUSD_s0/`).

El objetivo es el ΔP&L de la cuenta a T = 365 días. Una cuenta que se quema (`ts_quemado`: stop-out o valor ≤ 0) se cierra ahí:
su ΔP&L es lo que valía la cuenta al cierre del día en que se quemó (mínimo 0) menos el capital, o sea entre −capital y algo menos
(decidido por Mauricio, 2026-12-03). El simulador sigue operando con saldo negativo después de quemarse; eso se descarta, y el
"peor mes" de esas cuentas se mide con la curva congelada desde ese día. El valor exacto en el instante de la quema no se guarda
(solo cierres diarios), de ahí la aproximación al cierre del día.

Qué calcula:
  1. Panorama: ΔP&L, peor caída mensual y cuentas quemadas.
  2. Efecto de cada parámetro rápido (A, factor_B, pérdida máxima, tope) en media, desviación, cola, quemadas y peor mes.
  3. ¿X1 sigue sin tope? Con y sin tope, a igual A y por año de t2.
  4. Qué caída mensual se tolera: la mejor configuración fija cuyo peor mes, en 9 de cada 10 futuros, no pasa del límite.
  5. Frontera media-riesgo entre celdas (con desviación y con CVaR).
  6. Qué celda elige cada criterio: `media − k · desviación` (k = 0 a 1,5) y `(1 − λ) · media + λ · CVaR_α` (α = 5, 10, 20 %).

CVaR_α = promedio del α peor de los resultados. "Peor mes" = peor cambio del valor de la cuenta entre dos cierres diarios separados
30 días, en % del capital. "Celda" = A (4 tramos) × pérdida máxima (3) × tope (sin tope + 3 tramos), mínimo 500 configuraciones.
Ojo: los futuros de t2 cercanos se solapan casi por completo y los años son 4: la cola en dólares es de unos pocos mercados.

    caffeinate -i python X5/verificaciones_v4/12_c1_riesgo.py [carpeta_salida]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))

import config as gc  # noqa: E402
import X5_sampleo_config as cfg  # noqa: E402

CAPITAL = cfg.CAPITAL
CARPETA = Path(gc.CARPETA_X5_V4) / 'BTCUSD_s0'
SALIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('resources/x5/v4_c1')
SALIDA.mkdir(parents=True, exist_ok=True)
ALFAS = (0.05, 0.10, 0.20)
LAMBDAS = (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.75, 1.0)
KS_DESV = (0.0, 0.25, 0.5, 0.75, 1.0, 1.5)
LIMITES_MES = (0.30, 0.40, 0.50, 0.60, 0.80, 1.00)  # fracción del capital
pd.set_option('display.width', 220)
pd.set_option('display.max_columns', 40)
pd.set_option('display.max_rows', 200)


def cvar(x: np.ndarray, alfa: float) -> float:
    k = max(1, int(np.ceil(alfa * len(x))))
    return float(np.sort(x)[:k].mean())


def cargar() -> pd.DataFrame:
    """Una fila por (iteración, config). `res` = ΔP&L con la regla de la cuenta quemada; `peor_mes` sale de `curva_valor`."""
    d = ds.dataset(CARPETA / 'configs', format='parquet')
    it = ds.dataset(CARPETA / 'iteraciones', format='parquet').to_table(columns=['id', 't2']).to_pandas()
    t2_de = it.set_index('id')['t2']
    cols = ['id', 'config', 'a', 'factor_b', 'perdida_max', 'tope', 'resultado_usd', 'caida_max_usd', 'max_oa', 'ts_quemado']
    filas = []
    for frag in d.get_fragments():
        t = frag.to_table(columns=cols + ['curva_valor']).to_pandas()
        v = np.hstack([np.full((len(t), 1), CAPITAL), np.vstack(t.pop('curva_valor').to_numpy()).astype(np.float64)])
        quemada = t['ts_quemado'].notna().to_numpy()
        dia = ((t['ts_quemado'] - t['id'].map(t2_de)) // pd.Timedelta(days=1)).fillna(0).clip(0, 364).astype(int).to_numpy()
        v_quema = np.maximum(v[np.arange(len(t)), dia + 1], 0.0)
        congelada = quemada[:, None] & (np.arange(v.shape[1])[None, :] > dia[:, None])
        v = np.where(congelada, v_quema[:, None], v)
        t['peor_mes'] = (v[:, 30:] - v[:, :-30]).min(axis=1) / CAPITAL
        t['res'] = np.where(quemada, v_quema - CAPITAL, t['resultado_usd'])
        t['res_90'] = v[:, 90] - CAPITAL  # ΔP&L a los 90 días (con la misma regla de la cuenta quemada); lo usa 13_politica_tabulada.py
        filas.append(t)
    c = pd.concat(filas, ignore_index=True).merge(it, on='id')
    c['anio'] = c['t2'].dt.year
    c['quemada'] = c['ts_quemado'].notna()
    c['a_bin'] = pd.cut(c['a'], [0, 5, 10, 15, 20], labels=['A 1-5', 'A 5-10', 'A 10-15', 'A 15-20'])
    c['b_bin'] = pd.cut(c['factor_b'], [0, 0.367, 0.533, 0.7], labels=['fB 0.2-0.37', 'fB 0.37-0.53', 'fB 0.53-0.7'])
    c['p_bin'] = pd.cut(c['perdida_max'], [0, 166.7, 233.3, 300], labels=['PM 100-167', 'PM 167-233', 'PM 233-300'])
    tb = pd.cut(c['tope'], [0, 2 / 3, 5 / 6, 1], labels=['tope 0.50-0.67', 'tope 0.67-0.83', 'tope 0.83-1.00'])
    c['t_bin'] = tb.astype(object).where(c['tope'].notna(), 'sin tope')
    return c


def resumen(g: pd.DataFrame) -> pd.Series:
    r = g['res'].to_numpy()
    return pd.Series({
        'n': len(g), 'media': r.mean(), 'desv': r.std(), 'mediana': np.median(r),
        'cvar5': cvar(r, 0.05), 'cvar10': cvar(r, 0.10), 'cvar20': cvar(r, 0.20),
        '%perdida': 100 * (r < 0).mean(), '%quemada': 100 * g['quemada'].mean(),
        'mes_p50%': 100 * g['peor_mes'].median(), 'mes_p10%': 100 * g['peor_mes'].quantile(0.10),
        'mes_p1%': 100 * g['peor_mes'].quantile(0.01),
    })


def tabla(c: pd.DataFrame, por, titulo: str, archivo: str) -> pd.DataFrame:
    t = c.groupby(por, observed=True).apply(resumen, include_groups=False).round(1)
    t['n'] = t['n'].astype(int)
    print(f'\n== {titulo} ==\n{t.to_string()}')
    t.to_csv(SALIDA / archivo)
    return t


def celdas(c: pd.DataFrame) -> pd.DataFrame:
    filas = []
    for clave, g in c.groupby(['a_bin', 'p_bin', 't_bin'], observed=True):
        if len(g) < 500:
            continue
        r = g['res'].to_numpy()
        fila = {'celda': ' | '.join(clave), 'n': len(g), 'media': r.mean(), 'desv': r.std(),
                'quemada%': 100 * g['quemada'].mean(), 'mes_p10%': 100 * g['peor_mes'].quantile(0.1)}
        for a in ALFAS:
            fila[f'cvar{int(100 * a)}'] = cvar(r, a)
        filas.append(fila)
    return pd.DataFrame(filas)


def frontera(df: pd.DataFrame, riesgo: str) -> pd.DataFrame:
    """Celdas no dominadas: ninguna otra tiene más media y menos riesgo a la vez."""
    mejor, quedan = np.inf, []
    for i, f in df.sort_values('media', ascending=False).iterrows():
        if f[riesgo] < mejor:
            quedan.append(i)
            mejor = f[riesgo]
    return df.loc[quedan]


def main():
    c = cargar()
    print(f'{c["id"].nunique():,} iteraciones, {len(c):,} configuraciones (id 0 a {c["id"].max()})')

    print(f'\n== 1. Panorama (capital {CAPITAL:,.0f}) ==')
    q = c[c['quemada']]
    print(f'quemadas: {len(q):,} ({100 * len(q) / len(c):.1f} %). ΔP&L medio de una quemada: seguir operando '
          f'{q["resultado_usd"].mean():,.0f}; cerrada al quemarse {q["res"].mean():,.0f}; −capital fijo {-CAPITAL:,.0f}')
    print(f'media de todas: seguir operando {c["resultado_usd"].mean():,.0f}; cerrada al quemarse {c["res"].mean():,.0f}')
    tabla(c.assign(todas='todas'), 'todas', 'todas las configuraciones', 'c1_panorama.csv')
    tabla(c, 'anio', 'por año de t2', 'c1_por_anio.csv')

    print('\n== 2. Efecto de cada parámetro ==')
    for col, nom in (('a_bin', 'A'), ('b_bin', 'factor_B'), ('p_bin', 'pérdida máxima'), ('t_bin', 'tope')):
        tabla(c, col, nom, f'c1_param_{col}.csv')

    print('\n== 3. ¿Sin tope? A igual A, y por año de t2 ==')
    tabla(c, ['a_bin', 't_bin'], 'A × tope', 'c1_a_por_tope.csv')
    tabla(c, ['anio', 't_bin'], 'año de t2 × tope', 'c1_anio_por_tope.csv')

    ce = celdas(c)
    ce.to_csv(SALIDA / 'c1_celdas.csv', index=False)
    cols = ['celda', 'n', 'media', 'desv', 'cvar10', 'quemada%', 'mes_p10%']
    redondeo = {'media': 0, 'desv': 0, 'cvar10': 0, 'quemada%': 1, 'mes_p10%': 0}

    print('\n== 4. Qué caída mensual se tolera (mejor celda cuyo peor mes, en 9 de cada 10 futuros, no pasa del límite) ==')
    print(f'mejor peor-mes-p10 alcanzable por alguna celda: {ce["mes_p10%"].max():.0f} %')
    filas = []
    for lim in LIMITES_MES:
        ok = ce[ce['mes_p10%'] >= -100 * lim]
        if ok.empty:
            filas.append({'limite_mes_%': int(100 * lim), 'celda': 'ninguna'})
            continue
        filas.append({'limite_mes_%': int(100 * lim), 'celdas_que_pasan': len(ok), **ok.loc[ok['media'].idxmax(), cols]})
    t4 = pd.DataFrame(filas).round(redondeo)
    print(t4.to_string(index=False))
    t4.to_csv(SALIDA / 'c1_limite_mes.csv', index=False)

    print('\n== 5. Frontera media-riesgo entre celdas ==')
    ce['riesgo_cvar'] = -ce['cvar10']
    ce['media_sobre_desv'] = ce['media'] / ce['desv']
    ce['media_sobre_cola'] = ce['media'] / ce['cvar10'].abs()
    for riesgo, nombre in (('desv', 'desviación'), ('riesgo_cvar', 'CVaR 10 %')):
        t = frontera(ce, riesgo)[cols + ['media_sobre_desv', 'media_sobre_cola']].round({**redondeo, 'media_sobre_desv': 2, 'media_sobre_cola': 2})
        print(f'\n-- no dominadas en (media, {nombre}); {len(t)} de {len(ce)} --\n{t.to_string(index=False)}')
        t.to_csv(SALIDA / f'c1_frontera_{riesgo}.csv', index=False)

    print('\n== 6. Celda que elige cada criterio ==')
    criterios = {}
    for k in KS_DESV:
        criterios[f'media − {k:g}·desviación'] = ce['media'] - k * ce['desv']
    for a in ALFAS:
        for lam in (0.25, 0.5, 0.75):
            criterios[f'(1−λ)·media + λ·CVaR{int(100 * a)}, λ={lam:g}'] = (1 - lam) * ce['media'] + lam * ce[f'cvar{int(100 * a)}']
    filas = [ce.loc[v.idxmax(), cols] for v in criterios.values()]
    t6 = pd.DataFrame(filas, index=list(criterios)).round(redondeo)
    print(t6.to_string())
    t6.to_csv(SALIDA / 'c1_criterios.csv')

    print('\n-- cambio de ganadora al subir λ (CVaR 10 %) o k (desviación): primera vez que gana una celda con tope --')
    for nombre, f in (('CVaR 10 %, λ', lambda x: (1 - x) * ce['media'] + x * ce['cvar10']),
                      ('desviación, k', lambda x: ce['media'] - x * ce['desv'])):
        for x in np.arange(0, 2.01, 0.05):
            g = ce.loc[f(x).idxmax(), 'celda']
            if 'sin tope' not in g:
                print(f'{nombre} = {x:.2f}: {g}')
                break
    print(f'\n({len(ce)} celdas con n ≥ 500; celdas completas en {SALIDA / "c1_celdas.csv"})')

    print('\n== 7. Pérdida máxima: ganancia, desviación y quemadas (dentro de cada grupo de tope) ==')
    c['grupo_tope'] = np.where(c['tope'].isna(), 'sin tope', np.where(c['tope'] < 0.75, 'tope 0.50-0.75', 'tope 0.75-1.00'))
    c['pm_bin'] = pd.cut(c['perdida_max'], np.arange(100, 301, 25), include_lowest=True).astype(str)
    t7 = c.groupby(['grupo_tope', 'pm_bin'], observed=True).apply(resumen, include_groups=False)
    t7['media/desv'] = t7['media'] / t7['desv']
    t7['media/|cvar10|'] = t7['media'] / t7['cvar10'].abs()
    t7 = t7[['n', 'media', 'desv', 'cvar10', '%quemada', 'media/desv', 'media/|cvar10|', 'mes_p10%']].round(
        {'media': 0, 'desv': 0, 'cvar10': 0, '%quemada': 1, 'media/desv': 2, 'media/|cvar10|': 2, 'mes_p10%': 0})
    print(t7.to_string())
    t7.to_csv(SALIDA / 'c1_perdida_max.csv')
    for valor, nombre in (('res', 'media del ΔP&L'), ('quemada', 'fracción de cuentas quemadas')):
        p = c.pivot_table(index=['grupo_tope', 'p_bin'], columns='anio', values=valor, aggfunc='mean', observed=True)
        print(f'\n-- {nombre} por año de t2 y tercio de pérdida máxima --\n{(p * (100 if valor == "quemada" else 1)).round(0).to_string()}')
        p.to_csv(SALIDA / f'c1_perdida_max_anio_{valor}.csv')


if __name__ == '__main__':
    main()
