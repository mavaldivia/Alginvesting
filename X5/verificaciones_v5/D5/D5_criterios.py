"""
D5_criterios.py (`[X5V5-D5]`, parte de Claude)

Con las 20 hipótesis de BTCUSD (H000 a H019), ¿qué combinación ganaría con cada criterio? Solo lectura: no escribe la
memoria ni abre `reservado/`. Cada candidata es una combinación de una hipótesis (promedio de sus semillas); H000 y H001
tienen una sola corrida.

    caffeinate -i python X5/verificaciones_v5/D5/D5_criterios.py
"""

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / 'scripts'))

import config as gc  # noqa: E402
import X5V5_metricas as mt  # noqa: E402

ACTIVO = 'BTCUSD'
CAPITAL = 3000.0


def candidatas() -> pd.DataFrame:
    filas = []
    base = gc.CARPETA_X5_V5 / ACTIVO
    for carpeta in sorted(base.glob('H0*')):
        h = carpeta.name
        ruta = carpeta / 'corridas.parquet'
        if ruta.exists():
            df = pd.read_parquet(ruta)
            df = df[~df['quemada']]
            for comb, g in df.groupby('combinacion'):
                fila = g.iloc[0]
                filas.append({'hip': h, 'comb': int(comb), 'n_semillas': len(g), 'a': fila['a'], 'factor_b': fila['factor_b'],
                              'n': fila['n'], 'perdida_max': fila['perdida_max'], 'delta_h': fila['delta_h'], 'd': fila['d'],
                              'valor': g['valor_final'].to_numpy(), 'caida': g['peor_caida'].to_numpy()})
        else:
            m = mt.de_corrida(carpeta)
            filas.append({'hip': h, 'comb': 0, 'n_semillas': 1, 'a': 3.0, 'factor_b': 0.5, 'n': 180, 'perdida_max': np.nan,
                          'delta_h': np.nan, 'd': None, 'valor': np.array([m['valor_final']]),
                          'caida': np.array([m['peor_caida']])})
    return pd.DataFrame(filas)


def puntajes(fila, w1=1.0, w2=1.0) -> np.ndarray:
    # El v2 escrito aquí: estas tablas son las que se miraron antes de pasar `mt.puntaje` al criterio v3.
    return np.array([w1 * math.log(max(v, mt.PISO_VALOR * CAPITAL) / CAPITAL) - w2 * c
                     for v, c in zip(fila['valor'], fila['caida'])])


def describir(f) -> str:
    partes = [f['hip'], f'comb {f["comb"]}', f'{f["n_semillas"]} semillas']
    for k in ('n', 'a', 'factor_b', 'perdida_max', 'delta_h', 'd'):
        v = f[k]
        if v is not None and not (isinstance(v, float) and math.isnan(v)):
            partes.append(f'{k} {v:g}' if isinstance(v, (int, float, np.floating, np.integer)) else f'{k} {v}')
    return ', '.join(partes)


def tabla_top(t: pd.DataFrame, col: str, k: int = 5, mayor=True) -> str:
    top = t.sort_values(col, ascending=not mayor).head(k)
    lineas = ['| # | Candidata | ' + col + ' | valor final | peor caída |', '|---|---|---|---|---|']
    for i, (_, f) in enumerate(top.iterrows(), 1):
        lineas.append(f'| {i} | {describir(f)} | {f[col]:.3f} | {f["valor_m"]:,.0f} USD | {f["caida_m"] * 100:.1f} % |')
    return '\n'.join(lineas)


def main():
    t = candidatas()
    t['valor_m'] = t['valor'].map(np.mean)
    t['caida_m'] = t['caida'].map(np.mean)
    for w1, w2 in ((1, 1), (1, 0.5), (1, 2), (1, 3)):
        p = t.apply(lambda f: puntajes(f, w1, w2), axis=1)
        t[f'p_{w1}_{w2}'] = p.map(np.mean)
    p = t.apply(puntajes, axis=1)
    t['ee'] = p.map(lambda x: x.std(ddof=1) / math.sqrt(len(x)) if len(x) > 1 else np.nan)
    t['v3'] = t['p_1_1'] - 2 * t['ee'].fillna(0.0)
    t['calmar'] = np.log(t['valor_m'] / CAPITAL) / t['caida_m']
    t['valor_con_tope_50'] = np.where(t['caida_m'] <= 0.50, t['valor_m'], np.nan)
    t['valor_con_tope_55'] = np.where(t['caida_m'] <= 0.55, t['valor_m'], np.nan)
    t['valor_con_tope_60'] = np.where(t['caida_m'] <= 0.60, t['valor_m'], np.nan)

    print(f'# D5: qué ganaría con cada criterio ({len(t)} candidatas de {t["hip"].nunique()} hipótesis)\n')
    print('Candidata = una combinación de una hipótesis, promedio de sus semillas. Solo el tramo de aprendizaje.\n')
    secciones = [
        ('Criterio vigente v2 (w1 = 1, w2 = 1)', 'p_1_1', True),
        ('v2 con la caída pesando la mitad (w2 = 0,5)', 'p_1_0.5', True),
        ('v2 con la caída pesando el doble (w2 = 2)', 'p_1_2', True),
        ('v2 con la caída pesando el triple (w2 = 3)', 'p_1_3', True),
        ('v3 propuesta: puntaje v2 menos 2 errores estándar', 'v3', True),
        ('Calmar: ln(valor final / capital) dividido por la peor caída', 'calmar', True),
        ('Máximo valor final con peor caída promedio de 50 % o menos', 'valor_con_tope_50', True),
        ('Máximo valor final con peor caída promedio de 55 % o menos', 'valor_con_tope_55', True),
        ('Máximo valor final con peor caída promedio de 60 % o menos', 'valor_con_tope_60', True),
        ('v0: máximo valor final (sin quemar)', 'valor_m', True),
    ]
    ganadoras = []
    for titulo, col, mayor in secciones:
        print(f'## {titulo}\n')
        if t[col].notna().sum() == 0:
            print(f'Ninguna candidata cumple (la de menor peor caída promedio tiene {t["caida_m"].min() * 100:.1f} %).\n')
            ganadoras.append((titulo, 'ninguna cumple'))
            continue
        print(tabla_top(t.dropna(subset=[col]), col, 5, mayor), '\n')
        g = t.dropna(subset=[col]).sort_values(col, ascending=not mayor).iloc[0]
        ganadoras.append((titulo, describir(g)))
    # Frontera valor final contra peor caída (v1).
    ordenado = t.sort_values(['valor_m', 'caida_m'], ascending=[False, True])
    frontera, mejor_caida = [], math.inf
    for _, f in ordenado.iterrows():
        if f['caida_m'] < mejor_caida:
            frontera.append(f); mejor_caida = f['caida_m']
    print('## v1: frontera de valor final y peor caída (sin una sola mejor)\n')
    print('| Candidata | valor final | peor caída |\n|---|---|---|')
    for f in sorted(frontera, key=lambda f: f['caida_m']):
        print(f'| {describir(f)} | {f["valor_m"]:,.0f} USD | {f["caida_m"] * 100:.1f} % |')
    print('\n## Quién gana con cada criterio\n')
    print('| Criterio | Ganadora |\n|---|---|')
    for titulo, g in ganadoras:
        print(f'| {titulo} | {g} |')
    print('\n## Cuánto tendría que pesar la caída para que gane otra (w1 = 1)\n')
    gan = t.sort_values('p_1_1', ascending=False).iloc[0]
    # Con la ganadora y una candidata c con menos caída, empatan cuando w2 = ln(V_gan / V_c) / (caída_gan - caída_c).
    otras = t[(t['caida_m'] < gan['caida_m']) & (t['valor_m'] < gan['valor_m'])].copy()
    otras['w2_empate'] = np.log(gan['valor_m'] / otras['valor_m']) / (gan['caida_m'] - otras['caida_m'])
    print(f'Ganadora: {describir(gan)} ({gan["valor_m"]:,.0f} USD, {gan["caida_m"] * 100:.1f} %).\n')
    print('| Candidata con menos caída | valor final | peor caída | w2 con el que empata |\n|---|---|---|---|')
    for _, f in otras.sort_values('w2_empate').head(5).iterrows():
        print(f'| {describir(f)} | {f["valor_m"]:,.0f} USD | {f["caida_m"] * 100:.1f} % | {f["w2_empate"]:.1f} |')
    print('\n## Qué tan cerca están las dos primeras (v2, w1 = w2 = 1)\n')
    top = t.sort_values('p_1_1', ascending=False).head(3)
    for _, f in top.iterrows():
        print(f'- {describir(f)}: puntaje {f["p_1_1"]:.3f}, error estándar {f["ee"]:.3f}')


if __name__ == '__main__':
    main()
