import sys, json, time, contextlib, io
sys.path.insert(0, 'scripts')
import numpy as np, pandas as pd
import config as gc
import X0_data_supports as x0
import X5_piloto as p

N, LAM = p.N, gc.LAMBDA

def resolver_dp(df, D0_mult=(1, 2, 3, 5, 8, 13, 25), u0=(0.01, 0.1), G_lin=1400, G_q=600):
    """DP exacta (sobre una grilla de precios) para la FO de X0 con dist_max fijo y cv linealizado."""
    orden = np.argsort(df['Low'].to_numpy(float), kind='stable')
    l = df['Low'].to_numpy(float)[orden]
    a = df[['y', 'w', 'v', 'f']].prod(axis=1).to_numpy(float)[orden]
    n, lo, hi = len(l), l[0], l[-1]
    g = np.unique(np.concatenate([np.linspace(lo, hi, G_lin), np.quantile(l, np.linspace(0, 1, G_q))]))
    G = len(g)
    P = [np.concatenate([[0], np.cumsum(a * l ** e)]) for e in (0, 1, 2)]
    S = lambda i, j, c: (P[2][j] - P[2][i]) - 2 * c * (P[1][j] - P[1][i]) + c * c * (P[0][j] - P[0][i])
    pos = np.searchsorted(l, g, 'right')
    mid = np.searchsorted(l, (g[:, None] + g[None, :]) / 2, 'right')
    gi, gj = g[:, None], g[None, :]
    arriba = np.triu(np.ones((G, G), bool), 1)
    costo = np.where(arriba, S(pos[:, None], mid, gi) + S(mid, pos[None, :], gj), 0.0)
    brecha2 = np.where(arriba, (gj - gi) ** 2, 0.0)
    ini, fin = S(0, pos, g), S(pos, n, g)
    m = (hi - lo) / (N + 1)
    mejor = None
    for c in D0_mult:
        D0 = (c * m / 2) ** 2
        for u in u0:
            for _ in range(3):
                k = 1 / (2 * np.sqrt(u))
                q = LAM * k / ((N + 1) * m * m)
                Phi = np.where(arriba, -costo / (n * D0) - q * brecha2, -np.inf)
                V = -ini / (n * D0) - q * (g - lo) ** 2
                atras = np.empty((N, G), np.int32)
                for paso in range(1, N):
                    T = V[:, None] + Phi
                    atras[paso] = T.argmax(axis=0)
                    V = T[atras[paso], np.arange(G)]
                total = V - fin / (n * D0) - q * (hi - g) ** 2
                j = int(np.nanargmax(total))
                idx = [j]
                for paso in range(N - 1, 0, -1):
                    j = int(atras[paso][j]); idx.append(j)
                sol = g[idx[::-1]]
                FO, _, part = x0.calcular_FO(df, set(sol.tolist()), LAM)
                if mejor is None or FO > mejor[0]:
                    mejor = (FO, part, sol, c)
                H = np.diff(np.concatenate([[lo], sol, [hi]]))
                u_new = max((H.std() / H.mean()) ** 2, 1e-4)
                if abs(u_new - u) / u < 0.1:
                    break
                u = u_new
    return mejor

salida = {}
for mes in p.MESES:
    ts = pd.Timestamp(f'{mes}-01')
    with contextlib.redirect_stdout(io.StringIO()):
        prep = x0._preparar_valor_N(p.VALOR, N, gc.CARPETA_DATA, gc.BASE_DIR / 'resources' / 'conjuntos_N',
                                    carpeta_n_bt=p.carpeta_soportes(mes), fecha_hora_max=ts, verbose=False,
                                    warm_start=False)
    df = prep['df_extremos']
    cache = json.loads((p.carpeta_soportes(mes) / f'{p.VALOR}_{N}_bt.json').read_text())
    clave = max(k for k in cache if pd.Timestamp(k) <= ts)
    sx0 = np.sort(np.array(list(set(cache[clave]))))
    lo, hi = df['Low'].min(), df['Low'].max()
    grilla = np.linspace(lo, hi, N + 2)[1:-1]
    t0 = time.time(); FOd, partd, sdp, c = resolver_dp(df); tdp = time.time() - t0
    filas = {}
    for nombre, s in [('X0 guardado', sx0), ('grilla pareja', grilla), ('DP', sdp)]:
        FO, _, part = x0.calcular_FO(df, set(s.tolist()), LAM)
        filas[nombre] = (FO, part[0], LAM * part[1])
    rng = np.random.default_rng(0)
    al = [x0.calcular_FO(df, set(rng.uniform(lo, hi, N).tolist()), LAM)[0] for _ in range(50)]
    print(f'\n{mes} (clave X0 {clave}, {len(df)} velas, {len(sx0)} soportes X0) | DP {tdp:.0f} s, mejor D0x={c}')
    for k, (FO, mz, pen) in filas.items():
        print(f'  {k:14s} FO={FO:+.5f}  mean(z)={mz:.5f}  lambda*cv={pen:.5f}')
    print(f'  50 aleatorios  FO media={np.mean(al):+.5f} min={np.min(al):+.5f} max={np.max(al):+.5f}')
    salida[mes] = {'x0': sx0.tolist(), 'grilla': grilla.tolist(), 'dp': sdp.tolist(), 'lo': float(lo), 'hi': float(hi),
                   'filas': filas, 'aleatorios_FO': [float(np.mean(al)), float(np.max(al))], 'dp_s': tdp,
                   'clave': clave}
    if mes == '2025-02':
        with contextlib.redirect_stdout(io.StringIO()):
            t0 = time.time()
            r = x0.nuevo_optimizador_2(N, df.copy(), set(sdp.tolist()), LAM, M=gc.M, verbose=False, tiempo_limite_s=90)
        s2 = next(v for v in r if isinstance(v, (set, dict)) and len(v) == N)
        s2 = set(s2.values()) if isinstance(s2, dict) else s2
        FO2 = x0.calcular_FO(df, set(s2), LAM)[0]
        print(f'  refinar la DP con el optimizador de X0 (90 s): FO={FO2:+.5f} (DP sola {FOd:+.5f})')
    sys.stdout.flush()
open(sys.argv[1] + '/dp.json', 'w').write(json.dumps(salida))
