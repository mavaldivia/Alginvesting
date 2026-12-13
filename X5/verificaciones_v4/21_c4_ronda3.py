"""[X5V4-C4] Ronda 3 de la red evaluadora: `alpha` más fuerte y elección por validación cruzada anidada por bloques de tiempo.

Mismos datos, pliegues, entradas, rival (árboles de `[X5V4-C2]`) y medidas que `19_c4_evaluadora.py` (se importa de ahí). Criterio anotado en
`decisiones.md` (2026-12-10) antes de calcular: la red gana si supera a los árboles en R² del ΔP&L, R² de la mayor caída y AUC de casi quemar con
todas las filas juntas y, en cada medida, en al menos 2 de los 3 bloques.

Cambios contra la ronda 2: `alpha` de 10, 30 y 100 (10 era el borde de la grilla) y el ajuste (tamaño, `alpha`) se elige dentro del entrenamiento
de cada pliegue externo: se entrena con uno de sus dos bloques y se valida con el otro, en los dos sentidos; error = error cuadrático medio de las
tres salidas estandarizadas, promediado entre pliegues internos y semillas. El bloque de validación externo no entra en la elección, y cada pliegue
externo puede elegir un ajuste distinto. Si pierde, la sección se detiene hasta tener un activo nuevo (decisiones.md).

    caffeinate -i python X5/verificaciones_v4/21_c4_ronda3.py [--activo ETHUSD] [--semilla 0]
"""
import importlib.util
import time
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('c4', RAIZ / 'X5' / 'verificaciones_v4' / '19_c4_evaluadora.py')
c4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c4)
c2 = c4.c2

SALIDA = c2.SALIDA
ENTRADAS, OBJETIVOS, SEMILLAS = c4.ENTRADAS, c4.OBJETIVOS, c4.SEMILLAS
ARQUITECTURAS = {f'{n} a={a:g}': (c, a) for a in (10.0, 30.0, 100.0)
                 for n, c in (('32x32', (32, 32)), ('64x64', (64, 64)), ('128x64x32', (128, 64, 32)))}
MEDIDAS = ('R² ΔP&L', 'R² mayor caída', 'AUC casi quemar')


def error_anidado(X, Y, ids, tt, bq) -> pd.Series:
    """Error de cada (tamaño, `alpha`) dentro de un entrenamiento externo: entrena con un bloque, valida con el otro, en los dos sentidos."""
    sd = Y.std(axis=0)
    errores = {a: [] for a in ARQUITECTURAS}
    for b in np.unique(bq):
        ent, val = bq != b, bq == b
        for a, (capas, alpha) in ARQUITECTURAS.items():
            for s in SEMILLAS:
                predecir, _, _ = c4.ajustar(X[ent], Y[ent], ids[ent], tt[ent], capas, alpha, s)
                errores[a].append(np.mean(((predecir(X[val]) - Y[val]) / sd) ** 2))
    return pd.Series({a: np.mean(e) for a, e in errores.items()})


def correr(df: pd.DataFrame):
    """Predicciones fuera de muestra de los árboles, de cada ajuste fijo y de la red elegida por pliegue; error anidado de cada ajuste."""
    X, Y, ids, tt, bq = df[ENTRADAS].to_numpy(), df[OBJETIVOS].to_numpy(), df['id'].to_numpy(), df['t'].to_numpy(), df['bloque'].to_numpy()
    arboles = np.full((len(df), 3), np.nan)
    fijas = {(a, s): np.full((len(df), 3), np.nan) for a in ARQUITECTURAS for s in SEMILLAS}
    elegida = {s: np.full((len(df), 3), np.nan) for s in SEMILLAS}
    elecciones = []
    t0 = time.time()
    for b in sorted(df['bloque'].unique()):
        ent, val = bq != b, bq == b
        for j in range(len(OBJETIVOS)):
            arboles[val, j] = c2.arboles().fit(X[ent], Y[ent, j]).predict(X[val])
        err = error_anidado(X[ent], Y[ent], ids[ent], tt[ent], bq[ent])
        elegido = err.idxmin()
        elecciones.append({'bloque de validación': b, 'elegido': elegido} | {f'error anidado {a}': e for a, e in err.items()})
        for a, (capas, alpha) in ARQUITECTURAS.items():
            for s in SEMILLAS:
                predecir, _, _ = c4.ajustar(X[ent], Y[ent], ids[ent], tt[ent], capas, alpha, s)
                fijas[(a, s)][val] = predecir(X[val])
        for s in SEMILLAS:
            elegida[s][val] = fijas[(elegido, s)][val]
        print(f'  bloque {b} listo, elegido {elegido} ({time.time() - t0:.0f} s)', flush=True)
    return arboles, fijas, elegida, pd.DataFrame(elecciones)


def tabla(df: pd.DataFrame, modelos: dict) -> pd.DataFrame:
    """Medidas por bloque y con todas las filas; `modelos`: nombre -> lista de predicciones (una por semilla), se promedian las medidas."""
    filas = []
    for nombre, lista in modelos.items():
        for b in ['todos'] + sorted(df['bloque'].unique()):
            m = np.ones(len(df), bool) if b == 'todos' else (df['bloque'] == b).to_numpy()
            r = pd.DataFrame([c4.medidas(df[m], P[m]) for P in lista]).mean()
            filas.append({'modelo': nombre, 'bloque': b, **r.to_dict()})
    return pd.DataFrame(filas)


def veredicto(t: pd.DataFrame, nombre: str) -> pd.DataFrame:
    filas = []
    for k in MEDIDAS:
        ar, rd = t[t['modelo'] == 'árboles'].set_index('bloque')[k], t[t['modelo'] == nombre].set_index('bloque')[k]
        d = rd - ar
        gana_bloques = int((d.drop('todos') > 0).sum())
        filas.append({'medida': k, 'árboles': ar['todos'], 'red': rd['todos'], 'Δ': d['todos'],
                      'bloques que gana (de 3)': gana_bloques, 'gana': bool(d['todos'] > 0 and gana_bloques >= 2)})
    return pd.DataFrame(filas)


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    pd.set_option('display.width', 250)
    pd.set_option('display.max_columns', 40)
    df = c2.cargar()
    print(f'{len(df):,} filas de entrenamiento, {df["id"].nunique():,} iteraciones, {len(ENTRADAS)} entradas {ENTRADAS}')
    arboles, fijas, elegida, elecciones = correr(df)
    nombre = 'red elegida (anidada)'
    modelos = {'árboles': [arboles], nombre: list(elegida.values())} | {a: [fijas[(a, s)] for s in SEMILLAS] for a in ARQUITECTURAS}
    t = tabla(df, modelos)
    print('\n== Ajuste elegido por pliegue y error anidado de cada ajuste (menor es mejor) ==')
    print(elecciones.round(4).T.to_string(header=False))
    v = veredicto(t, nombre)
    print('\n== Veredicto contra los árboles (criterio de decisiones.md, 2026-12-10) ==')
    print(v.round(3).to_string(index=False))
    print('LA RED GANA' if v['gana'].all() else 'LA RED NO GANA')
    print('\n== Por bloque (red elegida contra árboles) ==')
    print(t[t['modelo'].isin(['árboles', nombre])].round(3).to_string(index=False))
    print('\n== Referencia, no entra en el criterio: cada ajuste fijo con todas las filas (promedio de 3 semillas) ==')
    print(t[(t['bloque'] == 'todos') & ~t['modelo'].isin(['árboles', nombre])].round(3).to_string(index=False))
    P_red = np.mean(list(elegida.values()), axis=0)
    di = pd.DataFrame({'árboles': c4.dentro_de_iteracion(df, arboles), nombre: c4.dentro_de_iteracion(df, P_red)}).T
    print('\n== Diagnóstico para C5: ¿ordena bien las 5 configuraciones de una misma iteración? ==')
    print(di.round(3).to_string())
    t.to_csv(SALIDA / 'c4_r3_medidas.csv', index=False)
    v.to_csv(SALIDA / 'c4_r3_veredicto.csv', index=False)
    elecciones.to_csv(SALIDA / 'c4_r3_elecciones.csv', index=False)
    di.to_csv(SALIDA / 'c4_r3_dentro_de_iteracion.csv')


if __name__ == '__main__':
    main()
