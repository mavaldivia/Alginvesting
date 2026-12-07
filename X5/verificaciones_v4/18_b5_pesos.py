"""[X5V4-B5] ¿Sirve dar más peso a los futuros de meses parecidos a hoy? (BTCUSD, `resources/x5/v4/BTCUSD_s0/`).

Idea: cada iteración es un futuro (`t2`) con su estado de partida (`s2_*`). Hoy, en producción, el estado es `s_t`. Para elegir la
celda (pérdida máxima × tope) se promedia el resultado de todos los futuros; B5 pesa más los futuros cuyo `s2` se parece al estado
de hoy. Con pesos parejos sale la mejor celda fija (la de P1 y C2); con pesos por parecido, la elección puede cambiar según el día.
  - parecido: distancia entre estados en percentiles de la muestra de entrenamiento (RMS entre variables, 0 a 1);
  - pesos "suaves": exp(-d² / 2h²); pesos "cercanos": 1 para el 20 % de futuros más parecidos, 0 para el resto;
  - criterio: J = 0,5·media + 0,5·CVaR 10 % ponderados, igual que P1 (celdas y J de `13_politica_tabulada.py`);
  - celdas con tamaño efectivo (Σw)²/Σw² menor a 300 no se consideran.
Prueba: la misma de P1. Cada semestre de `t2` se prueba con el resto de los datos, purgando H días a cada lado. Δ = J(pesos) − J(fija).
El placebo reparte los estados al azar entre iteraciones: el Δ que aparece sin señal.

    caffeinate -i python X5/verificaciones_v4/18_b5_pesos.py
"""
import importlib.util
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / 'scripts'))
import X5V4_estado as est  # noqa: E402

SALIDA = RAIZ / 'resources' / 'x5' / 'v4_b5'
MIN_N, LAMBDA, ALFA = 300, 0.5, 0.10
HORIZONTES = {90: 'res_90', 365: 'res'}
VARIABLES = {'vol': ['vol_56d'], 'cinco': list(est.ESTADO_BASE)}
KERNELS = {'vol': [('suave', 0.10), ('suave', 0.25), ('cercanos', 0.20)],
           'cinco': [('suave', 0.20), ('suave', 0.40), ('cercanos', 0.20)]}
PLACEBOS = {('vol', 'suave', 0.10): 3, ('cinco', 'suave', 0.20): 3}
LOTE = 800
pd.set_option('display.width', 200)


def cargar_p1():
    spec = importlib.util.spec_from_file_location('p1', RAIZ / 'X5' / 'verificaciones_v4' / '13_politica_tabulada.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


P1 = cargar_p1()


def a_percentil(ref: np.ndarray, x: np.ndarray) -> np.ndarray:
    out = np.empty(x.shape, dtype=np.float32)
    for j in range(x.shape[1]):
        r = np.sort(ref[:, j])
        out[:, j] = np.searchsorted(r, x[:, j], side='right') / len(r)
    return out


def distancias2(q: np.ndarray, t: np.ndarray) -> np.ndarray:
    """Distancia al cuadrado promedio por variable, de cada estado q a cada estado t."""
    d2 = (q * q).sum(1)[:, None] + (t * t).sum(1)[None, :] - 2 * q @ t.T
    return np.maximum(d2, 0) / q.shape[1]


def pesos(q: np.ndarray, t: np.ndarray, kernel: str, h: float) -> np.ndarray:
    d2 = distancias2(q, t)
    if kernel == 'suave':
        return np.exp(-d2 / (2 * h * h)).astype(np.float32)
    corte = np.partition(d2, int(h * d2.shape[1]), axis=1)[:, int(h * d2.shape[1])][:, None]
    return (d2 <= corte).astype(np.float32)


def j_por_celda(w: np.ndarray, celdas: list[dict]) -> tuple[np.ndarray, np.ndarray]:
    """J ponderado y tamaño efectivo por (estado, celda); -inf si el tamaño efectivo no alcanza."""
    j = np.full((w.shape[0], len(celdas)), -np.inf)
    neff = np.zeros_like(j)
    for k, cd in enumerate(celdas):
        wc = w[:, cd['pos']]
        s1 = wc.sum(1, dtype=np.float64)
        s2 = np.einsum('ij,ij->i', wc, wc, dtype=np.float64)
        neff[:, k] = s1 * s1 / np.maximum(s2, 1e-12)
        media = wc @ cd['x'] / s1
        cola = np.cumsum(wc, axis=1, dtype=np.float64) <= ALFA * s1[:, None]
        wcola = wc * cola
        cvar = wcola @ cd['x'] / np.maximum(wcola.sum(1), 1e-12)
        j[:, k] = np.where(neff[:, k] >= MIN_N, (1 - LAMBDA) * media + LAMBDA * cvar, -np.inf)
    return j, neff


def celdas_de(c: pd.DataFrame, filas: np.ndarray, local: np.ndarray, nombres: list[str], col: str) -> list[dict]:
    celdas = []
    for nombre in nombres:
        r = filas[(c['celda'].to_numpy()[filas] == nombre)]
        x = c[col].to_numpy()[r]
        orden = np.argsort(x)
        celdas.append({'pos': local[c['pos_id'].to_numpy()[r]][orden], 'x': x[orden]})
    return celdas


def delta_pesos(c: pd.DataFrame, col: str, h_dias: int, estados: np.ndarray, kernel: str, h: float) -> pd.DataFrame:
    """Una fila por semestre de prueba. `estados`: estado (n_ids × variables) alineado a `c['pos_id']`."""
    nombres = sorted(c['celda'].unique())
    pos_id = c['pos_id'].to_numpy()
    filas = []
    paso = pd.Timedelta(days=h_dias)
    for b in sorted(c['bloque'].unique()):
        prueba = (c['bloque'] == b).to_numpy()
        ini, fin = c.loc[prueba, 't2'].min(), c.loc[prueba, 't2'].max()
        entrena = ((c['t2'] <= ini - paso) | (c['t2'] >= fin + paso)).to_numpy()
        if entrena.sum() < 20_000:
            continue
        ids_e, ids_p = np.unique(pos_id[entrena]), np.unique(pos_id[prueba])
        local_e = np.full(len(estados), -1)
        local_e[ids_e] = np.arange(len(ids_e))
        local_p = np.full(len(estados), -1)
        local_p[ids_p] = np.arange(len(ids_p))
        te = a_percentil(estados[ids_e], estados[ids_e])
        tp = a_percentil(estados[ids_e], estados[ids_p])
        celdas = celdas_de(c, np.flatnonzero(entrena), local_e, nombres, col)
        fija = P1.mejor_celda(c[entrena], col)
        k_fija = nombres.index(fija)
        elegida = np.empty(len(ids_p), dtype=int)
        neff_medio = []
        for i in range(0, len(ids_p), LOTE):
            j, neff = j_por_celda(pesos(tp[i:i + LOTE], te, kernel, h), celdas)
            mejor = j.argmax(1)
            elegida[i:i + LOTE] = np.where(np.isfinite(j.max(1)), mejor, k_fija)
            neff_medio.append(neff[np.arange(len(mejor)), mejor])
        p = c[prueba]
        nombre_elegido = np.array(nombres)[elegida[local_p[pos_id[prueba]]]]
        usa = p['celda'].to_numpy() == nombre_elegido
        en_fija = p['celda'].to_numpy() == fija
        if usa.sum() < MIN_N or en_fija.sum() < MIN_N:
            continue
        x_pol, x_fija = p.loc[usa, col].to_numpy(), p.loc[en_fija, col].to_numpy()
        filas.append({'bloque': f'{b // 2}S{1 + b % 2}', 'n_entrena': int(entrena.sum()),
                      'J_pesos': P1.puntaje(x_pol), 'J_fija': P1.puntaje(x_fija),
                      'delta': P1.puntaje(x_pol) - P1.puntaje(x_fija),
                      'delta_media': x_pol.mean() - x_fija.mean(),
                      'cambia': float((elegida != k_fija).mean()), 'neff': float(np.concatenate(neff_medio).mean()),
                      'fija': fija})
    return pd.DataFrame(filas)


def ejemplo_real(c: pd.DataFrame, estados: np.ndarray, col: str):
    """Dos días de hoy con datos reales (todo el período, sin purga): cómo cambia el reparto de pesos y el ranking de celdas."""
    nombres = sorted(c['celda'].unique())
    pos_id = c['pos_id'].to_numpy()
    local = np.arange(len(estados))
    celdas = celdas_de(c, np.arange(len(c)), local, nombres, col)
    vol = estados[:, 0]
    t = a_percentil(estados, estados)
    anio = c.drop_duplicates('id').sort_values('id')['t2'].dt.year.to_numpy()
    print(f'\n===== Ejemplo con datos reales (vol_56d, h = 0,10, horizonte de {col}) =====')
    parejo, _ = j_por_celda(np.ones((1, len(estados)), dtype=np.float32), celdas)
    print('Con pesos parejos (la fija): ' + ', '.join(f'{nombres[k]} J {parejo[0, k]:,.0f}' for k in np.argsort(-parejo[0])[:3]))
    for pct in (0.10, 0.90):
        q = a_percentil(estados, np.array([[np.quantile(vol, pct)]]))
        w = pesos(q, t, 'suave', 0.10)
        j, neff = j_por_celda(w, celdas)
        top = np.argsort(-j[0])[:3]
        por_anio = pd.Series(w[0]).groupby(anio).sum()
        print(f'\nHoy con vol_56d en el percentil {int(pct * 100)} ({np.quantile(vol, pct):.4f} diaria):')
        print(f'  vol_56d media de los futuros: parejo {vol.mean():.4f}; con pesos {(w[0] * vol).sum() / w[0].sum():.4f}')
        print('  peso por año de los futuros: ' + ', '.join(f'{a}: {v / por_anio.sum():.0%}' for a, v in por_anio.items()))
        print('  mejores celdas: ' + ', '.join(f'{nombres[k]} J {j[0, k]:,.0f}' for k in top))


def main():
    c = P1.cargar().sort_values('id').reset_index(drop=True)
    ids = np.sort(c['id'].unique())
    c['pos_id'] = np.searchsorted(ids, c['id'].to_numpy())
    por_id = c.drop_duplicates('id').sort_values('id')
    todas = {v: por_id[f's2_{v}'].to_numpy(dtype=np.float32) for v in est.ESTADO_BASE}
    print(f'{len(c):,} configuraciones, {len(ids):,} iteraciones, {c["celda"].nunique()} celdas')
    SALIDA.mkdir(parents=True, exist_ok=True)
    ejemplo_real(c, todas['vol_56d'][:, None], 'res')

    resumen, detalle = [], []
    rng = np.random.default_rng(0)
    for h_dias, col in HORIZONTES.items():
        print(f'\n===== Horizonte {h_dias} días =====')
        for nombre_v, vars_ in VARIABLES.items():
            estados = np.stack([todas[v] for v in vars_], axis=1)
            for kernel, h in KERNELS[nombre_v]:
                t0 = time.time()
                d = delta_pesos(c, col, h_dias, estados, kernel, h)
                if d.empty:
                    print(f'{nombre_v} {kernel} {h}: sin semestres con entrenamiento suficiente')
                    continue
                d.insert(0, 'caso', f'H{h_dias} {nombre_v} {kernel} {h}')
                detalle.append(d)
                fila = {'H': h_dias, 'variables': nombre_v, 'pesos': kernel, 'h': h, 'semestres': len(d),
                        'delta_medio': d['delta'].mean(), 'positivos': int((d['delta'] > 0).sum()),
                        'delta_media_usd': d['delta_media'].mean(), 'cambia_la_eleccion': d['cambia'].mean(),
                        'neff': d['neff'].mean()}
                resumen.append(fila)
                print(f'{nombre_v:6s} {kernel:8s} h={h:<5} Δ medio {fila["delta_medio"]:>7,.1f}  '
                      f'positivos {fila["positivos"]}/{fila["semestres"]}  cambia {fila["cambia_la_eleccion"]:.0%}  '
                      f'neff {fila["neff"]:,.0f}  ({time.time() - t0:.0f} s)', flush=True)
                if (nombre_v, kernel, h) in PLACEBOS:
                    medias = []
                    for _ in range(PLACEBOS[(nombre_v, kernel, h)]):
                        dp = delta_pesos(c, col, h_dias, estados[rng.permutation(len(estados))], kernel, h)
                        medias.append(dp['delta'].mean())
                    resumen.append({'H': h_dias, 'variables': nombre_v, 'pesos': f'placebo {kernel}', 'h': h,
                                    'delta_medio': float(np.mean(medias))})
                    print(f'  placebo ({len(medias)} repeticiones): Δ medio {np.mean(medias):,.1f} ± {np.std(medias):,.1f}', flush=True)
    r = pd.DataFrame(resumen).round(3)
    print('\n' + r.to_string(index=False))
    r.to_csv(SALIDA / 'b5_resumen.csv', index=False)
    pd.concat(detalle).round(3).to_csv(SALIDA / 'b5_por_semestre.csv', index=False)


if __name__ == '__main__':
    main()
