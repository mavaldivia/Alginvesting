import sys, json, shutil
from pathlib import Path
sys.path.insert(0, 'scripts')
import pandas as pd
import X4_backtester as x4
import X5_piloto as p

MES, CAP, s = '2025-02', 1_000_000.0, sys.argv[1]
d = json.loads((p.carpeta_soportes(MES) / f'{p.VALOR}_{p.N}_bt.json').read_text())
sop = sorted(set(d[max(k for k in d if pd.Timestamp(k) <= pd.Timestamp(f'{MES}-01'))]))

orig_B, orig_C = x4._paso_B, x4._paso_C
def paso_C(est_a, *a, **k):
    orig_C(est_a, *a, **k)
    for q in [q for q in est_a['OE'] if q in est_a['OA']]:
        del est_a['OE'][q]
x4._paso_C = paso_C

gaps = {'llenadas_por_gap': 0, 'posiciones_fundidas': 0}
def paso_B_contar(est_a, candle, *a, **k):
    g = [q for q in est_a['OE'] if q >= candle['Open']]
    gaps['llenadas_por_gap'] += len(g)
    gaps['posiciones_fundidas'] += max(0, len(g) - 1)
    orig_B(est_a, candle, *a, **k)
def paso_B_independiente(est_a, candle, *a, **k):
    for q in sorted(est_a['OE']):
        sub = {'OE': {q: est_a['OE'][q]}, 'OA': {}, 'soportes': est_a['soportes']}
        orig_B(sub, candle, *a, **k)
        est_a['OA'].update(sub['OA'])
        if q not in sub['OE']:
            del est_a['OE'][q]

def correr(paso_b, forzar):
    x4._paso_B = paso_b
    nec = x4._necesita_intravela
    if forzar:
        x4._necesita_intravela = lambda *a, **k: True
    base = Path(s) / 'adit2'
    shutil.rmtree(base, ignore_errors=True)
    cache, run = base / 'cache', base / 'run'
    cache.mkdir(parents=True); run.mkdir()
    (cache / f'{p.VALOR}_{p.N}_bt.json').write_text(json.dumps({f'{MES}-01T00:00:00': sop}))
    cfg = p.construir_cfg(MES, p.ACTUAL, run, p.SEMILLA_INTRAVELA, precalculados=True, cache=cache, delta_dias=60)
    cfg.capital_inicial = CAP
    r = p._operar(cfg, run)
    x4._necesita_intravela = nec
    shutil.rmtree(base, ignore_errors=True)
    return round(r['resultado_usd'] + p.CAPITAL - CAP, 2), r['n_trades']

for forzar in (False, True):
    gaps.update(llenadas_por_gap=0, posiciones_fundidas=0)
    print('intravela_forzada', forzar, '| X4 gap actual (USD, trades):', correr(paso_B_contar, forzar), gaps, flush=True)
    print('intravela_forzada', forzar, '| gap sin fundir (USD, trades):', correr(paso_B_independiente, forzar), flush=True)
