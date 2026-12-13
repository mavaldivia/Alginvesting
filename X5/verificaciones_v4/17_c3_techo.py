"""[X5V4-C3] Techo de lo óptimo (`resources/x5/v4/{ACTIVO}_s{SEMILLA}/`; por defecto BTCUSD_s0): ¿cuánto más se ganaría eligiendo la configuración sabiendo el futuro?

Mismos datos, bloques y medidas que `16_c2_rivales.py` (`[X5V4-C2]`; se importa de ahí). Solo entrenamiento de `[X5V4-B4]`: el examen
final no se abre. El criterio de corte está anotado en `decisiones.md` antes de correr esto.

Cada iteración trae un solo futuro por `t` y 5 configuraciones, no `m` >= 50 escenarios por `t`; por eso el techo se mide de dos formas:
  A. Visión perfecta: de las 5 configuraciones de cada iteración, la de mayor ΔP&L (sin restricción) y la de mayor ΔP&L entre las que
     no casi quemaron. Es un piso del techo (solo mira 5 de las 18 celdas) y no se puede alcanzar. Muestra cuánto varía la mejor `y`.
  B. Conociendo el escenario `h_t`: política del modelo simple con `s_t` + `h_t` + `y` (regresión y árboles sumados), medida igual que la
     Tabla B de `[X5V4-C2]` (celdas elegidas por iteración, resultado con las filas de validación de esa celda, Δ contra la mejor fija con
     intervalo del 90 % remuestreando iteraciones). Si ni conociendo `h_t` se supera a la fija, ninguna red que vea solo el estado lo hará.

Criterio (en `decisiones.md`): se sigue solo si, para los colchones 0,15 y 0,25, la política de B supera a la fija en +150 USD o más, con
el percentil 5 del intervalo sobre 0 y sin más cuentas quemadas ni más P(casi quemar) que la fija.

    caffeinate -i python X5/verificaciones_v4/17_c3_techo.py [--activo ETHUSD] [--semilla 0]
"""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('c2', RAIZ / 'X5' / 'verificaciones_v4' / '16_c2_rivales.py')
c2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c2)

UMBRAL_DELTA = 150.0
pd.set_option('display.width', 220)


def vision_perfecta(df: pd.DataFrame, fija: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Tabla A del techo: resultado, riesgo y Δ contra la fija; y cómo se reparte el ganador."""
    ids = np.sort(df['id'].unique())
    mejor = df.loc[df.groupby('id')['res'].idxmax()].sort_values('id')
    clave = np.where(df['casi'] == 0, df['res'], -1e9 + df['valor_min_usd'])  # sin casi quemar; si todas casi quemaron, la más segura
    seguro = df.loc[pd.Series(clave, index=df.index).groupby(df['id']).idxmax()].sort_values('id')
    rng = np.random.default_rng(0)
    filas = []
    for c in c2.COLCHONES:
        base = c2.sumas_por_iteracion(df, (df['celda'] == df['bloque'].map(fija[c])).to_numpy(), ids)
        for nombre, d in (('al azar (las 5 configuraciones)', df), ('mejor de 5, sin restricción', mejor),
                          ('mejor de 5, sin casi quemar', seguro)):
            e = c2.evaluar_filas(d)
            tupla = (d['res'].groupby(d['id']).sum().reindex(ids).to_numpy(), d.groupby('id').size().reindex(ids).to_numpy(float),
                     d['casi'].groupby(d['id']).sum().reindex(ids).to_numpy())
            filas.append({'colchón (fija)': c, 'política': nombre, 'media': e['media'], 'p_casi': e['p_casi'], 'p_quemar': e['p_quemar'],
                          'cvar10': e['cvar10'], **c2.remuestrear(tupla, base, rng)})
    reparto = []
    for nombre, d in (('sin restricción', mejor), ('sin casi quemar', seguro)):
        r = d['celda'].map(c2.nombre_celda).value_counts(normalize=True).head(5)
        reparto.append(pd.DataFrame({'ganadora': nombre, 'celda': r.index, 'fracción': r.to_numpy()}))
        q = d['res'].quantile([0.1, 0.5, 0.9]).round(0).to_dict()
        print(f'  z* {nombre}: p10 {q[0.1]:.0f}, mediana {q[0.5]:.0f}, p90 {q[0.9]:.0f}; sin tope {d["sin_tope"].mean():.2f}, '
              f'pérdida máxima media {d["perdida_max"].mean():.0f}, tope medio {d["tope"].mean():.2f}')
    return pd.DataFrame(filas), pd.concat(reparto)


def politicas_con_h(df: pd.DataFrame, h_cols=None, verbose: bool = True):
    """Celdas que elige cada modelo conociendo `h_cols` (por omisión todo `h_t`; fuera de muestra) y la fija de cada bloque."""
    h_cols = c2.ESCENARIO if h_cols is None else h_cols
    grid, cols = c2.cuadricula(df), c2.ESTADO + h_cols + c2.CONFIG
    elegidas = {(mo, c): {} for mo in c2.MODELOS for c in c2.COLCHONES}
    fija = {c: {} for c in c2.COLCHONES}
    for b in sorted(df['bloque'].unique()):
        ent, val = (df['bloque'] != b).to_numpy(), (df['bloque'] == b).to_numpy()
        for c in c2.COLCHONES:
            fija[c][b] = c2.mejor_fija(df[ent], c)
        it = df.loc[val].drop_duplicates('id')[['id'] + c2.ESTADO + h_cols].reset_index(drop=True)
        X = np.hstack([np.repeat(it[c2.ESTADO + h_cols].to_numpy(), c2.N_CELDAS, axis=0),
                       np.tile(grid[c2.CONFIG].to_numpy(), (len(it), 1))])
        for mo, fabrica in c2.MODELOS.items():
            p = {o: fabrica().fit(df.loc[ent, cols].to_numpy(), df.loc[ent, o].to_numpy()).predict(X).reshape(len(it), c2.N_CELDAS)
                 for o in ('res', 'casi')}
            for c in c2.COLCHONES:
                elegidas[(mo, c)].update(dict(zip(it['id'], c2.elegir_celdas(p['res'], np.clip(p['casi'], 0, 1), c))))
        if verbose:
            print(f'  pliegue {b + 1}/3 listo', flush=True)
    return elegidas, fija


def que_parte_de_h(df: pd.DataFrame, fija: dict) -> pd.DataFrame:
    """Repite la política de B dejando ver solo una parte de `h_t`: de cuál viene la ganancia."""
    variantes = {'solo h_ret_T (retorno del futuro)': ['h_ret_T'], 'solo h_dd_max_T (caída máxima del futuro)': ['h_dd_max_T'],
                 'solo h_vol_T (volatilidad del futuro)': ['h_vol_T'], 'solo h_eficiencia_T': ['h_eficiencia_T'],
                 'h_vol_T + h_eficiencia_T (sin dirección ni caída)': ['h_vol_T', 'h_eficiencia_T']}
    filas = []
    for nombre, cols in variantes.items():
        elegidas, _ = politicas_con_h(df, cols, verbose=False)
        b, _ = c2.tabla_b(df, elegidas, fija, etiqueta='h', mostrar=False)
        b = b[b['política'] != 'fija'].assign(variante=nombre)
        filas.append(b[['variante', 'colchón', 'política', 'media', 'p_casi', 'p_quemar', 'Δ media', 'Δ p5']])
        print(f'  {nombre} listo', flush=True)
    return pd.concat(filas)


def anticipacion(df: pd.DataFrame) -> pd.DataFrame:
    """Correlación de Spearman entre el estado al partir el futuro (`s2_*`, lo que se sabría hoy en producción) y cada parte de `h_t`."""
    it = df.drop_duplicates('id')
    s2 = [c for c in it.columns if c.startswith('s2_')]
    return it[s2 + c2.ESCENARIO].corr(method='spearman').loc[s2, c2.ESCENARIO]


def veredicto(b: pd.DataFrame) -> bool:
    """Aplica el criterio de `decisiones.md`: la mejor política de cada colchón debe pasar las cuatro condiciones."""
    ok = True
    for c in c2.COLCHONES:
        t = b[b['colchón'] == c].set_index('política')
        pol = t.drop('fija')
        mejor = pol['Δ media'].idxmax()
        r, f = pol.loc[mejor], t.loc['fija']
        conds = {f'Δ media {r["Δ media"]:+.0f} >= +{UMBRAL_DELTA:.0f}': r['Δ media'] >= UMBRAL_DELTA,
                 f'p5 {r["Δ p5"]:+.0f} > 0': r['Δ p5'] > 0,
                 f'p_casi {r["p_casi"]:.3f} <= {f["p_casi"]:.3f} (fija)': r['p_casi'] <= f['p_casi'],
                 f'p_quemar {r["p_quemar"]:.3f} <= {f["p_quemar"]:.3f} (fija)': r['p_quemar'] <= f['p_quemar']}
        print(f'  colchón {c}, mejor política {mejor}: ' + '; '.join(f'{k}: {"sí" if v else "NO"}' for k, v in conds.items()))
        ok &= all(conds.values())
    return ok


def main():
    c2.SALIDA.mkdir(parents=True, exist_ok=True)
    df = c2.cargar()
    print(f'{len(df):,} filas de entrenamiento, {df["id"].nunique():,} iteraciones')
    print('\n== B: política conociendo h_t (entrenando en 2 bloques, eligiendo en el tercero) ==')
    elegidas, fija = politicas_con_h(df)
    b, g = c2.tabla_b(df, elegidas, fija, etiqueta='h')
    print(b.round(3).to_string(index=False))
    b.to_csv(c2.SALIDA / 'c3_techo_con_h.csv', index=False)
    g.to_csv(c2.SALIDA / 'c3_techo_con_h_por_grupo.csv', index=False)
    print('\n== A: visión perfecta (mejor de las 5 configuraciones de cada iteración) ==')
    a, reparto = vision_perfecta(df, fija)
    print(a.round(3).to_string(index=False))
    print(reparto.round(3).to_string(index=False))
    a.to_csv(c2.SALIDA / 'c3_vision_perfecta.csv', index=False)
    reparto.to_csv(c2.SALIDA / 'c3_vision_perfecta_reparto.csv', index=False)
    print('\n== Criterio de corte (`decisiones.md`) ==')
    print('SE SIGUE' if veredicto(b) else 'SE DETIENE Y SE REPLANTEA')
    print('\n== ¿De qué parte de h_t viene la ganancia? (política viendo solo esa parte) ==')
    partes = que_parte_de_h(df, fija)
    print(partes.round(3).to_string(index=False))
    partes.to_csv(c2.SALIDA / 'c3_partes_de_h.csv', index=False)
    print('\n== ¿Se anticipa h_t con el estado al partir el futuro? (Spearman, s2_* contra h_*; ~4 años de mercado) ==')
    corr = anticipacion(df)
    print(corr.round(2).to_string())
    corr.to_csv(c2.SALIDA / 'c3_anticipacion.csv')


if __name__ == '__main__':
    main()
