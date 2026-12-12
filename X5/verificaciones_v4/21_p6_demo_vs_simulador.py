"""[X5V4-P6] ¿El simulador (X4_v4_recolector) opera como la demo de X1 en los mismos días?

Se corre desde la raíz del proyecto, con el entorno revenAI y el zip de la demo (`resources/x1/entrega/`):

    caffeinate -i python X5/verificaciones_v4/21_p6_demo_vs_simulador.py [zip] [activo]

Sin argumentos toma el zip más reciente y BTCUSD. Necesita `Data/` y `Data_minuto/` al día (copiados desde Windows) hasta
la última hora del zip. No escribe en el zip: lee `mt5/deals.csv`, `mt5/estado.json`, `config.json`,
`logs/cambios_{ACTIVO}.jsonl` (los soportes de cada reemplazo), `p5/equity_demo.csv` y las consolas (cuándo X1 estuvo
corriendo y con qué tope de Órdenes Abiertas, OA).

Aproximaciones:
  - El simulador cambia de soportes al inicio de cada hora; la demo los cambia cada unos 15 minutos.
  - Spread 0 y sin deslizamiento en el simulador; en la demo se ve en `precio de compra - soporte`.
  - Si X1 estuvo apagado un rato, el bróker siguió con sus OE y stops, y el simulador sigue operando igual.
  - La hora del servidor del bróker es UTC; los archivos de X1 vienen con la hora del PC (se detecta el desfase).
"""
import json
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, 'scripts')

import numpy as np
import pandas as pd

import config as gc
import reglas_ordenes as reglas
import X4_v4_recolector as r

CARPETA_ZIPS = gc.BASE_DIR / 'resources' / 'x1' / 'entrega'
CARPETA_SALIDA = gc.BASE_DIR / 'resources' / 'x5' / 'p6'
TOL_PRECIO = 100.0  # USD entre el soporte de la demo y el del simulador, para decir que es la misma compra
TOL_HORAS = 2


def leer_zip(ruta: Path, activo: str) -> dict:
    with zipfile.ZipFile(ruta) as z:
        consolas = []
        for info in z.infolist():
            m = re.fullmatch(r'consola/consola_(\d{8}_\d{6})\.log', info.filename)
            if m:
                tope = re.search(r'Tope de OA ([\d.]+)', z.read(info).decode('utf-8', errors='replace'))
                consolas.append((pd.to_datetime(m[1], format='%Y%m%d_%H%M%S'), pd.Timestamp(*info.date_time),
                                 float(tope[1]) if tope else None))
        return {
            'deals': pd.read_csv(z.open('mt5/deals.csv')),
            'estado': json.load(z.open('mt5/estado.json')),
            'config': json.load(z.open('config.json')),
            'cambios': [json.loads(linea) for linea in z.open(f'logs/cambios_{activo}.jsonl')],
            'equity': pd.read_csv(z.open('p5/equity_demo.csv')) if 'p5/equity_demo.csv' in z.namelist() else None,
            'consolas': sorted(consolas),
        }


def desfase_horas(cambios: list) -> int:
    """Horas entre el reloj del PC (`ts`) y el del servidor (`tick_ts_servidor`, UTC)."""
    dif = [r_['tick_ts_servidor'] - pd.Timestamp(r_['ts']).timestamp() for r_ in cambios if r_['mercado_abierto']]
    return int(round(float(np.median(dif)) / 3600))


def preparar(zip_: dict, activo: str) -> dict:
    cfg, d = zip_['config'], zip_['deals'].copy()
    h = pd.Timedelta(hours=desfase_horas(zip_['cambios']))
    d['t'] = pd.to_datetime(d['hora_utc'], utc=True).dt.tz_localize(None)
    consolas = [(a + h, b + h, tope) for a, b, tope in zip_['consolas']]
    capital = zip_['estado']['balance'] - d[['profit', 'swap', 'commission', 'fee']].to_numpy().sum()
    soportes = sorted((pd.to_datetime(c['tick_ts_servidor'], unit='s'), c['lista_N']) for c in zip_['cambios'])
    params = r.Params(activo, cfg['A'][activo], cfg['B'][activo], cfg['PERDIDA_MAX'][activo], consolas[0][2],
                      cfg['LOTAJES'][activo], cfg['MIN_LOTAJES'][activo], gc.UNITS[activo],
                      gc.APALANCAMIENTO[activo], float(capital))
    return {'deals': d, 'consolas': consolas, 'soportes': soportes, 'params': params, 'desfase': h,
            'inicio': consolas[0][0].floor('h'), 'fin': consolas[-1][1].floor('h')}


def tope_en(consolas: list, ts: pd.Timestamp):
    vigente = [tope for ini, _, tope in consolas if ini <= ts]
    return (vigente or [consolas[0][2]])[-1]


def simular(p: dict, velas: pd.DataFrame, minutos) -> dict:
    sim = r.Simulador(p['soportes'][0][1], p['params'], minutos)
    pendientes = list(p['soportes'])
    lista_vigente = None
    for ts, (o, h, l, c) in zip(velas.index, velas[['Open', 'High', 'Low', 'Close']].to_numpy().tolist()):
        while pendientes and pendientes[0][0] <= ts:
            lista_vigente = pendientes.pop(0)[1]
        if lista_vigente is not None:
            sim.soportes = reglas.normalizar_soportes(lista_vigente)
            for s in sim.soportes:
                sim.por_soporte.setdefault(s, {'compras': 0, 'cerrado_usd': 0.0, 'peor_flotante_usd': 0.0})
        sim.p = sim.p._replace(tope=tope_en(p['consolas'], ts))
        sim.vela(ts, o, h, l, c)
    return sim.resultado(velas['Close'].iloc[-1])


def operaciones_demo(d: pd.DataFrame, fin: pd.Timestamp) -> pd.DataFrame:
    abre = d[(d.entry == 0) & (d.t < fin)].copy()
    abre['soporte'] = abre['comment'].str.extract(r'P0=([\d.]+)')[0].astype(float)
    cierra = d[d.entry == 1].set_index('position_id')
    ops = abre.rename(columns={'t': 'ts_apertura', 'price': 'precio_apertura'})
    ops['ts_cierre'] = ops['position_id'].map(cierra['t'])
    ops['precio_cierre'] = ops['position_id'].map(cierra['price'])
    ops['ganancia'] = ops['position_id'].map(cierra['profit'])
    ops.loc[ops['ts_cierre'] >= fin, ['ts_cierre', 'precio_cierre', 'ganancia']] = np.nan
    return ops.reset_index(drop=True)[['soporte', 'ts_apertura', 'precio_apertura', 'ts_cierre', 'precio_cierre',
                                       'ganancia']]


def emparejar(demo: pd.DataFrame, sim: pd.DataFrame) -> list:
    usados, pares = set(), []
    for i, f in demo.sort_values('ts_apertura').iterrows():
        libre = ~sim.index.isin(usados)
        cerca = ((sim['ts_apertura'] - f['ts_apertura']).abs() <= pd.Timedelta(hours=TOL_HORAS)) \
            & ((sim['soporte'] - f['soporte']).abs() <= TOL_PRECIO)
        cand = sim[libre & cerca]
        if len(cand):
            j = (cand['ts_apertura'] - f['ts_apertura']).abs().idxmin()
            usados.add(j)
            pares.append((i, j))
    return pares


def por_dia(demo: pd.DataFrame, sim: pd.DataFrame) -> pd.DataFrame:
    def cuenta(df, col):
        return df.dropna(subset=[col]).groupby(df.dropna(subset=[col])[col].dt.date).size()
    return pd.DataFrame({'demo_compras': cuenta(demo, 'ts_apertura'), 'sim_compras': cuenta(sim, 'ts_apertura'),
                         'demo_ventas': cuenta(demo, 'ts_cierre'), 'sim_ventas': cuenta(sim, 'ts_cierre'),
                         'demo_usd': demo.dropna(subset=['ts_cierre']).groupby(demo['ts_cierre'].dt.date)['ganancia'].sum(),
                         'sim_usd': sim.dropna(subset=['ts_cierre']).groupby(sim['ts_cierre'].dt.date)['ganancia'].sum()
                         }).fillna(0).round(2)


def maximo_oa_demo(demo: pd.DataFrame) -> int:
    ev = pd.concat([pd.Series(1, demo['ts_apertura']), pd.Series(-1, demo['ts_cierre'].dropna())]).sort_index(kind='stable')
    return int(ev.cumsum().max())


def comparar_equity(res: dict, p: dict, equity: pd.DataFrame | None) -> None:
    if equity is None:
        print('\nEquity: el zip no trae p5/equity_demo.csv.')
        return
    eq = equity.assign(t=pd.to_datetime(equity['hora']) + p['desfase']).set_index('t')['equity'].sort_index()
    curva = res['curva'].assign(t=lambda x: x['ts'] + pd.Timedelta(hours=1)).set_index('t')['valor']
    curva = curva[(curva.index >= eq.index[0]) & (curva.index <= eq.index[-1])]
    if len(curva) < 2:
        print('\nEquity: sin horas en común entre el simulador y equity_demo.csv.')
        return
    demo = eq.reindex(curva.index, method='ffill')
    dif = (curva - curva.iloc[0]) - (demo - demo.iloc[0])
    print(f'\nEquity desde {curva.index[0]} hasta {curva.index[-1]} (cambio contra el primer punto):')
    print(f'  demo {demo.iloc[-1] - demo.iloc[0]:+.2f} USD | simulador {curva.iloc[-1] - curva.iloc[0]:+.2f} USD | '
          f'diferencia final {dif.iloc[-1]:+.2f} | peor diferencia {dif.abs().max():.2f}')


def main():
    args = sys.argv[1:]
    activo = args[1] if len(args) > 1 else 'BTCUSD'
    ruta = Path(args[0]) if args else max(CARPETA_ZIPS.glob('*.zip'), key=lambda x: x.stat().st_mtime)
    contenido = leer_zip(ruta, activo)
    p = preparar(contenido, activo)
    print(f'Zip {ruta.name}: {activo}, desde {p["inicio"]} hasta {p["fin"]} (UTC), desfase del PC {p["desfase"]}, '
          f'capital inicial {p["params"].capital:.2f}')
    print('X1 corriendo con tope: ' + '; '.join(f'{a:%m-%d %H:%M} a {b:%m-%d %H:%M} -> {t}' for a, b, t in p['consolas']))

    velas, minutos = r.cargar_datos(activo, str((p['inicio'] - pd.Timedelta(days=1)).date()))
    velas = velas[(velas.index >= p['inicio']) & (velas.index < p['fin'])]
    if velas.index.max() < p['fin'] - pd.Timedelta(hours=1):
        sys.exit(f'Faltan datos: Data/{activo}.parquet llega hasta {velas.index.max()} y la demo hasta {p["fin"]}. '
                 f'Copia Data/ y Data_minuto/ actualizados desde Windows.')
    res = simular(p, velas, minutos)

    L = p['params'].lote * p['params'].units
    sim = res['operaciones'].copy()
    sim['ganancia'] = (sim['precio_cierre'] - sim['precio_apertura']) * L
    demo = operaciones_demo(p['deals'], p['fin'])
    pares = emparejar(demo, sim)

    print(f'\nCompras {len(demo)} (demo) contra {len(sim)} (simulador); '
          f'ventas {demo["ts_cierre"].notna().sum()} contra {sim["ts_cierre"].notna().sum()}')
    print(f'USD cerrados {demo["ganancia"].sum():+.2f} (demo) contra {sim["ganancia"].sum():+.2f} (simulador); '
          f'OA máximas {maximo_oa_demo(demo)} contra {res["max_oa"]}; velas con minutos {res["velas_con_minutos"]}, '
          f'sin minutos {res["velas_sin_m1"]}')
    print('\nPor día (UTC):')
    print(por_dia(demo, sim).to_string())

    ii, jj = zip(*pares) if pares else ([], [])
    d, s = demo.loc[list(ii)].reset_index(drop=True), sim.loc[list(jj)].reset_index(drop=True)
    print(f'\nCompras emparejadas (mismo soporte ±{TOL_PRECIO:.0f} USD, ±{TOL_HORAS} h): {len(pares)}; '
          f'solo en la demo {len(demo) - len(pares)}; solo en el simulador {len(sim) - len(pares)}')
    if pares:
        cerr = d['ganancia'].notna() & s['ganancia'].notna()
        print(f'  precio de compra demo - soporte: media {(d["precio_apertura"] - d["soporte"]).mean():.2f} USD '
              f'(el simulador compra en el soporte)')
        print(f'  diferencia de ganancia en las {int(cerr.sum())} cerradas por ambos: media '
              f'{(d["ganancia"] - s["ganancia"])[cerr].mean():+.3f} USD, '
              f'máxima {(d["ganancia"] - s["ganancia"])[cerr].abs().max():.3f} USD')
    comparar_equity(res, p, contenido['equity'])

    CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)
    salida = CARPETA_SALIDA / f'{ruta.stem}_{activo}.csv'
    pd.concat([demo.assign(origen='demo'), sim.assign(origen='simulador')]).to_csv(salida, index=False)
    print(f'\nDetalle de las compras en {salida.relative_to(gc.BASE_DIR)}')


if __name__ == '__main__':
    main()
