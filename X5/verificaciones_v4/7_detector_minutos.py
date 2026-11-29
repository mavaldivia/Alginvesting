"""Vela por vela y soporte por soporte: desde el mismo estado, ¿el atajo deja lo mismo que usar minutos?"""
import sys, io, json, copy, contextlib, collections, shutil
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, 'scripts')
import pandas as pd

MESES = ['2022-06', '2023-10', '2025-02', '2025-06']

def preparar():
    import X4_backtester as x4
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
    def simular(est_a, h, activo, ts, estado, precios, cap, N, m1, cfg, ev, tr, saliente=None, x5_ctx=None):
        t = x4.random.Random(f'{cfg.SEMILLA_INTRAVELA}|{activo}|{ts.isoformat()}').randint(0, len(m1) - 60)
        for _, v in x4._escalar_bloque_m1(m1.iloc[t: t + 60], h).iterrows():
            x4._paso_B(est_a, v, activo, ts, estado, precios, cap, cfg, ev, tr, usa_iv=True)
            x4._paso_C(est_a, v['High'], activo, ts, cfg, ev, usa_iv=True)
            x4._paso_D(est_a, v['Low'], activo, ts, estado, cap, N, cfg, ev, tr, usa_iv=True)
            x4._paso_E(est_a, v['Low'], activo, ts, estado, cap, N, cfg, ev, tr, usa_iv=True)
            x4._paso_F(est_a, v['High'], activo, ts, estado, precios, cfg, ev, usa_iv=True)
    x4._simular_intravela = simular
    return x4

def detector_nuevo(x4):
    def f(est_a, candle, activo, cfg):
        Lm = x4._L_min(activo, cfg)
        a, b = cfg.A / Lm, cfg.B / Lm
        H, Lo, C = candle['High'], candle['Low'], candle['Close']
        for s in est_a['soportes']:
            if s not in est_a['OA'] and Lo <= s and H >= s + a:
                return True
        for p, pos in est_a['OA'].items():
            L = x4._lote_pos(pos, activo, cfg) * cfg.UNITS[activo]
            sl = pos['sl']
            if sl == 0:
                if (H >= p + a and Lo <= H - b) or (p - Lo) * L >= cfg.PERDIDA_MAX_BT:
                    return True
            else:
                if H - b > sl and Lo <= H - b:
                    return True
                if Lo <= sl and H >= p + a and C < p + a:
                    return True
        for p, oe in est_a['OE'].items():
            if Lo <= p and (p - Lo) * x4._lote_pos(oe, activo, cfg) * cfg.UNITS[activo] >= cfg.PERDIDA_MAX_BT:
                return True
        return False
    return f

def un_soporte(args):
    mes, s, sdir = args
    x4 = X4
    import X5_piloto as p
    orig_nec = ORIG_NEC
    nuevo = detector_nuevo(x4)
    run = Path(sdir) / 'det'
    cfg = p.construir_cfg(mes, p.ACTUAL, run, p.SEMILLA_INTRAVELA, precalculados=True, cache=run)
    cfg.capital_inicial = 1_000_000.0
    h1, m1 = DATOS[mes]
    act = p.VALOR
    est = {'soportes': [s], 'OE': {}, 'OA': {}, 'GC': 0.0}
    estado = {'capital': cfg.capital_inicial, 'por_activo': {act: est}}
    res = {v: collections.Counter() for v in ('actual', 'nuevo', 'nuevo+orden_por_High')}
    for ts, candle in h1.iterrows():
        antes_e, antes_est = copy.deepcopy(estado), None
        precios = {act: candle['Close']}
        def correr(modo):
            e = copy.deepcopy(antes_e)
            ea = e['por_activo'][act]
            sin_nada = s not in ea['OE'] and s not in ea['OA']
            det = {'minutos': lambda *a: True, 'actual': orig_nec,
                   'nuevo': nuevo, 'nuevo+orden_por_High': nuevo}[modo]
            usa = det(ea, candle, act, cfg)
            x4._necesita_intravela = det
            x4._procesar_candle(ts, candle, act, ea, e, m1, precios, 1, cfg, [], [])
            if modo == 'nuevo+orden_por_High' and not usa and sin_nada and s not in ea['OA'] and s not in ea['OE']:
                if candle['High'] >= s + cfg.A / x4._L_min(act, cfg) and candle['Low'] > s:
                    ea['OE'][s] = {'lote': cfg.LOTAJES[act], 'ts_creacion': ts.isoformat()}
            return e, usa
        ref, _ = correr('minutos')
        a0 = antes_e['por_activo'][act]
        inicio = ('posicion con proteccion' if s in a0['OA'] and a0['OA'][s]['sl'] else
                  'posicion sin proteccion' if s in a0['OA'] else
                  'orden puesta' if s in a0['OE'] else 'sin orden')
        def firma(e):
            ea = e['por_activo'][act]
            return (tuple(sorted(ea['OE'])), tuple((k, round(float(v['sl']), 2)) for k, v in sorted(ea['OA'].items())),
                    round(float(e['capital']), 2))
        H, Lo, C = candle['High'] - s, candle['Low'] - s, candle['Close'] - s
        dist = cfg.A / x4._L_min(act, cfg)
        if inicio == 'sin orden' and Lo <= 0 and H >= dist:
            res['actual']['cruce_sin_orden'] += 1
        for modo in res:
            e, usa = correr(modo)
            res[modo]['velas'] += 1
            res[modo]['con_minutos'] += bool(usa)
            if firma(e) != firma(ref):
                res[modo]['distintas'] += 1
                res[modo]['en: ' + inicio] += 1
                clase = ('baja hasta el soporte y sube 300' if Lo <= 0 and H >= dist else
                         'sube 300, no baja al soporte, cierra mas abajo' if H >= dist and Lo > 0 and C < dist else
                         'sube 300, no baja al soporte, cierra arriba' if H >= dist and Lo > 0 else 'otra')
                res[modo]['caso: ' + clase] += 1
                qa, qb = firma(ref), firma(e)
                res[modo]['dif: minutos ' + ('con orden' if qa[0] else 'sin orden') + ' / atajo ' + ('con orden' if qb[0] else 'sin orden') + ('' if qa[1:] == qb[1:] else ' + posicion o caja')] += 1
        estado = ref
    return mes, res

DATOS = {}
X4 = ORIG_NEC = None
def iniciar():
    global X4, ORIG_NEC
    import X4_backtester
    ORIG_NEC = X4_backtester._necesita_intravela   # el original, capturado una sola vez por proceso
    x4 = X4 = preparar()
    import X5_piloto as p
    for mes in MESES:
        cfg = p.construir_cfg(mes, p.ACTUAL, Path('.'), 1, precalculados=True, cache=Path('.'))
        with contextlib.redirect_stdout(io.StringIO()):
            h1 = x4._cargar_datos_h1(cfg)[p.VALOR]
            m1 = x4._cargar_datos_m1(cfg)[p.VALOR]
        DATOS[mes] = (h1[(h1.index >= pd.Timestamp(f'{mes}-01')) & (h1.index < pd.Timestamp(f'{mes}-01') + pd.offsets.MonthBegin(1))], m1)

def envuelto(args):
    with contextlib.redirect_stdout(io.StringIO()):
        return un_soporte(args)

if __name__ == '__main__':
    import X5_piloto as p
    sdir = sys.argv[1]
    tareas = []
    for mes in MESES:
        d = json.loads((p.carpeta_soportes(mes) / f'{p.VALOR}_{p.N}_bt.json').read_text())
        sop = sorted(set(d[max(k for k in d if pd.Timestamp(k) <= pd.Timestamp(f'{mes}-01'))]))
        with contextlib.redirect_stdout(io.StringIO()):
            import X4_backtester as x4
            h1 = x4._cargar_datos_h1(p.construir_cfg(mes, p.ACTUAL, Path('.'), 1, precalculados=True, cache=Path('.')))[p.VALOR]
        h = h1[(h1.index >= pd.Timestamp(f'{mes}-01')) & (h1.index < pd.Timestamp(f'{mes}-01') + pd.offsets.MonthBegin(1))]
        activos = [s for s in sop if h.Low.min() - 400 <= s <= h.High.max()]
        print(mes, 'soportes que el mes puede tocar:', len(activos), 'velas:', len(h), flush=True)
        tareas += [(mes, s, sdir) for s in activos]
    total = collections.defaultdict(collections.Counter)
    with ProcessPoolExecutor(7, initializer=iniciar) as ex:
        for i, (mes, res) in enumerate(ex.map(envuelto, tareas, chunksize=1), 1):
            for modo, c in res.items():
                total[modo].update(c)
            if i % 25 == 0:
                print(f'{i}/{len(tareas)}', flush=True)
                json.dump(total, open(sdir + '/detector.json', 'w'))
    json.dump(total, open(sdir + '/detector.json', 'w'))
    for modo, c in total.items():
        print({k: v for k, v in c.items() if k.startswith(('caso', 'dif', 'cruce'))})
        print(f"{modo:22s} velas={c['velas']} con_minutos={c['con_minutos']} ({100 * c['con_minutos'] / c['velas']:.2f}%) "
              f"distintas={c['distintas']} | " + ', '.join(f'{k[4:]}: {v}' for k, v in c.items() if k.startswith('en: ')))
