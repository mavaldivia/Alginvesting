"""
X5V4_control.py

Control de calidad de una recolección de X5 v4 (`[X5V4-A7]`): estructura de los lotes, filas rotas, repetidos y rangos
cubiertos. Solo lee `resources/x5/v4/{ACTIVO}_s{SEMILLA}/` y las velas H1 (para los límites de `t` y `t2`); se puede correr
con la recolección en marcha (los lotes se escriben de forma atómica).

    python scripts/X5V4_control.py --activo BTCUSD --semilla 0 --n 25000

Cada control imprime OK, AVISO (a mirar, no corta) o FALLA (dato roto o sampleo fuera de lo declarado; sale con código 1).
Los rangos, `T` y las configuraciones por iteración se leen del `manifiesto.json` de la corrida, no de `X5_sampleo_config`.
"""

import argparse
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

import config as gc

TABLAS = ('iteraciones', 'configs', 'soportes')
_LOTE = re.compile(r'lote_(\d+)_(\d+)\.parquet$')
Z_MAX = 4.0  # una cobertura se avisa si algún tramo se aparta más de 4 desviaciones de lo esperado al azar


def miles(n: int) -> str:
    return f'{n:,}'.replace(',', '.')


def _ok(h: list, nombre: str, malas: int, detalle: str = ''):
    h.append(('OK', nombre) if malas == 0 else ('FALLA', f'{nombre}: {miles(int(malas))} {detalle}'.strip()))


# ─── Estructura: lotes, ids y configuraciones por iteración ────────────────────

def control_lotes(carpeta: Path, n_esperado: int | None) -> list:
    h = []
    lotes = {t: sorted((int(m[1]), int(m[2])) for p in (carpeta / t).glob('lote_*.parquet') if (m := _LOTE.search(p.name)))
             for t in TABLAS}
    iguales = all(lotes[t] == lotes['configs'] for t in TABLAS)
    _ok(h, 'lotes iguales en las tres tablas', 0 if iguales else 1, '(una tabla tiene lotes que otra no)')
    huecos = sum(a[1] != b[0] for a, b in zip(lotes['configs'], lotes['configs'][1:])) + (
        lotes['configs'][0][0] != 0 if lotes['configs'] else 1)
    _ok(h, 'lotes contiguos desde 0', huecos, 'huecos o solapes entre lotes')
    total = lotes['configs'][-1][1] if lotes['configs'] else 0
    if n_esperado is not None:
        _ok(h, f'iteraciones = {miles(n_esperado)}', total != n_esperado, f'(hay {miles(total)})')
    temporales = [p.name for t in TABLAS for p in (carpeta / t).glob('.lote_*')]
    _ok(h, 'sin archivos temporales', len(temporales), '(escritura interrumpida)')
    return h


def control_ids(it: pd.DataFrame, c: pd.DataFrame, manifiesto: dict) -> list:
    h = []
    k = manifiesto['sampleo_config']['K_CONFIGS']
    _ok(h, 'ids de iteraciones únicos', it['id'].duplicated().sum(), 'repetidos')
    _ok(h, 'ids = 0 .. n-1', int(not np.array_equal(np.sort(it['id'].to_numpy()), np.arange(len(it)))), '(hay saltos)')
    _ok(h, f'{k} configuraciones por iteración (0 .. {k - 1})',
        (c.groupby('id')['config'].apply(lambda x: sorted(x) != list(range(k)))).sum(), 'iteraciones distintas')
    _ok(h, 'toda configuración tiene su iteración', (~c['id'].isin(it['id'])).sum(), 'filas sin iteración')
    _ok(h, 'activo y semilla = manifiesto',
        ((it['activo'] != manifiesto['activo']) | (it['semilla'] != manifiesto['semilla'])).sum(), 'filas')
    versiones = it['version'].value_counts()
    h.append(('OK' if len(versiones) == 1 else 'AVISO', 'versión del código: ' + ', '.join(
        f'{v} ({miles(n)})' for v, n in versiones.items())))
    return h


# ─── Filas rotas ───────────────────────────────────────────────────────────────

def control_iteraciones(it: pd.DataFrame, manifiesto: dict) -> list:
    h = []
    m = manifiesto['sampleo_config']
    _ok(h, 'T_dias = manifiesto', (it['T_dias'] != m['T_DIAS']).sum(), 'iteraciones')
    _ok(h, 'precio_t y factor positivos y finitos',
        (~np.isfinite(it[['precio_t', 'factor']]).all(axis=1) | (it['precio_t'] <= 0) | (it['factor'] <= 0)).sum(), 'filas')
    _ok(h, 'largo de η_t = n', (it['soportes'].map(len) != it['n']).sum(), 'iteraciones')
    _ok(h, 'η_t ordenado, finito y sin repetidos',
        it['soportes'].map(lambda s: not (np.isfinite(s).all() and (np.diff(s) > 0).all())).sum(), 'iteraciones')
    return h


def control_configs(it: pd.DataFrame, c: pd.DataFrame, manifiesto: dict) -> list:
    h = []
    capital = manifiesto['sampleo_config']['CAPITAL']
    numericas = [x for x in c.columns if x not in ('tope', 'ts_quemado', 'curva_valor', 'tope_activado')]
    _ok(h, 'configs: sin valores vacíos ni infinitos', (~np.isfinite(c[numericas].astype(float)).all(axis=1)).sum(), 'filas')

    dias = c['id'].map(it.set_index('id')['T_dias'])
    largo = c['curva_valor'].map(len)
    _ok(h, 'curva_valor: un valor por día', (largo != dias).sum(), 'configuraciones')
    curva = np.stack(c['curva_valor'].to_numpy()) if (largo == largo.iloc[0]).all() else None
    if curva is None:
        h.append(('FALLA', 'curva_valor de largos distintos: se omiten los controles que la usan'))
    else:
        _ok(h, 'curva_valor: sin valores vacíos ni infinitos', (~np.isfinite(curva).all(axis=1)).sum(), 'configuraciones')
        _ok(h, 'curva_valor termina en capital + resultado', (np.abs(curva[:, -1] - capital - c['resultado_usd']) > 1e-6).sum(),
            'configuraciones')
        _ok(h, 'valor_min_usd <= mínimo de la curva diaria', (curva.min(axis=1) < c['valor_min_usd'] - 1e-6).sum(),
            'configuraciones')
    _ok(h, 'resultado = cerrado + abierto', (np.abs(c['resultado_usd'] - c['cerrado_usd'] - c['abierto_usd']) > 1e-6).sum(),
        'configuraciones')
    negativas = (c['caida_max_usd'] < 0) | (c['max_oa'] < 0) | (c['n_compras'] < 0)
    _ok(h, 'caída máxima, max_oa y compras no negativas', negativas.sum(), 'configuraciones')
    _ok(h, 'cierres <= compras', (c['n_cierres'] > c['n_compras']).sum(), 'configuraciones')
    _ok(h, 'tope activado solo en configuraciones con tope', (c['tope_activado'] & c['tope'].isna()).sum(), 'configuraciones')
    t2 = c['id'].map(it.set_index('id')['t2'])
    fuera = c['ts_quemado'].notna() & ((c['ts_quemado'] < t2) | (c['ts_quemado'] > t2 + pd.to_timedelta(dias, unit='D')))
    _ok(h, 'ts_quemado dentro de [t2, t2 + T]', fuera.sum(), 'configuraciones')
    sin_m1 = int((c['velas_sin_m1'] > 0).sum())
    h.append(('OK' if sin_m1 == 0 else 'AVISO', f'configuraciones con velas sin minutos: {miles(sin_m1)}'))
    return h


def control_soportes(carpeta: Path, it: pd.DataFrame, c: pd.DataFrame) -> list:
    """Cuadra la tabla `soportes` con `configs` e `iteraciones`. Un soporte se identifica por su precio a 2 decimales
    (`reglas_ordenes.normalizar_soportes`): dos sorteados en el mismo centavo son uno solo y la tabla tiene una fila menos."""
    h = []
    so = pd.read_parquet(carpeta / 'soportes', columns=['id', 'config', 'soporte', 'distancia_t', 'compras', 'cerrado_usd',
                                                         'abierto_usd'])
    g = so.groupby(['id', 'config']).agg(filas=('soporte', 'size'), compras=('compras', 'sum'), cerrado=('cerrado_usd', 'sum'),
                                          abierto=('abierto_usd', 'sum'))
    m = c.set_index(['id', 'config']).join(g)
    ref = it.set_index('id')
    unicos_it = ref['soportes'].map(lambda s: len(np.unique(np.round(s, 2))))
    unicos = m.index.get_level_values('id').map(unicos_it)
    _ok(h, 'toda configuración tiene filas en soportes', m['filas'].isna().sum(), 'configuraciones sin filas')
    _ok(h, 'filas de soportes = soportes únicos a 2 decimales de η_t', (m['filas'] != unicos).sum(), 'configuraciones')
    repetidos = int((ref['n'] != unicos_it).sum())
    h.append(('OK' if repetidos == 0 else 'AVISO',
              f'iteraciones con dos soportes en el mismo centavo (una fila menos): {repetidos}'))
    _ok(h, 'compras por soporte suman n_compras', (m['compras'] != m['n_compras']).sum(), 'configuraciones')
    _ok(h, 'cerrado por soporte suma cerrado_usd', (np.abs(m['cerrado'] - m['cerrado_usd']) > 1e-6).sum(), 'configuraciones')
    _ok(h, 'abierto por soporte suma abierto_usd', (np.abs(m['abierto'] - m['abierto_usd']) > 1e-6).sum(), 'configuraciones')
    precio_t = so['id'].map(ref['precio_t'])
    dist = so['soporte'] / precio_t - 1
    _ok(h, 'distancia_t = soporte / precio_t − 1', (np.abs(so['distancia_t'] - dist) > 1e-9).sum(), 'filas')
    return h


# ─── Repetidos ─────────────────────────────────────────────────────────────────

def control_repetidos(it: pd.DataFrame, c: pd.DataFrame) -> list:
    h = []
    _ok(h, 'sin iteraciones con el mismo (t, t2, n)', it.duplicated(['t', 't2', 'n']).sum(), 'repetidas')
    misma_malla = it['soportes'].map(lambda s: hash(tuple(s))).duplicated()
    _ok(h, 'sin iteraciones con los mismos soportes', misma_malla.sum(), 'repetidas')
    _ok(h, 'sin configuraciones con los mismos parámetros', c.duplicated(['a', 'factor_b', 'perdida_max']).sum(), 'repetidas')
    return h


# ─── Rangos cubiertos ──────────────────────────────────────────────────────────

def _cobertura(nombre: str, tramo: np.ndarray, p: np.ndarray) -> tuple:
    """Compara cuántos valores cayeron en cada tramo con lo esperado (`p`, suma 1); FALLA si queda uno vacío con
    probabilidad esperada de al menos 5 valores, AVISO si alguno se aparta más de `Z_MAX` desviaciones."""
    m = len(tramo)
    cuenta = np.bincount(tramo, minlength=len(p))
    esperado = m * p
    z = (cuenta - esperado) / np.sqrt(np.maximum(esperado * (1 - p), 1e-12))
    vacio = ((cuenta == 0) & (esperado >= 5)).any()
    nivel = 'FALLA' if vacio else 'AVISO' if (np.abs(z) > Z_MAX).any() else 'OK'
    peor = int(np.abs(z).argmax())
    return nivel, (f'cobertura de {nombre}: {len(p)} tramos, peor tramo {peor} con z = {z[peor]:+.1f} '
                   f'({cuenta[peor]} vs {esperado[peor]:.0f})')


def _en_rango(h: list, nombre: str, v: pd.Series, lo: float, hi: float):
    _ok(h, f'{nombre} dentro de [{lo:g}, {hi:g}]', ((v < lo) | (v > hi) | v.isna()).sum(), 'valores fuera')
    h.append(_cobertura(nombre, np.minimum(((v.fillna(lo) - lo) / (hi - lo) * 10).astype(int), 9).to_numpy(), np.full(10, 0.1)))


def control_rangos(it: pd.DataFrame, c: pd.DataFrame, manifiesto: dict, velas: pd.DataFrame | None) -> list:
    h = []
    m = manifiesto['sampleo_config']
    _en_rango(h, 'a', c['a'], *m['A_RANGO'])
    _en_rango(h, 'factor_b', c['factor_b'], *m['FACTOR_B_RANGO'])
    _en_rango(h, 'perdida_max', c['perdida_max'], *m['PERDIDA_MAX_RANGO'])
    con_tope = c['tope'].dropna()
    _en_rango(h, 'tope', con_tope, *m['TOPE_RANGO'])

    p, k = m['P_SIN_TOPE'], len(c)
    z = (c['tope'].isna().sum() - k * p) / np.sqrt(k * p * (1 - p))
    h.append(('OK' if abs(z) <= Z_MAX else 'AVISO', f'configuraciones sin tope: {100 * c["tope"].isna().mean():.1f} % '
                                                    f'(esperado {100 * p:.1f} %, z = {z:+.1f})'))

    lo, hi = m['N_RANGO']
    _ok(h, f'n dentro de [{lo}, {hi}]', ((it['n'] < lo) | (it['n'] > hi)).sum(), 'iteraciones')
    enteros = np.arange(lo, hi + 1)
    tramo_n = lambda x: (x - lo) * 10 // (hi - lo + 1)  # noqa: E731
    p_n = np.bincount(tramo_n(enteros), minlength=10) / len(enteros)
    h.append(_cobertura('n', tramo_n(it['n'].to_numpy()), p_n))
    faltan = len(enteros) - it['n'].nunique()
    h.append(('OK' if faltan == 0 else 'AVISO', f'valores de n que no salieron ninguna vez: {faltan}'))

    if velas is None:
        h.append(('AVISO', 'sin velas: no se controlan los límites de t y t2'))
        return h
    idx = velas.index
    primera = idx.searchsorted(idx[0] + pd.DateOffset(months=m['MESES_PREVIOS']))
    ultima_t2 = idx.searchsorted(idx[-1] - pd.Timedelta(days=m['T_DIAS']), side='right') - 1
    for nombre, valores, i0, i1 in (('t', it['t'], primera, len(idx) - 1), ('t2', it['t2'], primera, ultima_t2)):
        _ok(h, f'{nombre} dentro de [{idx[i0]:%Y-%m-%d %H:%M}, {idx[i1]:%Y-%m-%d %H:%M}]',
            ((valores < idx[i0]) | (valores > idx[i1]) | ~valores.isin(idx)).sum(), 'fechas fuera o que no son velas')
        por_trimestre = pd.Series(idx[i0:i1 + 1].to_period('Q')).value_counts().sort_index()
        posicion = valores.dt.to_period('Q').map({q: i for i, q in enumerate(por_trimestre.index)}).fillna(0).astype(int)
        h.append(_cobertura(f'{nombre} por trimestre', posicion.to_numpy(), (por_trimestre / por_trimestre.sum()).to_numpy()))
    return h


# ─── Corrida completa ──────────────────────────────────────────────────────────

def controlar(carpeta: Path, n_esperado: int | None = None, velas: pd.DataFrame | None = None) -> list:
    """Todos los controles de una carpeta de corrida; lista de (nivel, texto) con nivel OK, AVISO o FALLA."""
    manifiesto = json.loads((carpeta / 'manifiesto.json').read_text())
    h = control_lotes(carpeta, n_esperado)
    it = pd.read_parquet(carpeta / 'iteraciones')
    c = pd.read_parquet(carpeta / 'configs')
    h += control_ids(it, c, manifiesto)
    if it['id'].duplicated().any() or not c['id'].isin(it['id']).all():
        return h + [('FALLA', 'ids rotos: se omiten los demás controles, que cruzan las tablas por id')]
    for control in (lambda: control_iteraciones(it, manifiesto), lambda: control_configs(it, c, manifiesto),
                    lambda: control_soportes(carpeta, it, c), lambda: control_repetidos(it, c),
                    lambda: control_rangos(it, c, manifiesto, velas)):
        h += control()
    return h


def main():
    ap = argparse.ArgumentParser(description='Control de calidad de una recolección de X5 v4.')
    ap.add_argument('--activo', default='BTCUSD')
    ap.add_argument('--semilla', type=int, default=0)
    ap.add_argument('--n', type=int, default=None, help='iteraciones esperadas; sin esto no se verifica el total')
    ap.add_argument('--sin_velas', action='store_true', help='no cargar las velas (omite los límites de t y t2)')
    ap.add_argument('--destino', type=Path, default=gc.CARPETA_X5_V4)
    a = ap.parse_args()

    carpeta = Path(a.destino) / f'{a.activo}_s{a.semilla}'
    velas = None
    if not a.sin_velas:
        import X4_v4_recolector as r  # carga X4: solo para leer las mismas velas H1 que usó el sampleo
        velas = r.cargar_datos(a.activo)[0]
    resultado = controlar(carpeta, a.n, velas)
    for nivel, texto in resultado:
        print(f'{nivel:<6} {texto}')
    niveles = [n for n, _ in resultado]
    print(f'\n{niveles.count("OK")} OK, {niveles.count("AVISO")} avisos, {niveles.count("FALLA")} fallas')
    raise SystemExit(1 if 'FALLA' in niveles else 0)


if __name__ == '__main__':
    main()
