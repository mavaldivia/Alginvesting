import sys, json, shutil, io, contextlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, 'scripts')
import numpy as np, pandas as pd

def correr(args):
    mes, nombre, soportes, s = args
    import X4_backtester as x4
    import X5_piloto as p
    orig_B, orig_C = x4._paso_B, x4._paso_C
    def paso_C(est_a, *a, **k):
        orig_C(est_a, *a, **k)
        for q in [q for q in est_a['OE'] if q in est_a['OA']]:
            del est_a['OE'][q]
    def paso_B(est_a, candle, *a, **k):
        for q in sorted(est_a['OE']):
            sub = {'OE': {q: est_a['OE'][q]}, 'OA': {}, 'soportes': est_a['soportes']}
            orig_B(sub, candle, *a, **k)
            est_a['OA'].update(sub['OA'])
            if q not in sub['OE']:
                del est_a['OE'][q]
    x4._paso_B, x4._paso_C = paso_B, paso_C
    x4._necesita_intravela = lambda *a, **k: True
    base = Path(s) / 'bt_iv' / f'{mes}_{nombre}'
    shutil.rmtree(base, ignore_errors=True)
    cache, run = base / 'cache', base / 'run'
    cache.mkdir(parents=True); run.mkdir()
    (cache / f'{p.VALOR}_{p.N}_bt.json').write_text(json.dumps({f'{mes}-01T00:00:00': soportes}))
    cfg = p.construir_cfg(mes, p.ACTUAL, run, p.SEMILLA_INTRAVELA, precalculados=True, cache=cache, delta_dias=60)
    r = p._operar(cfg, run)
    shutil.rmtree(base, ignore_errors=True)
    return mes, nombre, r['resultado_usd'], r['n_trades'], r['caida_max_usd'], r['stop_out']

if __name__ == '__main__':
    import X0_data_supports as x0, config as gc, X5_piloto as p
    s = sys.argv[1]
    d = json.load(open(s + '/dp.json'))
    tareas = []
    for mes, v in d.items():
        ts = pd.Timestamp(f'{mes}-01')
        with contextlib.redirect_stdout(io.StringIO()):
            df = x0._preparar_valor_N(p.VALOR, p.N, gc.CARPETA_DATA, gc.BASE_DIR / 'resources' / 'conjuntos_N',
                    carpeta_n_bt=p.carpeta_soportes(mes), fecha_hora_max=ts, verbose=False, warm_start=False)['df_extremos']
        a = df[['y', 'w', 'v', 'f']].prod(axis=1)
        mz = v['filas']['grilla pareja'][1]
        print(f"{mes}: techo de mean(z)={a.mean():.5f} | grilla={mz:.5f} | un conjunto solo puede ganarle a la grilla si "
              f"cv < {(a.mean() - mz) / gc.LAMBDA:.4f} (X0 guardado: cv={v['filas']['X0 guardado'][2] / gc.LAMBDA:.4f})", flush=True)
        rng = np.random.default_rng(1)
        tareas += [(mes, k, v[k], s) for k in ('x0', 'grilla')]
        tareas += [(mes, f'azar{i:02d}', rng.uniform(v['lo'], v['hi'], p.N).tolist(), s) for i in range(30)]
    with ProcessPoolExecutor(6) as ex:
        r = pd.DataFrame(list(ex.map(correr, tareas)), columns=['mes', 'conjunto', 'resultado', 'trades', 'caida', 'stop_out'])
    r.to_csv(s + '/bt_iv.csv', index=False)
    for mes, g in r.groupby('mes'):
        az = g[g.conjunto.str.startswith('azar')]
        for k in ('x0', 'grilla'):
            f = g[g.conjunto == k].iloc[0]
            pct = (az.resultado < f.resultado).mean() * 100
            print(f"{mes} {k:7s} resultado={f.resultado:+8.0f} trades={f.trades:4d} caida={f.caida:6.0f} stop_out={f.stop_out} | percentil entre azar={pct:3.0f}")
        print(f"{mes} azar(30) media={az.resultado.mean():+8.0f} desv={az.resultado.std():5.0f} p10={az.resultado.quantile(.1):+8.0f} p90={az.resultado.quantile(.9):+8.0f} stop_outs={int(az.stop_out.sum())}")
