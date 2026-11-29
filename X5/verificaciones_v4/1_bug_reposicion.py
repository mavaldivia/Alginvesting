import sys, contextlib, io
sys.path.insert(0, 'scripts')
import pandas as pd
from types import SimpleNamespace as NS
import X4_backtester as x4

cfg = NS(A=3.0, B=1.5, PERDIDA_MAX_BT=200.0, R_TOPE_OA=None, LOTAJES={'BTCUSD': 0.01},
         MIN_LOTAJES={'BTCUSD': 0.01}, UNITS={'BTCUSD': 1}, APALANCAMIENTO={'BTCUSD': 10},
         n_sizes={'BTCUSD': 1}, MARGEN_LIBRE_MIN_BT=50.0, K=1, N_EXP=1.3, LAMBDA=0.2, version='t', valores=['BTCUSD'])
est = {'OE': {}, 'OA': {}, 'soportes': [10000.0], 'GC': 0.0}
estado = {'capital': 3000.0, 'por_activo': {'BTCUSD': est}}
trades, events = [], []
ts = pd.Timestamp('2025-01-01')

def vela(o, h, l, c, n):
    candle = pd.Series({'Open': o, 'High': h, 'Low': l, 'Close': c})
    t = ts + pd.Timedelta(hours=n)
    with contextlib.redirect_stdout(io.StringIO()):
        x4._procesar_candle(t, candle, 'BTCUSD', est, estado, None, {'BTCUSD': c}, 1, cfg, events, trades)
    print(f"vela {n} O={o} H={h} L={l} C={c} | OA={ {k: round(v['sl'],1) for k, v in est['OA'].items()} } "
          f"OE={list(est['OE'])} | trades={len(trades)} balance={estado['capital']:.2f}")

est['OE'] = {10000.0: {'lote': 0.01}}
vela(10100, 10120, 9990, 10050, 1)   # se llena la OE en 10000
vela(10500, 10600, 10460, 10580, 2)  # sube: SL en 10450 (+4,50 USD asegurados)
vela(10580, 10590, 9980, 10000, 3)   # cae bajo el SL y bajo la entrada dentro de la misma vela
