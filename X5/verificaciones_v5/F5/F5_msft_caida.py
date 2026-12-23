"""[X5V5-F5] De dónde sale la peor caída de H000 en MSFT (63,9 %) y por qué H002 cae menos (34,9 %).

Todo sale de lo guardado de la corrida (`curva.parquet` y `eventos.parquet`, solo aprendizaje) y de las velas; no corre
ninguna simulación. Responde: en qué tramo está la caída, qué días la producen, qué OA estaban abiertas en el fondo y si
el salto en la apertura (la definición de `F3_salto_apertura.py`) pesa en esas OA.

Uso: python X5/verificaciones_v5/F5/F5_msft_caida.py
"""
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / 'scripts'))
import config as gc  # noqa: E402
import X5V5_activos as activos  # noqa: E402

ACTIVO = 'MSFT'


def cargar(h: str) -> tuple:
    base = RAIZ / 'resources' / 'x5' / 'v5' / ACTIVO / h
    corte = pd.Timestamp(activos.ficha_de(ACTIVO).reservado_desde)
    c = pd.read_parquet(base / 'curva.parquet').set_index('ts')
    e = pd.read_parquet(base / 'eventos.parquet')
    return c[c.index < corte], e[e['ts'] < corte]


def episodio(c: pd.DataFrame) -> tuple:
    pico_corrido = c['valor'].cummax()
    caida = (pico_corrido - c['valor']) / pico_corrido
    fondo = caida.idxmax()
    pico = c.loc[:fondo, 'valor'].idxmax()
    return pico, fondo, float(caida.max())


def oa_abiertas(e: pd.DataFrame, t: pd.Timestamp) -> pd.DataFrame:
    compras = e[e['evento'] == 'compra'].set_index('operacion')
    compras['cierre'] = e[e['evento'] != 'compra'].groupby('operacion')['ts'].min()
    return compras[(compras['ts'] <= t) & (compras['cierre'].isna() | (compras['cierre'] > t))]


def salto_en_apertura(compras: pd.DataFrame) -> pd.Series:
    """Misma definición que `F3_salto_apertura.py`: el soporte estaba en o sobre la apertura de la vela donde se llenó."""
    m1 = pd.read_parquet(gc.CARPETA_DATA_MINUTO / f'{ACTIVO}.parquet', columns=['DateTime', 'Open']).set_index('DateTime')['Open']
    h1 = pd.read_parquet(gc.CARPETA_DATA / f'{ACTIVO}.parquet', columns=['DateTime', 'Open']).set_index('DateTime')['Open']
    apertura = compras['ts'].map(m1).fillna(compras['ts'].map(h1))
    return compras['soporte'] >= apertura - 1e-9, (compras['precio'] - apertura).clip(lower=0)


def main() -> None:
    c0, e0 = cargar('H000')
    c2, e2 = cargar('H002')
    pico, fondo, caida = episodio(c0)
    p2, f2, caida2 = episodio(c2)
    pa, fa = c0.loc[pico], c0.loc[fondo]
    print(f'H000: peor caída {caida:.1%}, pico {pico} ({pa.valor:,.0f} USD, precio {pa.precio:.1f}), fondo {fondo} '
          f'({fa.valor:,.0f} USD, precio {fa.precio:.1f}, {fa.precio / pa.precio - 1:+.1%})')
    print(f'  en el fondo: {int(fa.n_oa)} OA abiertas, flotante {fa.flotante:,.0f} USD, saldo {fa.saldo:,.0f} USD, '
          f'exposición {fa.exposicion_usd:,.0f} USD; en el pico el tope de OA era 0,85 x {pa.valor:,.0f} / 200 = '
          f'{0.85 * pa.valor / 200:.1f}')
    print(f'H002: peor caída {caida2:.1%}, pico {p2} ({c2.loc[p2].valor:,.0f} USD), fondo {f2} ({c2.loc[f2].valor:,.0f} USD, '
          f'precio {c2.loc[f2].precio:.1f}, {int(c2.loc[f2].n_oa)} OA)')
    print(f'H002 en las mismas fechas que la caída de H000: valor {c2.loc[pico].valor:,.0f} -> {c2.loc[fondo].valor:,.0f} USD '
          f'({c2.loc[fondo].valor / c2.loc[pico].valor - 1:+.1%}), OA {int(c2.loc[pico].n_oa)} -> {int(c2.loc[fondo].n_oa)}, '
          f'flotante en el fondo {c2.loc[fondo].flotante:,.0f} USD')

    tramo = c0.loc[pico:fondo]
    dias = tramo['valor'].resample('D').last().dropna().diff().dropna()
    precio = tramo['precio'].resample('D').last().dropna().pct_change().dropna()
    peores = dias.sort_values().head(5)
    print(f'\nLos 5 peores días del tramo (cambio del valor de la cuenta; juntos {peores.sum():,.0f} USD de los '
          f'{fa.valor - pa.valor:,.0f} del tramo):')
    for d, v in peores.items():
        print(f'  {d.date()}: {v:,.0f} USD (precio {precio.get(d, float("nan")):+.1%})')

    ab = oa_abiertas(e0, fondo)
    ab = ab.assign(salto=salto_en_apertura(ab)[0], sobre=salto_en_apertura(ab)[1])
    unidades = float(gc.UNITS[ACTIVO]) * float(gc.MIN_LOTAJES[ACTIVO])
    print(f'\nOA abiertas en el fondo de H000: {len(ab)}, compradas del {ab.ts.min().date()} al {ab.ts.max().date()}')
    print(f'  precio medio de compra {ab.precio.mean():.1f} contra {fa.precio:.1f} en el fondo '
          f'({(fa.precio - ab.precio).mean():+.1f} USD por acción, {len(ab)} acciones en total)')
    print('  compras por mes:', ab.ts.dt.to_period('M').value_counts().sort_index().to_dict())
    print(f'  pérdida máxima por OA: 200 USD; la peor de las abiertas va en {(fa.precio - ab.precio).min():+.1f} USD, '
          'así que ninguna la alcanza y el corte no actúa (cierres por pérdida máxima en todo H000: '
          f'{int((e0.motivo == "perdida_max").sum())})')
    print(f'  compradas en un salto en la apertura: {int(ab.salto.sum())} de {len(ab)}; sobreprecio de esas OA: '
          f'{ab.sobre[ab.salto].sum() * unidades:,.1f} USD de los {fa.flotante:,.0f} USD de flotante')

    compras = e0[e0.evento == 'compra'].set_index('operacion')
    salto, sobre = salto_en_apertura(compras)
    print(f'\nSalto en la apertura en todo H000: {salto.mean():.1%} de las {len(compras)} compras, sobreprecio total '
          f'{sobre[salto].sum() * unidades:,.0f} USD contra un resultado de {c0.valor.iloc[-1] - 3000:,.0f} USD en el aprendizaje')
    cuenta_chica = 0.85 * 3000 / 200
    print(f'Si la cuenta no hubiera crecido (3.000 USD), el tope de OA habría sido {cuenta_chica:.1f}: con la misma pérdida por '
          f'OA, el flotante del fondo sería {cuenta_chica * (fa.precio - ab.precio).mean():,.0f} USD en vez de {fa.flotante:,.0f}')


if __name__ == '__main__':
    main()
