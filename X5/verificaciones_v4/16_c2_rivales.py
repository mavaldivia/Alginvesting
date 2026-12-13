"""[X5V4-C2] Rivales a vencer (`resources/x5/v4/{ACTIVO}_s{SEMILLA}/`; por defecto BTCUSD_s0): la mejor configuración fija y un modelo simple.

Datos: las configuraciones (250.000 en BTCUSD_s0) de `entrenamiento/contexto.parquet`, solo la parte de entrenamiento de `[X5V4-B4]` (el examen
final no se abre) y validación cruzada por bloques de `t`: se entrena con dos bloques y se predice el tercero.

Tabla A, el modelo simple como evaluador (rival de la red evaluadora `[X5V4-C4]`): predice el ΔP&L (`res`: cuenta quemada cerrada
al quemarse), la mayor caída y "casi quemar" (valor de la cuenta bajo la mitad del capital). Conjuntos de entradas:
  y = (A, factor_B, pérdida máxima, tope)             lo que sabe una configuración fija
  s + y = estado de hoy `s_t` más `y`                   lo que sabe quien decide hoy (el futuro `h_t` aún no se conoce)
  s + h + y = lo anterior más el escenario `h_t`        entradas de la red evaluadora
  s + h + y + soportes = lo anterior más N y los soportes por tramo de distancia (referencia)
Modelos: regresión (Ridge con términos de segundo grado) y árboles sumados (HistGradientBoosting).

Tabla B, el modelo simple como decisor (rival de la red decisora `[X5V4-C5]`). Se compara, para un colchón dado (probabilidad máxima
de casi quemar), con la mejor configuración fija:
  fija: la celda (tope en 5 tramos + sin tope × pérdida máxima en 3 tramos = 18 celdas, como `14_biobjetivo.py`) de mayor ganancia
        media del entrenamiento con P(casi quemar) <= colchón;
  modelo: para cada iteración elige la celda de mayor ΔP&L predicho entre las de P(casi quemar) predicha <= colchón, mirando solo `s_t`.
Como `y` se sortea al azar e independiente de `s_t`, el resultado de una política se mide con las filas de validación cuya celda
es la que ella eligió para esa iteración. Δ y su intervalo del 90 % salen de remuestrear iteraciones.

Ojo: `s2_*` (estado al inicio del futuro) no entra como entrada: los futuros `t2` de validación también aparecen en el
entrenamiento con otro `t`, y `s2_*` los identificaría. Ese caso lo cubre `13_politica_tabulada.py` (con purga por `t2`).

    caffeinate -i python X5/verificaciones_v4/16_c2_rivales.py [--activo ETHUSD] [--semilla 0]
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import r2_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / 'scripts'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import X5V4_corrida as co  # noqa: E402
import X5V4_objetivo as ob  # noqa: E402
import X5V4_separacion as sep  # noqa: E402

CR = co.corrida()
CARPETA, SALIDA, TR = CR.carpeta, CR.salida_c2, CR.tramos
COLCHONES = (0.15, 0.25)
REMUESTREOS = 500
N_TOPE = len(TR.tope_medios)  # la celda de tope `N_TOPE` es "sin tope"
TOPE_CORTES, TOPE_MEDIOS = TR.tope_cortes, TR.tope_medios + [TR.tope_max]
PM_CORTES, PM_MEDIOS = TR.pm_cortes, TR.pm_medios
N_CELDAS = (N_TOPE + 1) * 3
ESTADO = ['s_vol_7d', 's_vol_56d', 's_rango_30d', 's_vol_rel', 's_dd_30d']
ESCENARIO = ['h_ret_T', 'h_vol_T', 'h_dd_max_T', 'h_eficiencia_T']
CONFIG = ['a', 'factor_b', 'perdida_max', 'tope_f', 'sin_tope_f']
SOPORTES = ['n'] + [f'n_tramo_{i}' for i in range(10)]
CONJUNTOS = {'y': CONFIG, 's + y': ESTADO + CONFIG, 's + h + y': ESTADO + ESCENARIO + CONFIG,
             's + h + y + soportes': ESTADO + ESCENARIO + CONFIG + SOPORTES}
OBJETIVOS = {'res': 'ΔP&L', 'caida_max_usd': 'mayor caída', 'casi': 'casi quemar'}
pd.set_option('display.width', 220)


def regresion():
    return make_pipeline(StandardScaler(), PolynomialFeatures(2, include_bias=False), Ridge(alpha=100.0))


def arboles():
    return HistGradientBoostingRegressor(max_iter=200, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=200,
                                         l2_regularization=1.0, random_state=0)


MODELOS = {'regresión': regresion, 'árboles': arboles}


def celda_de(tope, perdida_max) -> np.ndarray:
    t = np.asarray(pd.cut(tope, TOPE_CORTES, labels=False), float)
    t = np.where(np.isnan(t), N_TOPE, t)
    return (t * 3 + np.asarray(pd.cut(perdida_max, PM_CORTES, labels=False), float)).astype(int)


def cargar() -> pd.DataFrame:
    """Filas de entrenamiento (examen final excluido) con entradas, resultados y celda."""
    ctx = pd.read_parquet(CARPETA / 'entrenamiento' / 'contexto.parquet')
    asign = pd.read_parquet(CARPETA / 'entrenamiento' / 'separacion.parquet')
    df = sep.filas(ctx, asign, sep.ENTRENA).merge(asign[['id', 'bloque']], on='id')
    r = co.resultado(CR)
    v = pd.read_parquet(CARPETA / 'configs', columns=['id', 'config', 'valor_min_usd'])
    df = df.merge(r, on=['id', 'config'], validate='one_to_one').merge(v, on=['id', 'config'], validate='one_to_one')
    df['casi'] = (df['valor_min_usd'] < ob.HOLGURA * ob.CAPITAL).astype(float)
    df['tope_f'] = df['tope'].fillna(TR.tope_max)  # sin tope = tope máximo del rango; `sin_tope_f` lo distingue
    df['sin_tope_f'] = df['sin_tope'].astype(float)
    df['celda'] = celda_de(df['tope'].to_numpy(), df['perdida_max'].to_numpy())
    return df.reset_index(drop=True)


def cuadricula(df: pd.DataFrame) -> pd.DataFrame:
    """Una `y` representativa por celda (A y factor_B en su mediana: no mueven el resultado, `C1_resultados.md`)."""
    g = pd.DataFrame({'a': df['a'].median(), 'factor_b': df['factor_b'].median()}, index=range(N_CELDAS))
    g['perdida_max'] = [PM_MEDIOS[c % 3] for c in range(N_CELDAS)]
    g['tope_f'] = [TOPE_MEDIOS[c // 3] for c in range(N_CELDAS)]
    g['sin_tope_f'] = [float(c // 3 == N_TOPE) for c in range(N_CELDAS)]
    return g


def nombre_celda(c: int) -> str:
    t, p = c // 3, c % 3
    tope = 'sin tope' if t == N_TOPE else f'tope {co.num(TR.tope_bordes[t])}-{co.num(TR.tope_bordes[t + 1])}'
    return f'{tope} | PM {TR.pm_bordes[p]:.0f}-{TR.pm_bordes[p + 1]:.0f}'


def evaluar_filas(d: pd.DataFrame) -> dict:
    return ob.evaluar(d['res'], d['quemada'], d['valor_min_usd'])


def mejor_fija(entrena: pd.DataFrame, colchon: float) -> int:
    cel = pd.DataFrame({c: evaluar_filas(g) for c, g in entrena.groupby('celda')}).T
    e = ob.elegir(cel, colchon)
    if e is None:  # como `elegir_celdas`: si ninguna cumple, la más segura
        c = int(cel['p_casi'].idxmin())
        print(f'  AVISO: ninguna celda fija cumple el colchón {colchon}; se usa la más segura, {nombre_celda(c)}')
        return c
    return int(e.name)


def elegir_celdas(pred_res: np.ndarray, pred_casi: np.ndarray, colchon: float) -> np.ndarray:
    """Por iteración, la celda de mayor ΔP&L predicho con P(casi quemar) predicha <= colchón (si ninguna, la de menor P)."""
    puntaje = np.where(pred_casi <= colchon, pred_res, -np.inf)
    return np.where(np.isfinite(puntaje).any(axis=1), puntaje.argmax(axis=1), pred_casi.argmin(axis=1))


def correr_pliegues(df: pd.DataFrame):
    """Tabla A (predicciones fuera de muestra por conjunto de entradas y modelo) y celdas elegidas por el modelo `s + y`."""
    grid = cuadricula(df)
    pred = {(cj, mo, ob_): np.full(len(df), np.nan) for cj in CONJUNTOS for mo in MODELOS for ob_ in OBJETIVOS}
    elegidas = {(mo, c): {} for mo in MODELOS for c in COLCHONES}  # (modelo, colchón) -> {id: celda}
    fija = {c: {} for c in COLCHONES}                              # colchón -> {bloque: celda}
    t0 = time.time()
    bloques = sorted(df['bloque'].unique())
    for k, b in enumerate(bloques):
        ent, val = (df['bloque'] != b).to_numpy(), (df['bloque'] == b).to_numpy()
        for c in COLCHONES:
            fija[c][b] = mejor_fija(df[ent], c)
        est_val = df.loc[val].drop_duplicates('id')[['id'] + ESTADO].reset_index(drop=True)
        for cj, cols in CONJUNTOS.items():
            for mo, fabrica in MODELOS.items():
                if mo == 'regresión' and cj == 's + h + y + soportes':
                    continue  # 25 variables con segundo grado: sin valor extra sobre los árboles
                for ob_ in OBJETIVOS:
                    m = fabrica().fit(df.loc[ent, cols].to_numpy(), df.loc[ent, ob_].to_numpy())
                    pred[(cj, mo, ob_)][val] = m.predict(df.loc[val, cols].to_numpy())
                    if cj == 's + y' and ob_ in ('res', 'casi'):
                        X = np.hstack([np.repeat(est_val[ESTADO].to_numpy(), N_CELDAS, axis=0),
                                       np.tile(grid[CONFIG].to_numpy(), (len(est_val), 1))])
                        pred[('grilla', mo, ob_)] = {**pred.get(('grilla', mo, ob_), {}),
                                                     b: m.predict(X).reshape(len(est_val), N_CELDAS)}
                if cj == 's + y':
                    for c in COLCHONES:
                        pr, pc = pred[('grilla', mo, 'res')][b], pred[('grilla', mo, 'casi')][b]
                        elegidas[(mo, c)].update(dict(zip(est_val['id'], elegir_celdas(pr, np.clip(pc, 0, 1), c))))
        print(f'  pliegue {k + 1}/{len(bloques)} listo ({time.time() - t0:.0f} s)', flush=True)
    return pred, elegidas, fija


def tabla_a(df: pd.DataFrame, pred: dict) -> pd.DataFrame:
    filas = []
    for (cj, mo, ob_), p in pred.items():
        if cj == 'grilla' or np.isnan(p).all():
            continue
        y = df[ob_].to_numpy()
        filas.append({'entradas': cj, 'modelo': mo, 'objetivo': OBJETIVOS[ob_],
                      'valor': roc_auc_score(y, p) if ob_ == 'casi' else r2_score(y, p),
                      'medida': 'AUC' if ob_ == 'casi' else 'R²'})
    t = pd.DataFrame(filas)
    t['columna'] = t['objetivo'] + ' (' + t['medida'] + ')'
    return t.pivot_table(index=['entradas', 'modelo'], columns='columna', values='valor', sort=False)


def sumas_por_iteracion(df: pd.DataFrame, mascara: np.ndarray, ids: np.ndarray):
    inv = np.searchsorted(ids, df['id'].to_numpy())
    w = mascara.astype(float)
    return (np.bincount(inv, w * df['res'], len(ids)), np.bincount(inv, w, len(ids)),
            np.bincount(inv, w * df['casi'], len(ids)))


def remuestrear(a, b, rng) -> dict:
    """Δ de media del ΔP&L y de P(casi quemar) de la política `a` contra `b`, remuestreando iteraciones."""
    n = len(a[0])
    dm, dc = [], []
    for _ in range(REMUESTREOS // 100):
        w = rng.multinomial(n, np.full(n, 1 / n), size=100).astype(float)
        sa, na, ca = (w @ x for x in a)
        sb, nb, cb = (w @ x for x in b)
        dm.append(sa / na - sb / nb)
        dc.append(ca / na - cb / nb)
    dm, dc = np.concatenate(dm), np.concatenate(dc)
    return {'Δ media': dm.mean(), 'Δ p5': np.percentile(dm, 5), 'Δ p95': np.percentile(dm, 95), 'P(Δ media > 0)': (dm > 0).mean(),
            'Δ p_casi': dc.mean()}


def tabla_b(df: pd.DataFrame, elegidas: dict, fija: dict, etiqueta: str = 's', mostrar: bool = True):
    rng = np.random.default_rng(0)
    ids = np.sort(df['id'].unique())
    filas, por_grupo = [], []
    df = df.assign(anio=df['t2'].dt.year, vol_futuro=pd.qcut(df['h_vol_T'], 3, labels=['futuro calmo', 'futuro medio', 'futuro volátil']))
    for c in COLCHONES:
        mascaras = {'fija': (df['celda'] == df['bloque'].map(fija[c])).to_numpy()}
        for mo in MODELOS:
            mascaras[f'{mo} ({etiqueta})'] = (df['celda'] == df['id'].map(elegidas[(mo, c)])).to_numpy()
        base = sumas_por_iteracion(df, mascaras['fija'], ids)
        for nombre, m in mascaras.items():
            d = df[m]
            e = evaluar_filas(d)
            extra = {} if nombre == 'fija' else remuestrear(sumas_por_iteracion(df, m, ids), base, rng)
            filas.append({'colchón': c, 'política': nombre, 'filas': e['n'], 'media': e['media'], 'p_casi': e['p_casi'],
                          'p_quemar': e['p_quemar'], 'cvar10': e['cvar10'], **extra})
            for por in ('anio', 'vol_futuro'):
                for g, dg in d.groupby(por, observed=True):
                    eg = evaluar_filas(dg)
                    por_grupo.append({'colchón': c, 'política': nombre, 'agrupado por': por, 'grupo': g, 'media': eg['media'],
                                      'p_casi': eg['p_casi']})
        if mostrar:
            print(f'  celdas de la fija (por bloque), colchón {c}: ' + ', '.join(f'{b}: {nombre_celda(x)}' for b, x in fija[c].items()))
            for mo in MODELOS:
                uso = pd.Series(elegidas[(mo, c)]).map(nombre_celda).value_counts(normalize=True).head(4).round(2)
                print(f'  celdas más elegidas por {mo} ({etiqueta}), colchón {c}: ' + '; '.join(f'{k} {v}' for k, v in uso.items()))
    return pd.DataFrame(filas), pd.DataFrame(por_grupo)


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    df = cargar()
    print(f'{CR.nombre}: {len(df):,} filas de entrenamiento, {df["id"].nunique():,} iteraciones, bloques {sorted(df["bloque"].unique())}')
    pred, elegidas, fija = correr_pliegues(df)
    a = tabla_a(df, pred)
    print('\n== Tabla A: el modelo simple como evaluador (fuera de muestra, validación cruzada por bloques de t) ==')
    print(a.round(3).to_string())
    a.to_csv(SALIDA / 'c2_tabla_a.csv')
    b, g = tabla_b(df, elegidas, fija)
    print('\n== Tabla B: el modelo simple como decisor contra la mejor fija ==')
    print(b.round(3).to_string(index=False))
    for c in COLCHONES:
        print(f'\n== Por año de t2 y por tipo de futuro (colchón {c}): media | p_casi ==')
        x = g[g['colchón'] == c].pivot_table(index=['agrupado por', 'grupo'], columns='política', values=['media', 'p_casi'], sort=False)
        print(x.round(2).to_string())
    b.to_csv(SALIDA / 'c2_tabla_b.csv', index=False)
    g.to_csv(SALIDA / 'c2_por_grupo.csv', index=False)


if __name__ == '__main__':
    main()
