import sys, json, shutil, time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, 'scripts')
import pandas as pd

MES = '2025-02'
CAP = 1_000_000.0   # capital enorme: sin guard de margen ni stop-out

def correr(args):
    nombre, soportes, forzar_iv, s = args
    import X4_backtester as x4
    import X5_piloto as p
    orig_C = x4._paso_C
    def paso_C(est_a, *a, **k):
        orig_C(est_a, *a, **k)
        for q in [q for q in est_a['OE'] if q in est_a['OA']]:
            del est_a['OE'][q]
    x4._paso_C = paso_C
    if forzar_iv:
        x4._necesita_intravela = lambda *a, **k: True
    base = Path(s) / 'adit' / f'{nombre}_{int(forzar_iv)}'
    shutil.rmtree(base, ignore_errors=True)
    cache, run = base / 'cache', base / 'run'
    cache.mkdir(parents=True); run.mkdir()
    (cache / f'{p.VALOR}_{p.N}_bt.json').write_text(json.dumps({f'{MES}-01T00:00:00': soportes}))
    cfg = p.construir_cfg(MES, p.ACTUAL, run, p.SEMILLA_INTRAVELA, precalculados=True, cache=cache, delta_dias=60)
    cfg.capital_inicial = CAP
    r = p._operar(cfg, run)
    shutil.rmtree(base, ignore_errors=True)
    return nombre, forzar_iv, r['resultado_usd'] + p.CAPITAL - CAP, r['n_trades'], r['segundos']

if __name__ == '__main__':
    s = sys.argv[1]
    import X5_piloto as p
    d = json.loads((p.carpeta_soportes(MES) / f'{p.VALOR}_{p.N}_bt.json').read_text())
    clave = max(k for k in d if pd.Timestamp(k) <= pd.Timestamp(f'{MES}-01'))
    sop = sorted(set(d[clave]))
    print('soportes', len(sop), 'clave', clave, flush=True)
    for forzar in (False, True):
        t0 = time.time()
        tareas = [('todos', sop, forzar, s)] + [(f's{i:03d}', [x], forzar, s) for i, x in enumerate(sop)]
        with ProcessPoolExecutor(6) as ex:
            res = list(ex.map(correr, tareas))
        total = res[0]
        suma = sum(r[2] for r in res[1:]); nt = sum(r[3] for r in res[1:])
        con = sum(1 for r in res[1:] if r[3] > 0 or abs(r[2]) > 0.005)
        print(f'intravela_forzada={forzar} | conjunto completo: {total[2]:+.2f} USD, {total[3]} trades | '
              f'suma de {len(sop)} soportes solos: {suma:+.2f} USD, {nt} trades | dif {suma - total[2]:+.2f} USD '
              f'| soportes con actividad {con} | pared {time.time() - t0:.0f} s', flush=True)
        top = sorted((r[2] for r in res[1:]), reverse=True)
        print('  aporte por soporte: max', round(top[0], 1), '| min', round(top[-1], 1),
              '| positivos', sum(v > 0 for v in top), '| negativos', sum(v < 0 for v in top), flush=True)
