"""[X5V4-C4] Red evaluadora: red neuronal de propagación hacia adelante (FFNN) `(s_t, h_t, y_t) -> (ΔP&L, mayor caída, casi quemar)`.

Mismos datos, bloques de validación cruzada y medidas que `16_c2_rivales.py` (`[X5V4-C2]`; se importa de ahí): solo el entrenamiento
de `[X5V4-B4]` (el examen final no se abre), se entrena con dos bloques de `t` y se predice el tercero. El rival es el modelo simple de
la Tabla A de C2 con las mismas entradas (`s + h + y`, árboles sumados); aquí se recalcula en los mismos pliegues.

Criterio, escrito antes de calcular: la red gana si, fuera de muestra, supera a los árboles en las tres medidas (R² del ΔP&L, R² de la
mayor caída y AUC de casi quemar) con todas las filas juntas y, en cada medida, en al menos 2 de los 3 bloques. Si no, no gana
(se informa el margen) y no se sigue con `[X5V4-C5]` sin decidirlo.

Red: `sklearn.neural_network.MLPRegressor` con una salida por resultado (estandarizadas), ReLU, Adam. Se prueban 3 tamaños de capas ×
3 intensidades de regularización L2 (`alpha`) con 3 semillas cada uno. El ajuste se elige por el error en el tramo final de `t` del propio
entrenamiento (15 % de las iteraciones, con un hueco del 1 % antes), que también corta el entrenamiento (paciencia), nunca por el bloque de
validación. Los errores por tipo de futuro usan el promedio de las 3 semillas del ajuste elegido.

Ronda 1 (2026-12-07): el tramo interno se separó al azar por `id` y `alpha` fue 1e-4. La red perdió contra los árboles en las tres medidas y
los tres bloques (R² 0,22 contra 0,37 en ΔP&L, mejor tamaño 128x64x32). El error interno (0,35) era muy mejor que el de afuera: las
iteraciones vecinas en `t` comparten estado y soportes, y ese tramo no detectaba el sobreajuste. Ronda 2 (esta versión): tramo interno por
tiempo con hueco y `alpha` de 1e-4, 1 y 10. El criterio de arriba no cambia. Variantes probadas en total: 9 ajustes en la ronda 1 (3 tamaños × 3
semillas, 1 `alpha`) y 27 aquí (3 tamaños × 3 `alpha` × 3 semillas).

    caffeinate -i python X5/verificaciones_v4/19_c4_evaluadora.py [--activo ETHUSD] [--semilla 0]
"""
import copy
import importlib.util
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import r2_score, roc_auc_score
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler

RAIZ = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('c2', RAIZ / 'X5' / 'verificaciones_v4' / '16_c2_rivales.py')
c2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c2)

SALIDA = c2.SALIDA
ENTRADAS = c2.ESTADO + c2.ESCENARIO + c2.CONFIG
OBJETIVOS = list(c2.OBJETIVOS)  # res, caida_max_usd, casi
ARQUITECTURAS = {f'{n} a={a:g}': (c, a) for a in (1e-4, 1.0, 10.0)
                 for n, c in (('32x32', (32, 32)), ('64x64', (64, 64)), ('128x64x32', (128, 64, 32)))}
SEMILLAS = (0, 1, 2)
MAX_EPOCAS, PACIENCIA, LOTE = 80, 6, 512
FRACCION_INTERNA, HUECO_INTERNO = 0.15, 0.01


def tramo_interno(ids: np.ndarray, t: np.ndarray):
    """Máscaras (interno, hueco) por `id`: el 15 % de iteraciones de `t` más reciente es el tramo interno y el 1 % anterior se descarta."""
    ids_u, pos = np.unique(ids, return_index=True)
    orden = ids_u[np.argsort(t[pos], kind='stable')]
    n_int, n_hueco = int(FRACCION_INTERNA * len(orden)), int(HUECO_INTERNO * len(orden))
    interno = np.isin(ids, orden[len(orden) - n_int:])
    hueco = np.isin(ids, orden[len(orden) - n_int - n_hueco:len(orden) - n_int])
    return interno, hueco


def ajustar(X: np.ndarray, Y: np.ndarray, ids: np.ndarray, t: np.ndarray, capas: tuple, alpha: float, semilla: int):
    """Entrena una red y devuelve (función de predicción, error interno, épocas)."""
    interno, hueco = tramo_interno(ids, t)
    ent = ~interno & ~hueco
    esc = StandardScaler().fit(X[ent])
    mu, sd = Y[ent].mean(axis=0), Y[ent].std(axis=0)
    xe, ye = esc.transform(X[ent]), (Y[ent] - mu) / sd
    xv, yv = esc.transform(X[interno]), (Y[interno] - mu) / sd
    red = MLPRegressor(hidden_layer_sizes=capas, alpha=alpha, batch_size=LOTE, learning_rate_init=1e-3, random_state=semilla)
    mejor, mejor_red, malas, ep = np.inf, None, 0, 0
    for ep in range(1, MAX_EPOCAS + 1):
        red.partial_fit(xe, ye)
        perdida = float(np.mean((red.predict(xv) - yv) ** 2))
        if perdida < mejor - 1e-4:
            mejor, mejor_red, malas = perdida, copy.deepcopy(red), 0
        else:
            malas += 1
            if malas >= PACIENCIA:
                break
    return (lambda Xn: mejor_red.predict(esc.transform(Xn)) * sd + mu), mejor, ep


def medidas(d: pd.DataFrame, P: np.ndarray) -> dict:
    return {'R² ΔP&L': r2_score(d['res'], P[:, 0]), 'R² mayor caída': r2_score(d['caida_max_usd'], P[:, 1]),
            'AUC casi quemar': roc_auc_score(d['casi'], P[:, 2])}


def correr(df: pd.DataFrame):
    """Predicciones fuera de muestra de los árboles y de cada (tamaño, semilla); error interno y épocas de cada ajuste."""
    X, Y, ids, tt = df[ENTRADAS].to_numpy(), df[OBJETIVOS].to_numpy(), df['id'].to_numpy(), df['t'].to_numpy()
    arboles = np.full((len(df), 3), np.nan)
    redes = {(a, s): np.full((len(df), 3), np.nan) for a in ARQUITECTURAS for s in SEMILLAS}
    ajustes = []
    t0 = time.time()
    for b in sorted(df['bloque'].unique()):
        ent, val = (df['bloque'] != b).to_numpy(), (df['bloque'] == b).to_numpy()
        for j, o in enumerate(OBJETIVOS):
            arboles[val, j] = c2.arboles().fit(X[ent], Y[ent, j]).predict(X[val])
        for a, (capas, alpha) in ARQUITECTURAS.items():
            for s in SEMILLAS:
                predecir, interno, epocas = ajustar(X[ent], Y[ent], ids[ent], tt[ent], capas, alpha, s)
                redes[(a, s)][val] = predecir(X[val])
                ajustes.append({'bloque': b, 'tamaño': a, 'semilla': s, 'error interno': interno, 'épocas': epocas})
        print(f'  bloque {b} listo ({time.time() - t0:.0f} s)', flush=True)
    return arboles, redes, pd.DataFrame(ajustes)


def tabla_medidas(df: pd.DataFrame, arboles: np.ndarray, redes: dict) -> pd.DataFrame:
    filas = []
    modelos = {'árboles': {0: arboles}} | {a: {s: redes[(a, s)] for s in SEMILLAS} for a in ARQUITECTURAS}
    for nombre, por_semilla in modelos.items():
        for b in [None] + sorted(df['bloque'].unique()):
            m = np.ones(len(df), bool) if b is None else (df['bloque'] == b).to_numpy()
            res = pd.DataFrame([medidas(df[m], P[m]) for P in por_semilla.values()])
            filas.append({'modelo': nombre, 'bloque': 'todos' if b is None else b, **res.mean().to_dict(),
                          **{f'{k} mín-máx': f'{res[k].min():.3f} a {res[k].max():.3f}' for k in res}})
    return pd.DataFrame(filas)


def elegir_tamano(ajustes: pd.DataFrame) -> str:
    return ajustes.groupby('tamaño')['error interno'].mean().idxmin()


def veredicto(t: pd.DataFrame, tamano: str) -> pd.DataFrame:
    filas = []
    for k in ('R² ΔP&L', 'R² mayor caída', 'AUC casi quemar'):
        ar, rd = t[t['modelo'] == 'árboles'].set_index('bloque')[k], t[t['modelo'] == tamano].set_index('bloque')[k]
        d = rd - ar
        filas.append({'medida': k, 'árboles': ar['todos'], 'red': rd['todos'], 'Δ': d['todos'],
                      'bloques que gana (de 3)': int((d.drop('todos') > 0).sum()), 'gana': bool(d['todos'] > 0 and (d.drop('todos') > 0).sum() >= 2)})
    return pd.DataFrame(filas)


def dentro_de_iteracion(df: pd.DataFrame, P: np.ndarray) -> dict:
    """Diagnóstico para `[X5V4-C5]` (no entra en el criterio): las 5 configuraciones de una iteración comparten estado, futuro y soportes y
    difieren solo en `y`. R² del resultado una vez restado el promedio de cada iteración, y cuánto gana en ΔP&L elegir en cada iteración la
    configuración de mayor ΔP&L predicho, contra tomar una al azar (el máximo posible es elegir la mejor de las 5)."""
    out = {}
    for j, (col, et) in enumerate((('res', 'ΔP&L'), ('caida_max_usd', 'mayor caída'))):
        real = df[col] - df.groupby('id')[col].transform('mean')
        pred = pd.Series(P[:, j], index=df.index)
        pred = pred - pred.groupby(df['id']).transform('mean')
        out[f'R² dentro de iteración ({et})'] = 1 - ((real - pred) ** 2).sum() / (real ** 2).sum()
    d = df[['id', 'res']].assign(p=P[:, 0])
    out['gana al elegir con el modelo (USD)'] = d.loc[d.groupby('id')['p'].idxmax(), 'res'].mean() - d['res'].mean()
    out['gana al elegir la mejor (USD)'] = d.groupby('id')['res'].max().mean() - d['res'].mean()
    return out


def errores_por_tipo(df: pd.DataFrame, P_red: np.ndarray, P_arb: np.ndarray) -> pd.DataFrame:
    """Error medio absoluto (MAE) y sesgo (predicho − real) de la red y de los árboles, por año del futuro y por tipo de futuro."""
    d = df.assign(**{'año del futuro': df['t2'].dt.year,
                     'volatilidad del futuro': pd.qcut(df['h_vol_T'], 3, labels=['calmo', 'medio', 'volátil']),
                     'dirección del futuro': pd.qcut(df['h_ret_T'], 3, labels=['baja', 'lateral', 'alza'])})
    filas = []
    for por in ('año del futuro', 'volatilidad del futuro', 'dirección del futuro'):
        for g, idx in d.groupby(por, observed=True).groups.items():
            pos = d.index.get_indexer(idx)
            for nombre, P in (('red', P_red), ('árboles', P_arb)):
                fila = {'agrupado por': por, 'grupo': g, 'modelo': nombre, 'filas': len(pos)}
                for j, (col, et) in enumerate((('res', 'ΔP&L'), ('caida_max_usd', 'mayor caída'))):
                    e = P[pos, j] - d[col].to_numpy()[pos]
                    fila[f'{et}: real medio'] = d[col].to_numpy()[pos].mean()
                    fila[f'{et}: MAE'] = np.abs(e).mean()
                    fila[f'{et}: sesgo'] = e.mean()
                fila['casi: real'] = d['casi'].to_numpy()[pos].mean()
                fila['casi: predicho'] = np.clip(P[pos, 2], 0, 1).mean()
                filas.append(fila)
    return pd.DataFrame(filas)


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    pd.set_option('display.width', 250)
    pd.set_option('display.max_columns', 40)
    df = c2.cargar()
    print(f'{len(df):,} filas de entrenamiento, {df["id"].nunique():,} iteraciones, {len(ENTRADAS)} entradas {ENTRADAS}')
    arboles, redes, ajustes = correr(df)
    t = tabla_medidas(df, arboles, redes)
    print('\n== Medidas fuera de muestra (promedio de las 3 semillas; árboles = rival de C2) ==')
    print(t.drop(columns=[c for c in t if 'mín-máx' in c]).round(3).to_string(index=False))
    print('\n== Rango entre semillas (todos los bloques) ==')
    print(t[t['bloque'] == 'todos'][['modelo'] + [c for c in t if 'mín-máx' in c]].to_string(index=False))
    print('\n== Error interno y épocas por tamaño (el error interno elige el tamaño) ==')
    resumen = ajustes.groupby('tamaño')[['error interno', 'épocas']].mean()
    print(resumen.round(4).to_string())
    tamano = elegir_tamano(ajustes)
    print(f'\nTamaño elegido por error interno: {tamano}')
    v = veredicto(t, tamano)
    print('\n== Veredicto contra los árboles (criterio escrito en el encabezado) ==')
    print(v.round(3).to_string(index=False))
    print('LA RED GANA' if v['gana'].all() else 'LA RED NO GANA')
    P_red = np.mean([redes[(tamano, s)] for s in SEMILLAS], axis=0)
    di = pd.DataFrame({'árboles': dentro_de_iteracion(df, arboles)} | {a: dentro_de_iteracion(df, np.mean([redes[(a, s)] for s in SEMILLAS], axis=0))
                                                                         for a in ARQUITECTURAS}).T
    print('\n== Diagnóstico para C5: ¿ordena bien las 5 configuraciones de una misma iteración? (fuera de muestra) ==')
    print(di.round(3).to_string())
    di.to_csv(SALIDA / 'c4_dentro_de_iteracion.csv')
    e = errores_por_tipo(df, P_red, arboles)
    print(f'\n== Errores por tipo de futuro (red = promedio de 3 semillas de {tamano}; MAE y sesgo en USD) ==')
    for por, g in e.groupby('agrupado por', sort=False):
        print(f'\n-- {por} --')
        print(g.drop(columns='agrupado por').round(2).to_string(index=False))
    t.to_csv(SALIDA / 'c4_medidas.csv', index=False)
    ajustes.to_csv(SALIDA / 'c4_ajustes.csv', index=False)
    v.to_csv(SALIDA / 'c4_veredicto.csv', index=False)
    e.to_csv(SALIDA / 'c4_errores_por_tipo.csv', index=False)


if __name__ == '__main__':
    main()
