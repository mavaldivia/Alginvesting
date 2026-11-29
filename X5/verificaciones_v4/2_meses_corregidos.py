import sys, shutil
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, 'scripts')

def correr(args):
    mes, params, s = args
    import pandas as pd
    import X4_backtester as x4
    import X5_piloto as p
    orig_B, orig_C = x4._paso_B, x4._paso_C
    cuenta = {'gap_h1': 0, 'gap_m1': 0}
    def paso_C(est_a, *a, **k):
        orig_C(est_a, *a, **k)
        for q in [q for q in est_a['OE'] if q in est_a['OA']]:
            del est_a['OE'][q]
    def paso_B(est_a, candle, *a, **k):
        cuenta['gap_m1' if k.get('usa_iv') else 'gap_h1'] += sum(q >= candle['Open'] for q in est_a['OE'])
        for q in sorted(est_a['OE']):
            sub = {'OE': {q: est_a['OE'][q]}, 'OA': {}, 'soportes': est_a['soportes']}
            orig_B(sub, candle, *a, **k)
            est_a['OA'].update(sub['OA'])
            if q not in sub['OE']:
                del est_a['OE'][q]
    x4._paso_B, x4._paso_C = paso_B, paso_C
    nombre = f"{mes}_{params['A']}_{params['factor_B']}"
    base = Path(s) / 'both' / nombre
    shutil.rmtree(base, ignore_errors=True)
    cache, run = base / 'cache', base / 'run'
    cache.mkdir(parents=True); run.mkdir()
    shutil.copy(p.carpeta_soportes(mes) / f'{p.VALOR}_{p.N}_bt.json', cache)
    cfg = p.construir_cfg(mes, params, run, p.SEMILLA_INTRAVELA, precalculados=True, cache=cache)
    r = p._operar(cfg, run)
    shutil.rmtree(base, ignore_errors=True)
    return {'mes': mes, 'A': params['A'], 'factor_B': params['factor_B'], 'resultado': r['resultado_usd'],
            'trades': r['n_trades'], 'max_OA': r['max_OA'], 'caida_max': r['caida_max_usd'],
            'stop_out': r['stop_out'], **cuenta}

if __name__ == '__main__':
    import pandas as pd
    import X5_piloto as p
    s = sys.argv[1]
    meses = ['2022-06', '2023-10', '2025-02', '2025-06']
    pars = [p.ACTUAL, {**p.ACTUAL, 'A': 1.5, 'factor_B': 0.3}]
    with ProcessPoolExecutor(6) as ex:
        t = pd.DataFrame(list(ex.map(correr, [(m, q, s) for q in pars for m in meses])))
    pd.set_option('display.width', 200)
    print(t.to_string(index=False))
    t.to_csv(f'{s}/both.csv', index=False)
    g = pd.read_csv(p.RESULTADOS)
    g = g[(g.A == 1.5) & (g.factor_B == .3) & (g.perdida_max == 200) & (g.r_tope.isna()) & (g.semilla == 1)]
    print('\npiloto original A=1.5 factor_B=0.3'); print(g[['mes', 'resultado_usd', 'n_trades']].to_string(index=False))
