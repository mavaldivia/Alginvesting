"""[X5V4-A3] ¿El simulador X4_v4_recolector es correcto? (a) está en tests/test_x4_v4_contra_x1.py.

    atajo   (b) vela por vela, el atajo contra minutos siempre, con configuraciones al azar
    suma    (c) N soportes contra la suma de cada uno solo
    piloto  (d) los 4 meses del piloto: de X4 al simulador, una diferencia a la vez
    minuto  (e) cuánto cambia el resultado según cómo se recorra cada minuto
    reales  (e) lo mismo contra minutos reales (2026-07 a 2026-10)
"""
import contextlib
import copy
import io
import json
import random
import shutil
import sys
import tempfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, 'scripts')

import numpy as np
import pandas as pd

import config as gc
import X4_backtester as x4
import X4_v4_recolector as r
import X5_piloto as piloto

ACTIVO = 'BTCUSD'
MESES_PILOTO = piloto.MESES
CAPITAL = 3000.0
H1 = M1 = MINUTOS = None


def iniciar():
    global H1, M1, MINUTOS
    with contextlib.redirect_stdout(io.StringIO()):
        H1, MINUTOS = r.cargar_datos(ACTIVO)
    M1 = pd.read_csv(gc.CARPETA_DATA_MINUTO / f'{ACTIVO}.csv', parse_dates=['DateTime'])


class Fuente:
    """Otra forma de elegir los minutos, para compararla con la del simulador (`MINUTOS`). Sin argumento: 60 minutos
    al azar, como X4 (y como X4_v4 hasta el 2026-11-30)."""

    def __init__(self, funcion=None):
        self.funcion = funcion

    def bloque(self, vela, activo, ts, semilla):
        return (self.funcion or x4._bloque_m1)(M1, vela, activo, ts, semilla)


def velas_del_mes(mes: str) -> pd.DataFrame:
    ini = pd.Timestamp(f'{mes}-01')
    return H1[(H1.index >= ini) & (H1.index < ini + pd.offsets.MonthBegin(1))]


def soportes_piloto(mes: str) -> list:
    d = json.loads((piloto.carpeta_soportes(mes) / f'{ACTIVO}_{piloto.N}_bt.json').read_text())
    return sorted(set(d[max(k for k in d if pd.Timestamp(k) <= pd.Timestamp(f'{mes}-01'))]))


def en_paralelo(funcion, tareas: list) -> list:
    with ProcessPoolExecutor(7, initializer=iniciar) as ex:
        salida = []
        for i, res in enumerate(ex.map(funcion, tareas), 1):
            salida.append(res)
            if i % max(1, len(tareas) // 10) == 0:
                print(f'  {i}/{len(tareas)}', flush=True)
        return salida


def configuracion_al_azar(i: int, con_tope: bool = True) -> dict:
    """Rangos de [X5V4-A4]. La mitad de las veces los soportes salen de toda la historia hasta el mes (como A4) y la otra
    mitad del rango del mes, para que casi todos operen."""
    rng = random.Random(f'a3|{i}')
    meses = [str(m) for m in pd.period_range('2022-03', '2026-10', freq='M')]
    mes = rng.choice(meses)
    a = rng.uniform(1, 20)
    tope = None if not con_tope or rng.random() < 1 / 3 else rng.uniform(0.5, 1)
    n = rng.randint(40, 180)
    base = H1[H1.index < pd.Timestamp(f'{mes}-01')] if i % 2 == 0 else velas_del_mes(mes)
    lo, hi = base['Low'].min(), base['High'].max()
    return {'i': i, 'mes': mes, 'a': a, 'factor_b': rng.uniform(0.2, 0.7), 'pm': rng.uniform(100, 300),
            'tope': tope, 'soportes': [rng.uniform(lo, hi) for _ in range(n)]}


def simulador(c: dict, soportes=None, clase=r.Simulador, minutos=None, **extra):
    params = r.construir_params(ACTIVO, c['a'], c['factor_b'], c['pm'], c['tope'])
    return clase(soportes if soportes is not None else c['soportes'], params, minutos or MINUTOS,
                 c.get('semilla', c.get('i', 1)), **extra)


# ─── (b) Atajo contra minutos siempre ──────────────────────────────────────────

def clonar(sim):
    otro = copy.copy(sim)
    otro.oe = set(sim.oe)
    otro.oa = {s: copy.copy(p) for s, p in sim.oa.items()}
    otro.por_soporte = {s: dict(d) for s, d in sim.por_soporte.items()}
    otro.operaciones, otro.curva = [], []
    return otro


def estado(sim) -> tuple:
    return (frozenset(sim.oe),
            tuple(sorted((s, round(p.precio, 6), round(p.stop, 6)) for s, p in sim.oa.items())),
            round(sim.balance, 6))


def operaciones(lista) -> Counter:
    return Counter((o[0], round(o[2], 6), round(o[4], 6), o[5]) for o in lista)


def estadisticas(sim) -> dict:
    return {'por_soporte': {s: (d['compras'], round(d['cerrado_usd'], 6), round(d['peor_flotante_usd'], 6))
                            for s, d in sim.por_soporte.items()},
            'max_oa': sim.max_oa, 'tope_activado': sim.tope_activado, 'quemado': sim.ts_quemado,
            'saltos': sim.compras_en_salto_multiple}


def comparar_atajo(i: int) -> dict:
    c = configuracion_al_azar(i)
    velas = velas_del_mes(c['mes'])
    ref = simulador(c)
    res = Counter()
    ejemplos = []
    for ts, o, h, l, cl in velas[['Open', 'High', 'Low', 'Close']].itertuples():
        antes = clonar(ref)
        hechas = len(ref.operaciones)
        ref.vela(ts, o, h, l, cl, usar_minutos=True)
        res['velas'] += 1
        if antes._maximo_previo is None or o > antes._maximo_previo:
            antes._decidir(o, o)
        antes._maximo_previo = h
        if antes.necesita_minutos(h, l, cl):
            res['con_minutos'] += 1  # el atajo usaría los mismos minutos: igual por construcción
            continue
        antes._paso(ts, o, h, l, cl)
        antes._anotar_cuenta(ts, cl)
        if estado(antes) != estado(ref) or operaciones(antes.operaciones) != operaciones(ref.operaciones[hechas:]):
            res['distintas_en_ordenes'] += 1
            ejemplos.append(('órdenes', str(ts)))
        else:
            a, b = estadisticas(antes), estadisticas(ref)
            claves = [k for k in a if a[k] != b[k]]
            if claves:
                res['distintas_solo_en_anotaciones'] += 1
                res.update(f'anotación: {k}' for k in claves)
                ejemplos.append((','.join(claves), str(ts)))
    final_ref = ref.resultado(velas['Close'].iloc[-1])
    atajo = simulador(c).correr(velas)
    dif = atajo['resultado_usd'] - final_ref['resultado_usd']
    return {'i': i, 'mes': c['mes'], 'A': c['a'], 'factor_B': c['factor_b'], 'pm': c['pm'], 'tope': c['tope'],
            'N': len(c['soportes']), 'resultado_usd': final_ref['resultado_usd'], 'dif_mes_usd': dif,
            'operaciones': len(final_ref['operaciones']), 'velas_sin_m1': final_ref['velas_sin_m1'],
            'ejemplos': json.dumps(ejemplos[:3]), **res}


def atajo(salida: Path, n: int = 400):
    t = pd.DataFrame(en_paralelo(comparar_atajo, list(range(n))))
    t.to_csv(salida / 'a3_b_atajo.csv', index=False)
    resumir_atajo(t)


def resumir_atajo(t: pd.DataFrame):
    for col in ('con_minutos', 'distintas_en_ordenes', 'distintas_solo_en_anotaciones'):
        t[col] = t[col].fillna(0) if col in t else 0  # sin diferencias, la columna no se crea
    comparadas = t['velas'].sum() - t['con_minutos'].sum()
    print(f'\nconfiguraciones={len(t)} (con tope: {t.tope.notna().sum()}) velas={int(t.velas.sum())} '
          f'operaciones={int(t.operaciones.sum())}')
    print(f'velas con minutos={int(t.con_minutos.sum())} ({100 * t.con_minutos.sum() / t.velas.sum():.1f} %), '
          f'comparadas sin minutos={int(comparadas)}')
    print(f'velas distintas en órdenes={int(t.distintas_en_ordenes.sum())}, '
          f'solo en anotaciones={int(t.distintas_solo_en_anotaciones.sum())}')
    for col in [c for c in t.columns if c.startswith('anotación: ')]:
        print(f'  {col}: {int(t[col].sum())}')
    print(f'meses con resultado distinto (> 0,005 USD)={(t.dif_mes_usd.abs() > 0.005).sum()}, '
          f'mayor diferencia={t.dif_mes_usd.abs().max():.4f} USD')
    print(t.loc[t.ejemplos != '[]', ['i', 'mes', 'A', 'tope', 'ejemplos']].head(8).to_string(index=False))


# ─── (c) N soportes contra la suma de cada uno ─────────────────────────────────

def comparar_suma(tarea) -> dict:
    nombre, c = tarea
    velas = velas_del_mes(c['mes'])
    junto = simulador(c).correr(velas)
    ops = junto['operaciones']
    en_salto = set(ops.loc[ops['en_salto_multiple'], 'soporte'])
    cols = ['compras', 'cerrado_usd', 'abierto_usd', 'peor_flotante_usd']
    tabla = junto['soportes'].set_index('soporte')[cols]
    solos = pd.DataFrame({s: simulador(c, [s]).correr(velas)['soportes'].set_index('soporte').loc[s, cols]
                          for s in tabla.index}).T
    dif = (solos[cols].astype(float) - tabla.astype(float)).abs().max(axis=1)
    distintos = set(dif[dif > 1e-6].index)
    total_junto = float((tabla['cerrado_usd'] + tabla['abierto_usd']).sum())
    total_solos = float((solos['cerrado_usd'] + solos['abierto_usd']).sum())
    return {'caso': nombre, 'mes': c['mes'], 'N': len(tabla), 'con_compras': int((tabla.compras > 0).sum()),
            'compras': int(tabla.compras.sum()), 'junto_usd': total_junto, 'suma_usd': total_solos,
            'dif_usd': total_solos - total_junto, 'compras_en_salto_multiple': junto['compras_en_salto_multiple'],
            'soportes_en_salto': len(en_salto), 'soportes_distintos': len(distintos),
            'sin_explicar': len(distintos - en_salto)}


def suma(salida: Path, n: int = 40):
    iniciar()
    tareas = [(f'piloto {m}', {'mes': m, 'a': 3.0, 'factor_b': 0.5, 'pm': 200.0, 'tope': None, 'semilla': 1,
                               'soportes': soportes_piloto(m)}) for m in MESES_PILOTO]
    tareas += [(f'azar {i}', configuracion_al_azar(i, con_tope=False)) for i in range(1000, 1000 + n)]
    t = pd.DataFrame(en_paralelo(comparar_suma, tareas))
    t.to_csv(salida / 'a3_c_suma.csv', index=False)
    print()
    print(t[t.caso.str.startswith('piloto')].to_string(index=False))
    a = t[t.caso.str.startswith('azar')]
    print(f'\nal azar: {len(a)} configuraciones, {int(a.N.sum())} soportes, {int(a.compras.sum())} compras | '
          f'con salto múltiple: {(a.compras_en_salto_multiple > 0).sum()} | sin salto y distintas: '
          f'{((a.compras_en_salto_multiple == 0) & (a.soportes_distintos > 0)).sum()}')
    print(f'soportes distintos={int(a.soportes_distintos.sum())}, sin explicar por un salto={int(a.sin_explicar.sum())}, '
          f'mayor diferencia total={a.dif_usd.abs().max():.2f} USD')


# ─── (d) Los 4 meses del piloto: de X4 al simulador ────────────────────────────

class ComoX4(r.Simulador):
    """El simulador con conductas de X4 encendidas. Con todas debe dar exactamente lo que da X4."""

    def __init__(self, soportes, params, datos_m1, semilla, x4_flags=frozenset(), cfg=None):
        super().__init__(soportes, params, datos_m1, semilla)
        self.x = set(x4_flags)
        self.cfg_x4 = cfg
        if 'decimales' in self.x:
            self.soportes = sorted(set(soportes))
            self.por_soporte = {s: {'compras': 0, 'cerrado_usd': 0.0, 'peor_flotante_usd': 0.0} for s in self.soportes}

    def _nuevo_stop(self, precio, pos):
        if 'decimales' not in self.x:
            return super()._nuevo_stop(precio, pos)
        p = self.p
        l_min = p.min_lotaje * p.units
        candidato = precio - p.b / l_min
        if not pos.stop:
            return candidato if (precio - pos.precio) * l_min >= p.a else None
        return candidato if candidato > pos.stop else None

    def _llenar_oe(self, ts, apertura, minimo):
        if 'fundir' not in self.x:
            return super()._llenar_oe(ts, apertura, minimo)
        salto = [s for s in self.oe if s >= apertura]
        if salto:
            self.oe.difference_update(salto)
            self._abrir(min(salto), min(salto), ts, len(salto) > 1)
        for s in sorted(s for s in self.oe if minimo <= s):
            self._abrir(s, s, ts, False)

    def _paso(self, ts, apertura, maximo, minimo, cierre):
        if not self.x:
            return super()._paso(ts, apertura, maximo, minimo, cierre)
        if 'al_cierre' not in self.x:
            maximo, minimo = max(maximo, cierre), min(minimo, cierre)
        self._llenar_oe(ts, apertura, minimo)
        self.max_oa = max(self.max_oa, len(self.oa))
        for s, pos in self.oa.items():
            stop = self._nuevo_stop(maximo, pos)
            if stop is not None:
                if 'oe_con_oa' in self.x and not pos.stop:
                    self.oe.add(s)
                pos.stop = stop
        con_stop_tambien = 'pm_con_stop' in self.x
        for s, pos in list(self.oa.items()):
            if (con_stop_tambien or not pos.stop) and self._perdida_max(minimo, pos.precio):
                self._cerrar(s, minimo, ts, 'perdida_max')
        for s, pos in list(self.oa.items()):
            if pos.stop and minimo <= pos.stop:
                self._cerrar(s, pos.stop, ts, 'trailing_stop')
        if 'al_cierre' in self.x:
            self._decidir(cierre, cierre)
        else:
            self._decidir(maximo, cierre)
            for s in sorted((s for s in self.oe if s >= cierre), reverse=True):
                self._abrir(s, s, ts, False)
        self.max_oa = max(self.max_oa, len(self.oa))

    def vela(self, ts, apertura, maximo, minimo, cierre, usar_minutos=None):
        if 'al_cierre' in self.x:
            self._maximo_previo = float('inf')  # X4 no pone OE al abrir
        if usar_minutos is None and 'atajo_x4' in self.x:
            lote = {'lote': self.p.lote}
            est = {'OA': {s: {'sl': pos.stop, **lote} for s, pos in self.oa.items()}, 'OE': {s: lote for s in self.oe}}
            usar_minutos = x4._necesita_intravela(
                est, {'Open': apertura, 'High': maximo, 'Low': minimo, 'Close': cierre}, ACTIVO, self.cfg_x4)
        super().vela(ts, apertura, maximo, minimo, cierre, usar_minutos)


TODAS = ('atajo_x4', 'decimales', 'pm_con_stop', 'oe_con_oa', 'fundir', 'al_cierre')
ESCALONES = [  # (nombre, conductas de X4 que quedan, usar_minutos, minutos al azar como X4)
    ('+ minutos siempre (en vez del atajo de X4)', TODAS[1:], True, True),
    ('+ soportes y stop a 2 decimales', TODAS[2:], True, True),
    ('+ pérdida máxima solo si no hay stop', TODAS[3:], True, True),
    ('+ sin OE mientras es OA', TODAS[4:], True, True),
    ('+ una OA por cada OE de un salto', TODAS[5:], True, True),
    ('+ O0→OE al instante (máximo, no cierre)', (), True, True),
    ('+ minutos reales o de hora parecida', (), True, False),
    ('+ atajo del simulador (= X4_v4)', (), None, False),
]


def correr_x4(mes: str, soportes: list, capital: float, carpeta: Path) -> dict:
    base = Path(tempfile.mkdtemp(prefix='x4_', dir=carpeta))
    cache, run = base / 'cache', base / 'run'
    cache.mkdir(), run.mkdir()
    (cache / f'{ACTIVO}_{piloto.N}_bt.json').write_text(json.dumps({f'{mes}-01T00:00:00': soportes}))
    cfg = piloto.construir_cfg(mes, piloto.ACTUAL, run, 1, precalculados=True, cache=cache, delta_dias=60)
    cfg.capital_inicial = capital
    res = piloto._operar(cfg, run)  # resta siempre 3.000: se corrige aquí
    shutil.rmtree(base, ignore_errors=True)
    corre = capital - CAPITAL
    return {'resultado': res['resultado_usd'] - corre, 'cerradas': res['n_trades'], 'max_OA': res['max_OA'],
            'stop_out': res['stop_out'], 'velas': res['velas']}


def escalera_del_mes(tarea) -> list:
    mes, carpeta = tarea
    soportes = soportes_piloto(mes)
    velas = velas_del_mes(mes).iloc[1:]  # X4 opera desde la vela siguiente a t*
    publicado = pd.read_csv(piloto.RESULTADOS).set_index('clave').loc[piloto._clave(mes, piloto.ACTUAL, 1)]
    cfg = piloto.construir_cfg(mes, piloto.ACTUAL, Path(carpeta), 1, precalculados=True)
    params = r.construir_params(ACTIVO, 3.0, 0.5, 200.0, None)

    def emular(conductas, usar, al_azar=True):
        sim = ComoX4(soportes, params, Fuente() if al_azar else MINUTOS, 1, x4_flags=conductas, cfg=cfg)
        res = sim.correr(velas, usar_minutos=usar)
        return {'resultado': res['resultado_usd'], 'cerradas': int(res['operaciones']['ts_cierre'].notna().sum()),
                'max_OA': int(res['curva']['n_OA'].max())}

    with contextlib.redirect_stdout(io.StringIO()):
        propio = correr_x4(mes, soportes, CAPITAL, Path(carpeta))
        holgado = correr_x4(mes, soportes, 1_000_000.0, Path(carpeta))
    copia = emular(TODAS, None)
    filas = [('piloto publicado (soportes nuevos cada semana)',
              {'resultado': publicado['resultado_usd'], 'cerradas': publicado['n_trades'], 'max_OA': publicado['max_OA']}),
             ('X4 con los soportes del día 1 fijos', propio),
             ('+ sin stop-out ni freno por margen', holgado)]
    filas += [(nombre, emular(*resto)) for nombre, *resto in ESCALONES]
    limpio = r.Simulador(soportes, params, MINUTOS, 1).correr(velas)
    return [{'mes': mes, 'orden': i, 'paso': nombre, **{k: v[k] for k in ('resultado', 'cerradas', 'max_OA')},
             'copia_menos_x4': copia['resultado'] - holgado['resultado'],
             'copia_cerradas_x4': f"{copia['cerradas']}/{holgado['cerradas']}",
             'ultimo_menos_simulador': filas[-1][1]['resultado'] - limpio['resultado_usd'],
             'stop_out_x4': propio['stop_out'], 'velas_x4': propio['velas'], 'velas_mes': len(velas)}
            for i, (nombre, v) in enumerate(filas)]


def correr_piloto(salida: Path):
    t = pd.DataFrame([f for filas in en_paralelo(escalera_del_mes, [(m, str(salida)) for m in MESES_PILOTO])
                      for f in filas])
    t.to_csv(salida / 'a3_d_piloto.csv', index=False)
    for col, titulo in (('resultado', 'Resultado del mes (USD)'), ('cerradas', 'Operaciones cerradas'),
                        ('max_OA', 'Máximo de OA')):
        print(f'\n{titulo}')
        print(t.pivot(index=['orden', 'paso'], columns='mes', values=col).round(2).to_string())
    print('\nControles por mes (la copia de X4 debe dar 0 de diferencia y el último paso, 0 contra el simulador):')
    print(t.groupby('mes')[['copia_menos_x4', 'copia_cerradas_x4', 'ultimo_menos_simulador', 'stop_out_x4',
                            'velas_x4', 'velas_mes']].first().to_string())


# ─── (e) Cómo recorrer cada minuto ─────────────────────────────────────────────

REGLAS = ('actual', 'direccion', 'min_primero', 'max_primero')


class Recorrido(r.Simulador):
    """`actual`: la vela tal como hoy. Las otras recorren la vela como un camino continuo entre sus 4 precios:
    `direccion` (baja: apertura, máximo, mínimo, cierre; sube: apertura, mínimo, máximo, cierre), o siempre
    el mínimo o el máximo primero."""

    def __init__(self, soportes, params, minutos, semilla, regla='actual'):
        super().__init__(soportes, params, minutos, semilla)
        self.regla = regla

    def _paso(self, ts, apertura, maximo, minimo, cierre):
        if self.regla == 'actual':
            return super()._paso(ts, apertura, maximo, minimo, cierre)
        maximo, minimo = max(maximo, cierre), min(minimo, cierre)
        alto_primero = self.regla == 'max_primero' or (self.regla == 'direccion' and cierre < apertura)
        previo = apertura
        self._punto(ts, apertura)
        for precio in ((maximo, minimo, cierre) if alto_primero else (minimo, maximo, cierre)):
            if precio < previo:
                self._bajar(ts, previo, precio)
            else:
                self._punto(ts, precio)
            previo = precio

    def _punto(self, ts, precio):
        super()._paso(ts, precio, precio, precio, precio)

    def _bajar(self, ts, desde, hasta):
        """Al bajar, cada OE se compra en su precio y cada stop se toca en el suyo. La pérdida máxima se sigue mirando
        solo en los 4 precios de la vela, como hoy."""
        self._perdida_max = lambda *a: False
        precio = desde
        while True:
            niveles = [s for s in self.oe if hasta < s < precio]
            niveles += [pos.stop for pos in self.oa.values() if hasta < pos.stop < precio]
            if not niveles:
                break
            precio = max(niveles)
            self._punto(ts, precio)
        del self._perdida_max
        self._punto(ts, hasta)


def correr_regla(tarea) -> dict:
    mes, a, factor_b = tarea
    c = {'mes': mes, 'a': a, 'factor_b': factor_b, 'pm': 200.0, 'tope': None, 'semilla': 1,
         'soportes': soportes_piloto(mes)}
    velas = velas_del_mes(mes)
    fila = {'mes': mes, 'A': a, 'factor_B': factor_b}
    for regla in REGLAS:
        res = simulador(c, clase=Recorrido, regla=regla).correr(velas, usar_minutos=True)
        fila[regla] = res['resultado_usd']
        fila[f'cerradas_{regla}'] = int(res['operaciones']['ts_cierre'].notna().sum())
    return fila


PARAMETROS = [(1.0, 0.2), (3.0, 0.5), (10.0, 0.5), (20.0, 0.7)]


def minuto(salida: Path):
    t = pd.DataFrame(en_paralelo(correr_regla, [(m, a, fb) for a, fb in PARAMETROS for m in MESES_PILOTO]))
    t.to_csv(salida / 'a3_e_minuto.csv', index=False)
    print('\nResultado (USD) por forma de recorrer cada minuto, soportes del piloto')
    print(t[['A', 'factor_B', 'mes', *REGLAS]].round({x: 0 for x in REGLAS}).to_string(index=False))
    print('\nSuma de los 4 meses (USD y operaciones cerradas)')
    print(t.groupby(['A', 'factor_B'])[[*REGLAS, *(f'cerradas_{x}' for x in REGLAS)]].sum().round(0).T.to_string())


# ─── (e) Contra minutos reales ─────────────────────────────────────────────────

MESES_REALES = ['2026-07', '2026-08', '2026-09', '2026-10']


def minutos_reales(datos_m1, h1, activo, ts, semilla=None) -> pd.DataFrame:
    filas = M1_POR_HORA.get(ts)
    return filas if filas is not None else pd.DataFrame([h1])


M1_POR_HORA = {}


def comparar_reales(tarea) -> dict:
    mes, a, factor_b, k = tarea
    velas = velas_del_mes(mes)
    if not M1_POR_HORA:
        M1_POR_HORA.update(dict(tuple(M1.groupby(M1['DateTime'].dt.floor('h')))))
    rng = random.Random(f'reales|{mes}|{k}')
    soportes = [rng.uniform(velas['Low'].min(), velas['High'].max()) for _ in range(180)]
    c = {'mes': mes, 'a': a, 'factor_b': factor_b, 'pm': 200.0, 'tope': None, 'soportes': soportes}
    fila = {'mes': mes, 'A': a, 'factor_B': factor_b, 'soportes': k,
            'horas_con_minutos_reales': sum(ts in M1_POR_HORA for ts in velas.index) / len(velas)}
    for regla in REGLAS:
        fila[f'real_{regla}'] = simulador(c, clase=Recorrido, minutos=Fuente(minutos_reales),
                                          regla=regla).correr(velas, True)['resultado_usd']
        fila[f'azar_{regla}'] = sum(
            simulador({**c, 'semilla': s}, clase=Recorrido, minutos=Fuente(),
                      regla=regla).correr(velas, True)['resultado_usd']
            for s in (1, 2, 3)) / 3
    return fila


def reales(salida: Path):
    tareas = [(m, a, fb, k) for a, fb in PARAMETROS[:3] for m in MESES_REALES for k in range(2)]
    t = pd.DataFrame(en_paralelo(comparar_reales, tareas))
    t.to_csv(salida / 'a3_e_reales.csv', index=False)
    cols = [f'{f}_{x}' for f in ('real', 'azar') for x in REGLAS]
    print(f'\nHoras con minutos reales: {100 * t.horas_con_minutos_reales.min():.0f} % a '
          f'{100 * t.horas_con_minutos_reales.max():.0f} %')
    print('Suma de 4 meses x 2 juegos de soportes (USD)')
    print(t.groupby(['A', 'factor_B'])[cols].sum().round(0).T.to_string())
    print('\nError medio por caso contra el real recorrido por dirección (USD)')
    for x in REGLAS:
        d = t[f'azar_{x}'] - t['real_direccion']
        print(f'  minutos al azar, {x:12s}: sesgo {d.mean():+8.1f} | error absoluto {d.abs().mean():8.1f}')


# ─── Por qué los minutos al azar se alejan de los reales ───────────────────────

BOLSA = {}  # horas de reloj completas de Data_minuto, para elegir un tramo parecido a la hora


def forma(o, h, l, c) -> tuple:
    """(cuerpo / rango, apertura dentro del rango, tamaño relativo)."""
    return (c - o) / (h - l), (o - l) / (h - l), np.log((h - l) / o)


def armar_bolsa():
    M1_POR_HORA.update(dict(tuple(M1.groupby(M1['DateTime'].dt.floor('h')))))
    horas, formas, filas = [], [], []
    for ts, b in M1_POR_HORA.items():
        alto, bajo = b['High'].max(), b['Low'].min()
        if len(b) >= 55 and alto > bajo:
            horas.append(ts)
            formas.append(forma(b['Open'].iloc[0], alto, bajo, b['Close'].iloc[-1]))
            filas.append(b)
    formas = np.array(formas)
    BOLSA.update(mes=np.array([t.strftime('%Y-%m') for t in horas]), formas=formas, escala=formas.std(axis=0),
                 filas=filas)


def bloque_parecido(columnas: int):
    """Un tramo al azar entre las 30 horas reales más parecidas a la hora, siempre de otro mes."""
    def elegir(datos_m1, h1, activo, ts, semilla=None):
        if h1['High'] == h1['Low']:
            return pd.DataFrame([h1])
        x = np.array(forma(h1['Open'], h1['High'], h1['Low'], h1['Close']))
        d = (((BOLSA['formas'] - x) / BOLSA['escala'])[:, :columnas] ** 2).sum(axis=1)
        d[BOLSA['mes'] == ts.strftime('%Y-%m')] = np.inf
        i = random.Random(f'{semilla}|{activo}|{ts.isoformat()}').choice(np.argsort(d)[:30].tolist())
        return x4._escalar_bloque_m1(BOLSA['filas'][i], h1)
    return elegir


def comparar_bloques(tarea) -> dict:
    mes, a, factor_b, juego = tarea
    if not BOLSA:
        armar_bolsa()
    velas = velas_del_mes(mes)
    rng = random.Random(f'bloques|{mes}|{juego}')
    base = velas if juego == 'densos' else H1[H1.index < pd.Timestamp(f'{mes}-01')]
    c = {'mes': mes, 'a': a, 'factor_b': factor_b, 'pm': 200.0, 'tope': None,
         'soportes': [rng.uniform(base['Low'].min(), base['High'].max()) for _ in range(180)]}

    def correr(regla, minutos, semilla=1, usar=True):
        return simulador({**c, 'semilla': semilla}, clase=Recorrido, minutos=minutos,
                         regla=regla).correr(velas, usar)['resultado_usd']

    sin_el_mes = r.Minutos(M1[M1['DateTime'].dt.strftime('%Y-%m') != mes])  # el simulador, sin los reales del mes
    fila = {'mes': mes, 'A': a, 'factor_B': factor_b, 'juego': juego}
    for regla in ('actual', 'direccion'):
        fila[f'reales | {regla}'] = correr(regla, Fuente(minutos_reales))
        for nombre, fuente in (('al azar (como X4)', Fuente()), ('parecido en forma', Fuente(bloque_parecido(2))),
                               ('X4_v4 sin los reales del mes', sin_el_mes)):
            fila[f'{nombre} | {regla}'] = sum(correr(regla, fuente, s) for s in (1, 2)) / 2
    fila['sin minutos (H1) | direccion'] = correr('direccion', Fuente(), usar=False)
    return fila


def recorrido_por_tamano():
    """Cuánto se mueve el precio dentro de la hora (suma de los cuerpos de los minutos, en rangos de la hora)."""
    armar_bolsa()
    filas = []
    for ts, v in velas_del_mes('2026-08').iterrows():
        real = M1_POR_HORA.get(ts)
        if real is None or len(real) < 55 or v['High'] == v['Low']:
            continue
        rango = v['High'] - v['Low']
        azar = x4._bloque_m1(M1, v, ACTIVO, ts, 1)
        filas.append((rango, *((b['Close'] - b['Open']).abs().sum() / rango for b in (real, azar))))
    t = pd.DataFrame(filas, columns=['rango_usd', 'real', 'al_azar'])
    t['cuarto'] = pd.qcut(t['rango_usd'], 4, labels=['1 (chicas)', '2', '3', '4 (grandes)'])
    print('\nRecorrido dentro de la hora en 2026-08, por tamaño de la hora (mediana)')
    print(t.groupby('cuarto', observed=True)[['rango_usd', 'real', 'al_azar']].median().round(2).to_string())


def bloques(salida: Path):
    iniciar()
    recorrido_por_tamano()
    tareas = [(m, a, fb, j) for a, fb in PARAMETROS[:3] for m in MESES_REALES for j in ('densos', 'como_A4')]
    t = pd.DataFrame(en_paralelo(comparar_bloques, tareas))
    t.to_csv(salida / 'a3_e_bloques.csv', index=False)
    metodos = [c for c in t.columns if ' | ' in c]
    for juego, g in t.groupby('juego'):
        print(f'\nSoportes {juego}: suma de los 4 meses (USD)')
        print(g.groupby('A')[metodos].sum().round(0).T.to_string())
    print('\nContra "reales | direccion", por caso: resultado total / total real, y error absoluto medio (USD)')
    ref = t['reales | direccion']
    for m in metodos:
        print(f'  {m:40s} {t[m].sum() / ref.sum():5.2f} veces | error {(t[m] - ref).abs().mean():7.0f}')


if __name__ == '__main__':
    paso, carpeta_salida = sys.argv[1], Path(sys.argv[2])
    carpeta_salida.mkdir(parents=True, exist_ok=True)
    {'atajo': atajo, 'suma': suma, 'piloto': correr_piloto, 'minuto': minuto, 'reales': reales,
     'bloques': bloques}[paso](carpeta_salida)
