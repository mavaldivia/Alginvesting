"""[X5V4-P1] ¿Sirve cambiar la configuración rápida según el estado del mercado? Política tabulada, probada fuera de muestra
(BTCUSD, `resources/x5/v4/BTCUSD_s0/`).

Idea: la política es una tabla "tramo del estado -> configuración". El estado que importa es el del inicio del futuro en que
opera la cuenta (`s2_*` de `entrenamiento/contexto.parquet`): las iteraciones sortean el futuro (`t2`) aparte del `t`, así que
`s2` es "cómo estaba el mercado cuando partió esa cuenta", lo mismo que `s_t` será hoy en producción.
  - tramos: terciles de UNA variable de `s2` (se prueban las 5 de `ESTADO_BASE`, una a la vez);
  - configuración: la celda (pérdida máxima 3 tramos × tope 4 tramos = 12 celdas; A y factor_B no mueven el resultado, ver
    `C1_resultados.md`) con mayor J = 0,5·media + 0,5·CVaR 10 % (criterio de `[X5V4-C1c]`) de `res` (ΔP&L, cuenta quemada cerrada
    al quemarse) a 90 o 365 días.
Prueba: se parte `t2` en semestres. Para cada semestre de prueba, los terciles y la mejor celda de cada tramo salen solo de las
iteraciones cuyo futuro [t2, t2 + H) no se solapa con los futuros del semestre (purga de H días a cada lado). Se compara J de la
política contra J de la mejor celda fija elegida con los mismos datos de entrenamiento. Δ = J(política) − J(fija) > 0: el estado
ayudó. El placebo reparte los tramos al azar entre iteraciones: el Δ que aparece sin señal.
Ojo: son ~4 años de BTCUSD; con H = 365 casi no queda entrenamiento tras la purga. Sirve para descartar y ordenar.

    caffeinate -i python X5/verificaciones_v4/13_politica_tabulada.py
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / 'scripts'))
import config as gc  # noqa: E402
import X5V4_estado as est  # noqa: E402

SALIDA = RAIZ / 'resources' / 'x5' / 'v4_c1'
CACHE = SALIDA / 'c_res.parquet'
LAMBDA, ALFA, MIN_N = 0.5, 0.10, 300
HORIZONTES = {90: 'res_90', 365: 'res'}
PLACEBOS = 30
pd.set_option('display.width', 200)


def cargar() -> pd.DataFrame:
    """Una fila por (id, config): celda, `res` y `res_90`, más `t2` y `s2_*` (de `contexto.parquet`)."""
    if not CACHE.exists():
        spec = importlib.util.spec_from_file_location('c1', RAIZ / 'X5' / 'verificaciones_v4' / '12_c1_riesgo.py')
        c1 = importlib.util.module_from_spec(spec)
        sys.argv = [sys.argv[0]]
        spec.loader.exec_module(c1)
        c1.cargar()[['id', 'config', 'res', 'res_90', 'p_bin', 't_bin']].to_parquet(CACHE)
    c = pd.read_parquet(CACHE)
    ctx = pd.read_parquet(Path(gc.CARPETA_X5_V4) / 'BTCUSD_s0' / 'entrenamiento' / 'contexto.parquet',
                          columns=['id', 'config', 't2'] + [f's2_{v}' for v in est.ESTADO_BASE])
    c = c.merge(ctx, on=['id', 'config'], validate='one_to_one')
    c['celda'] = c['p_bin'].astype(str) + ' | ' + c['t_bin'].astype(str)
    c['bloque'] = c['t2'].dt.year * 2 + (c['t2'].dt.month > 6)
    return c


def puntaje(x: np.ndarray) -> float:
    """J = (1 − λ)·media + λ·CVaR 10 %."""
    k = max(1, int(np.ceil(ALFA * len(x))))
    return float((1 - LAMBDA) * x.mean() + LAMBDA * np.sort(x)[:k].mean())


def mejor_celda(df: pd.DataFrame, col: str) -> str:
    p = df.groupby('celda')[col].agg(lambda s: puntaje(s.to_numpy()) if len(s) >= MIN_N else -np.inf)
    return p.idxmax()


def delta(c: pd.DataFrame, col: str, h: int, variable: str, tramo=None) -> pd.DataFrame:
    """Una fila por semestre de prueba con J de la política, J de la mejor fija y Δ. `tramo`: tramo (0 a 2) de cada fila (alineado
    a `c`); por omisión, terciles de `variable` calculados con el entrenamiento."""
    filas = []
    paso = pd.Timedelta(days=h)
    for b in sorted(c['bloque'].unique()):
        prueba = c['bloque'] == b
        ini, fin = c.loc[prueba, 't2'].min(), c.loc[prueba, 't2'].max()
        entrena = (c['t2'] <= ini - paso) | (c['t2'] >= fin + paso)
        if entrena.sum() < 20_000:
            continue
        if tramo is None:
            cortes = c.loc[entrena, variable].quantile([1 / 3, 2 / 3]).to_numpy()
            tr = np.digitize(c[variable].to_numpy(), cortes)
        else:
            tr = tramo
        e, p = c[entrena], c[prueba]
        fija = mejor_celda(e, col)
        elegida = {k: mejor_celda(e[tr[entrena.to_numpy()] == k], col) for k in range(3)}
        usa = p['celda'].to_numpy() == pd.Series(tr[prueba.to_numpy()]).map(elegida).to_numpy()
        if usa.sum() < MIN_N or (p['celda'] == fija).sum() < MIN_N:
            continue
        j_pol, j_fija = puntaje(p.loc[usa, col].to_numpy()), puntaje(p.loc[p['celda'] == fija, col].to_numpy())
        filas.append({'bloque': f'{b // 2}S{1 + b % 2}', 'n_entrena': int(entrena.sum()), 'J_politica': j_pol,
                      'J_fija': j_fija, 'delta': j_pol - j_fija, 'fija': fija})
    return pd.DataFrame(filas)


def main():
    c = cargar().reset_index(drop=True)
    print(f'{len(c):,} configuraciones, {c["id"].nunique():,} iteraciones; celdas: {c["celda"].nunique()}')
    filas = []
    for h, col in HORIZONTES.items():
        print(f'\n===== Horizonte {h} días =====')
        for v in est.ESTADO_BASE:
            d = delta(c, col, h, f's2_{v}')
            if d.empty:
                print(f's2_{v}: sin semestres de prueba con entrenamiento suficiente')
                continue
            filas.append({'H': h, 'variable': v, 'semestres': len(d), 'delta_medio': d['delta'].mean(),
                          'positivos': int((d['delta'] > 0).sum()), 'J_fija_media': d['J_fija'].mean()})
            if v == 'vol_56d':
                print(f'detalle s2_{v}:\n{d.round(1).to_string(index=False)}')
        rng = np.random.default_rng(0)
        ids = c['id'].to_numpy()
        medias = []
        for _ in range(PLACEBOS):
            azar = rng.integers(0, 3, ids.max() + 1)[ids]  # un tramo al azar por iteración
            d = delta(c, col, h, 's2_vol_56d', tramo=azar)
            if len(d):
                medias.append(d['delta'].mean())
        filas.append({'H': h, 'variable': f'placebo (media de {len(medias)})', 'semestres': 0,
                      'delta_medio': float(np.mean(medias)), 'positivos': 0, 'J_fija_media': np.nan})
        print(f'placebo: Δ medio {np.mean(medias):,.0f}, desviación entre repeticiones {np.std(medias):,.0f}')
    r = pd.DataFrame(filas).round(1)
    print('\n' + r.to_string(index=False))
    r.to_csv(SALIDA / 'p1_politica_tabulada.csv', index=False)

    print('\n===== Cómo se vería la política con toda la muestra (H = 365, tercil de s2_vol_56d) =====')
    cortes = c['s2_vol_56d'].quantile([1 / 3, 2 / 3]).to_numpy()
    tr = np.digitize(c['s2_vol_56d'].to_numpy(), cortes)
    for k, nombre in enumerate(('volatilidad baja', 'media', 'alta')):
        g = c[tr == k]
        print(f'{nombre:18s} -> {mejor_celda(g, "res")}   (J {puntaje(g.loc[g["celda"] == mejor_celda(g, "res"), "res"].to_numpy()):,.0f})')
    print(f'fija global         -> {mejor_celda(c, "res")}')


if __name__ == '__main__':
    main()
