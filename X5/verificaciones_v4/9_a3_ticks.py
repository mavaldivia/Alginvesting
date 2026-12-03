"""[X5V4-A3] (e) ¿Cómo recorrer cada vela? Medido con ticks (`Data_ticks/BTCUSD.parquet`, precio Bid, como las velas).

    verificar   operar sobre los ticks con atajo contra tick por tick, en unos días al azar
    orden       en cuántos minutos cada regla acierta qué extremo (máximo o mínimo) fue primero
    simulacion  resultado de cada regla, con los minutos reales, contra operar sobre los ticks

El valor de referencia es operar sobre los ticks: cada tick es un punto del camino y entre dos ticks el precio recorre
el tramo (al bajar, cada OE se compra en su precio y cada stop se toca en el suyo, como en `Simulador._bajar`).
"""
import importlib
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, 'scripts')

import numpy as np
import pandas as pd

import config as gc
import X4_v4_recolector as r

a3 = importlib.import_module('8_a3_simulador')

ACTIVO = a3.ACTIVO
ARCHIVO_TICKS = gc.CARPETA_DATA_TICKS / f'{ACTIVO}.parquet'
FIN_DATOS = pd.Timestamp('2026-11-30 20:00')  # el último minuto descargado es de las 20:14
MESES = [str(m) for m in pd.period_range('2026-01', '2026-11', freq='M')]
PARAMETROS = a3.PARAMETROS
REGLAS = (*a3.REGLAS, 'oraculo')
PROCESOS = a3.PROCESOS
EPS = 0.02  # holgura (USD) de los umbrales del atajo: procesar un tick de más no cambia nada, uno de menos sí


# ─── Datos ─────────────────────────────────────────────────────────────────────

def leer_ticks(ini: pd.Timestamp, fin: pd.Timestamp) -> tuple:
    """(DateTime, Bid) de [ini, fin)."""
    t = pd.read_parquet(ARCHIVO_TICKS, columns=['DateTime', 'Bid'],
                        filters=[('DateTime', '>=', ini), ('DateTime', '<', fin)])
    return t['DateTime'].to_numpy(), t['Bid'].to_numpy(dtype=float)


def periodo(mes: str) -> tuple:
    ini = pd.Timestamp(f'{mes}-01')
    return ini, min(ini + pd.offsets.MonthBegin(1), FIN_DATOS)


def minutos_de_ticks(fechas: np.ndarray, bid: np.ndarray) -> pd.DataFrame:
    """Un minuto por fila: OHLC y si el máximo ocurrió antes que el mínimo (por tick, no por precio)."""
    minuto = fechas.astype('datetime64[m]').astype('int64')
    corte = np.flatnonzero(np.diff(minuto)) + 1
    ini, fin = np.r_[0, corte], np.r_[corte, len(bid)]
    filas = []
    for i, f in zip(ini, fin):
        seg = bid[i:f]
        filas.append((seg[0], seg.max(), seg.min(), seg[-1], seg.argmax(), seg.argmin()))
    d = pd.DataFrame(filas, columns=['o', 'h', 'l', 'c', 'i_max', 'i_min'], index=pd.to_datetime(minuto[ini], unit='m'))
    d['max_primero'] = d.i_max < d.i_min
    return d[d.i_max != d.i_min]


# ─── Operar sobre los ticks ────────────────────────────────────────────────────

class SobreTicks(r.Simulador):
    """Referencia: opera sobre el camino de ticks. `ts` de cada operación = índice del tick."""

    def _umbrales(self) -> tuple:
        """(U, N): un tick `q` puede cambiar algo solo si `q >= U` (sube hasta poner una OE o mover un stop) o
        `q <= N` (baja hasta una OE, un stop o la pérdida máxima). Entre los dos no hace nada."""
        p = self.p
        paso_a = p.a / (p.min_lotaje * p.units)
        paso_b = p.b / (p.min_lotaje * p.units)
        perdida = p.perdida_max / (p.min_lotaje * p.units)
        libre = next((s for s in self.soportes if s not in self.oe and s not in self.oa), None)
        subida = [libre + paso_a] if libre is not None else []
        bajada = list(self.oe)
        for pos in self.oa.values():
            subida.append(pos.stop + paso_b if pos.stop else pos.precio + paso_a)
            bajada.append(pos.stop if pos.stop else pos.precio - perdida)
        return (min(subida) - EPS if subida else np.inf), (max(bajada) + EPS if bajada else -np.inf)

    def correr_ticks(self, bid: np.ndarray, atajo: bool = True) -> dict:
        n, i = len(bid), 0
        self._decidir(bid[0], bid[0])
        u, nivel = self._umbrales()
        while i < n:
            j = i
            if atajo:
                while j < n:
                    tramo = bid[j:j + 8192]
                    golpes = np.flatnonzero((tramo >= u) | (tramo <= nivel))
                    if golpes.size:
                        j += int(golpes[0])
                        break
                    j += 8192
                if j >= n:
                    break
            precio, previo = float(bid[j]), float(bid[max(j - 1, 0)])
            if precio < previo:
                self._bajar(j, previo, precio)
            else:
                self._punto(j, precio)
            u, nivel = self._umbrales()
            i = j + 1
        return self.resultado(float(bid[-1]))


def firma(sim, res: dict) -> tuple:
    return (sim.operaciones, round(sim.balance, 6), sorted(sim.oe),
            sorted((s, p.precio, p.stop) for s, p in sim.oa.items()), round(res['resultado_usd'], 6))


def verificar_ventana(tarea) -> tuple:
    k, a, factor_b, dias = tarea
    rng = random.Random(f'ticks|verificar|{k}')
    ini = pd.Timestamp('2026-01-01') + pd.Timedelta(minutes=rng.randrange(0, (330 - dias) * 24 * 60))
    fechas, bid = leer_ticks(ini, ini + pd.Timedelta(days=dias))
    paso_a = a / (gc.MIN_LOTAJES[ACTIVO] * gc.UNITS[ACTIVO])
    # Soportes donde el precio los visita después de subir `paso_a` sobre ellos: así hay compras y cierres.
    soportes = [rng.uniform(bid.min() - paso_a, bid.max()) for _ in range(180)]
    params = r.construir_params(ACTIVO, a, factor_b, 200.0, None)
    sims = [SobreTicks(soportes, params, None) for _ in range(2)]
    res = [sims[0].correr_ticks(bid, atajo=False), sims[1].correr_ticks(bid, atajo=True)]
    compras = sum(d['compras'] for d in sims[0].por_soporte.values())
    return (f'{ini:%Y-%m-%d %H:%M} {dias:>2} días A={a:>4} ticks={len(bid):>8} compras={compras:>4} '
            f'cerradas={len(sims[0].operaciones):>4} resultado={res[0]["resultado_usd"]:>9.1f}',
            firma(sims[0], res[0]) == firma(sims[1], res[1]))


def verificar(salida: Path):
    """Con atajo y sin él debe salir exactamente lo mismo: mismas operaciones, mismo estado final."""
    tareas = [(k, a, fb, dias) for k, ((a, fb), dias) in enumerate(
        [(p, 2) for p in PARAMETROS[:2] for _ in range(3)] + [(p, 12) for p in PARAMETROS[2:] for _ in range(2)])]
    with ProcessPoolExecutor(PROCESOS) as ex:
        resultados = list(ex.map(verificar_ventana, tareas))
    for texto, ok in resultados:
        print(f'  {texto} {"igual" if ok else "DISTINTO"}')
    print(f'{sum(ok for _, ok in resultados)}/{len(resultados)} ventanas con exactamente el mismo resultado con y sin atajo')


# ─── Acierto del orden dentro de cada minuto ───────────────────────────────────

def regla_max_primero(d: pd.DataFrame) -> dict:
    """Qué predice cada regla de recorrido: ¿el máximo antes que el mínimo?"""
    return {'direccion': d.c < d.o,
            'max_primero': pd.Series(True, index=d.index),
            'min_primero': pd.Series(False, index=d.index),
            'cercano': (d.h - d.o) < (d.o - d.l)}  # primero el extremo más cercano a la apertura


def orden(salida: Path):
    partes = []
    for mes in MESES:
        fechas, bid = leer_ticks(*periodo(mes))
        partes.append(minutos_de_ticks(fechas, bid))
    d = pd.concat(partes)
    d['rango'] = d.h - d.l
    d['tramo'] = pd.cut(d.rango, [0, 10, 30, 100, 300, np.inf])
    print(f'{len(d)} minutos con dos extremos; el máximo fue primero en {100 * d.max_primero.mean():.1f} %')
    filas = []
    for nombre, pred in regla_max_primero(d).items():
        ok = pred == d.max_primero
        fila = {'regla': nombre, 'acierto': ok.mean(), 'acierto_ponderado_por_rango': np.average(ok, weights=d.rango)}
        fila.update({f'rango_{t}': ok[d.tramo == t].mean() for t in d.tramo.cat.categories})
        filas.append(fila)
    t = pd.DataFrame(filas)
    t.to_csv(salida / 'a3_ticks_orden.csv', index=False)
    print(t.round(4).to_string(index=False))
    print('\nMinutos por rango (USD):')
    print(d.groupby('tramo', observed=True).size().to_string())


# ─── Cada regla contra operar sobre los ticks ──────────────────────────────────

class Oraculo(a3.Recorrido):
    """Recorre cada minuto con sus 4 precios en el orden real de los extremos: lo mejor que puede hacer una regla de
    4 precios. Si el minuto no está en `orden`, por dirección."""

    def __init__(self, soportes, params, minutos, orden):
        super().__init__(soportes, params, minutos, 'direccion')
        self.orden = orden

    def _paso(self, ts, apertura, maximo, minimo, cierre):
        primero = self.orden.get((round(apertura, 2), round(maximo, 2), round(minimo, 2), round(cierre, 2)))
        self.regla = 'direccion' if primero is None else 'max_primero' if primero else 'min_primero'
        super()._paso(ts, apertura, maximo, minimo, cierre)


def soportes_del_juego(mes: str, juego: str, velas: pd.DataFrame) -> list:
    rng = random.Random(f'ticks|{mes}|{juego}')
    base = a3.H1[a3.H1.index < pd.Timestamp(f'{mes}-01')] if juego == 'historia' else velas
    return [rng.uniform(base['Low'].min(), base['High'].max()) for _ in range(180)]


def comparar(tarea) -> dict:
    mes, a, factor_b, juego = tarea
    ini, fin = periodo(mes)
    velas = a3.H1[(a3.H1.index >= ini) & (a3.H1.index < fin)]
    fechas, bid = leer_ticks(ini, fin)
    minutos = minutos_de_ticks(fechas, bid)
    primero = {(round(o, 2), round(h, 2), round(l, 2), round(c, 2)): bool(m)
               for o, h, l, c, m in minutos[['o', 'h', 'l', 'c', 'max_primero']].itertuples(index=False)}
    c = {'mes': mes, 'a': a, 'factor_b': factor_b, 'pm': 200.0, 'tope': None,
         'soportes': soportes_del_juego(mes, juego, velas)}
    params = r.construir_params(ACTIVO, a, factor_b, 200.0, None)
    ref = SobreTicks(c['soportes'], params, None)
    res_ref = ref.correr_ticks(bid)
    por_soporte = res_ref['soportes'].set_index('soporte')
    total_ref = por_soporte.cerrado_usd + por_soporte.abierto_usd
    fila = {'mes': mes, 'A': a, 'factor_B': factor_b, 'juego': juego, 'n_ticks': len(bid),
            'resultado_ticks': res_ref['resultado_usd'],
            'cerradas_ticks': int(res_ref['operaciones']['ts_cierre'].notna().sum())}
    for regla in REGLAS:
        if regla == 'oraculo':
            sim = Oraculo(c['soportes'], params, a3.MINUTOS, primero)
        else:
            sim = a3.simulador(c, clase=a3.Recorrido, regla=regla)
        res = sim.correr(velas, usar_minutos=True)
        total = res['soportes'].set_index('soporte')
        total = total.cerrado_usd + total.abierto_usd
        fila[regla] = res['resultado_usd']
        fila[f'cerradas_{regla}'] = int(res['operaciones']['ts_cierre'].notna().sum())
        fila[f'error_soportes_{regla}'] = float((total - total_ref).abs().sum())
    return fila


def simulacion(salida: Path):
    tareas = [(m, a, fb, j) for a, fb in PARAMETROS for m in MESES for j in ('mes0', 'mes1', 'historia')]
    t = pd.DataFrame(a3.en_paralelo(comparar, tareas))
    t.to_csv(salida / 'a3_ticks_simulacion.csv', index=False)
    resumen(t)


def resumen(t: pd.DataFrame):
    print('\nSuma de los casos (USD): 11 meses x 3 juegos de soportes por fila')
    cols = ['resultado_ticks', *REGLAS]
    print(t.groupby(['A', 'factor_B'])[cols].sum().round(0).to_string())
    print('\nOperaciones cerradas (suma)')
    print(t.groupby(['A', 'factor_B'])[['cerradas_ticks', *(f'cerradas_{x}' for x in REGLAS)]].sum().to_string())
    print('\nError de cada regla contra los ticks, por caso (USD)')
    filas = []
    for (a, fb), g in t.groupby(['A', 'factor_B']):
        for x in REGLAS:
            d = g[x] - g['resultado_ticks']
            filas.append({'A': a, 'factor_B': fb, 'regla': x, 'sesgo': d.mean(), 'error_abs': d.abs().mean(),
                          'error_por_soporte': g[f'error_soportes_{x}'].mean(),
                          'cerradas_menos_ticks': (g[f'cerradas_{x}'] - g['cerradas_ticks']).mean()})
    print(pd.DataFrame(filas).round(1).to_string(index=False))


if __name__ == '__main__':
    paso, carpeta_salida = sys.argv[1], Path(sys.argv[2])
    if len(sys.argv) > 3:  # pares `A/factor_B` separados por coma, ej. 2/0.35,5/0.5
        PARAMETROS = [tuple(float(x) for x in par.split('/')) for par in sys.argv[3].split(',')]
    carpeta_salida.mkdir(parents=True, exist_ok=True)
    {'verificar': verificar, 'orden': orden, 'simulacion': simulacion}[paso](carpeta_salida)
