"""
X5V5_ticks.py

Referencia con ticks para el motor de X5 v5 (`[X5V5-A3]`): ¿hasta qué `A` se le puede creer al motor?

El motor decide hora a hora y, solo cuando hace falta, baja a minutos de 4 precios. Los ticks son lo más fino que hay
(`Data_ticks/`, desde 2026-01-01), así que sirven de control: `MotorSobreTicks` corre la misma hipótesis (política,
`A`, `factor_B`, pérdida máxima y tope) sobre el camino de ticks. Entre dos ticks, si el precio baja, cada OE se compra
en su precio y cada stop se toca en el suyo (como `Simulador._bajar`). Spread 0 y precio Bid, como el motor.

Para no procesar los 3 millones de ticks de un mes uno por uno, se salta cada tick que no puede cambiar nada. Los
umbrales (`_umbrales`) incluyen todo lo que mueve una decisión: subir una OE o un stop, bajar hasta una OE, un stop o
la pérdida máxima, el cruce del precio donde el tope de OA se activa o se suelta, y el reemplazo de niveles que la
pausa de X1 o el rango dejaron pendiente. Con y sin atajo el resultado es el mismo (tests/test_x5v5_ticks.py).

Uso:
    caffeinate -i python scripts/X5V5_ticks.py comparar --activo BTCUSD --niveles grilla --n 180 --delta-h 24 --a 3
    caffeinate -i python scripts/X5V5_ticks.py comparar --activo BTCUSD --politica mi_modulo:fabrica --a 5
    caffeinate -i python scripts/X5V5_ticks.py medir --activo BTCUSD --salida X5/verificaciones_v5/A3
    python scripts/X5V5_ticks.py resumen X5/verificaciones_v5/A3/a3_casos.csv

`comparar` corre una hipótesis en minutos (como la corre el loop) y en ticks, mes a mes, y muestra la diferencia.
`--politica modulo:fabrica` carga una función sin argumentos que devuelve la política (`Estado -> Ajuste | None`).
"""

import argparse
import contextlib
import importlib
import io
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
import pandas as pd

import config as gc
import X4_v4_recolector as r
import X5V5_activos as activos
from X5V5_motor import Ajuste, Estado, Motor, Politica

EPS = 0.02  # holgura (USD) de los umbrales: procesar un tick de más no cambia nada, uno de menos sí
BLOQUE = 8192
ORIGEN = pd.Timestamp('2022-01-01')  # los relojes `Δ` cuentan horas desde aquí: no dependen de dónde parte la corrida
PROCESOS = 4  # con 5 años de minutos cada proceso ocupa cerca de 1 GB


# ─── Camino de ticks ─────────────────────────────────────────────────────────────────────────────

class MotorSobreTicks(Motor):
    """El `Motor` operando sobre ticks. Cada hora llama a la política con el mismo `Estado` que en minutos (sale de las
    velas H1, no de los ticks) y con su mismo reloj `Δ` si el motor lo tiene, recorre los ticks de esa hora y la anota
    igual.

    Donde faltan ticks se sube de nivel con la misma regla (hora > minuto > ticks): una hora sin ticks la procesa el motor
    de minutos (minutos solo si el orden dentro de la hora cambia el resultado y los hay; si no, la vela H1), y un
    minuto sin ticks pero con vela M1 se recorre como esa vela. Toda vela se recorre según su dirección (cierre mayor o
    igual que apertura: O-L-H-C; menor: O-H-L-C). `horas_sin_ticks` y `minutos_sin_ticks` cuentan cuántas veces pasó.
    Un minuto sin ticks y sin vela M1 no tiene nada que recorrer: el primer tick que sigue lo une con un salto."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.horas_sin_ticks = 0
        self.minutos_sin_ticks = 0

    def _umbrales(self, precio: float) -> tuple:
        """(U, N): un tick `q` puede cambiar algo solo si `q >= U` o `q <= N`. Entre los dos no hace nada.
        `precio` es el último precio visto (decide de qué lado del cruce del tope estamos)."""
        p = self.p
        paso = 1 / (p.min_lotaje * p.units)  # USD de precio por cada USD a lotaje mínimo
        paso_a, paso_b, perdida = p.a * paso, p.b * paso, p.perdida_max * paso
        subida, bajada = [], []

        lista = set(self.soportes)
        libres = [s for s in self.soportes if s not in self.oe and s not in self.oa]
        cupo, por_cupo, ponibles = None, 0.0, libres
        if p.tope is not None:
            cupo = self._cupo(self.valor_cuenta(precio))
            if len(self.oa) + len(self.oe) >= cupo:   # sin puesto: solo entra un libre que desplace a la OE más lejana
                base = min(self.oe, default=np.inf)
                ponibles = [s for s in libres if s > base]
        if ponibles:
            subida.append(ponibles[0] + paso_a)  # el libre más bajo es el primero en quedar a distancia A
        bajada.extend(self.oe)
        for pos in self.oa.values():
            subida.append(pos.stop + paso_b if pos.stop else pos.precio + paso_a)
            bajada.append(pos.stop if pos.stop else pos.precio - perdida)

        # Tope de OA: `cupo_oa` crece o cae con el valor de la cuenta, que es lineal en el precio. Con n OA el tope
        # manda (cupo <= n) mientras valor < (n + 1) * pérdida_max_del_lote / tope. Además las OE no pasan de cupo − n
        # (`[X5V5-W5]`): al bajar de n + OE sobra una y al subir a n + OE + 1 cabe otra.
        if p.tope is not None and self.oa:
            n = len(self.oa)
            k = p.perdida_max * (p.lote / p.min_lotaje)
            apertura = sum(pos.precio for pos in self.oa.values()) / n

            def cruce(c):   # precio en que el cupo llega a `c`
                return (c * k / p.tope - self.balance) / (n * self.L) + apertura

            critico = cruce(n + 1)
            (subida if precio < critico else bajada).append(critico)
            if self.oe:
                bajada.append(cruce(n + len(self.oe)))
            if libres:
                subida.append(cruce(max(cupo, n + len(self.oe)) + 1))

        # Reemplazo de niveles pendiente (OE que ya no están en la lista): `decidir_ordenes` lo frena con la pausa de
        # X1 o si ningún libre queda bajo el umbral (precio + saliente) / 2.
        salientes = sorted((s for s in self.oe if s not in lista), reverse=True)
        if salientes:
            media = paso_b / 2
            stops = [pos.stop for pos in self.oa.values() if pos.stop]
            if any(precio - s > media for s in stops):
                bajada.append(min(stops) + media)  # la pausa se suelta cuando el precio vuelve bajo el menor stop + B/2
            elif not libres:
                return -np.inf, np.inf  # se cancela en el próximo tick
            else:
                subida.append(2 * libres[0] - salientes[0])

        return (min(subida) - EPS if subida else np.inf), (max(bajada) + EPS if bajada else -np.inf)

    def correr_ticks(self, velas: pd.DataFrame, fechas: np.ndarray, bid: np.ndarray, atajo: bool = True) -> dict:
        """`velas`: H1 de la corrida (índice DateTime). `fechas`/`bid`: ticks ordenados, de la primera vela en adelante."""
        horas = velas.index.to_numpy()
        ini = np.searchsorted(fechas, horas, side='left')
        fin = np.searchsorted(fechas, horas + np.timedelta64(1, 'h'), side='left')
        columnas = velas[['Open', 'High', 'Low', 'Close']].to_numpy().tolist()
        ultimo = float(bid[0]) if len(bid) else float(columnas[0][0])  # último precio visto
        for ts, i, f, (o, h, l, c) in zip(velas.index, ini, fin, columnas):
            if self.politica is not None:
                self._politica(ts, o)  # con el reloj `Δ` del motor, igual que en `Motor.vela`
            if i < f:
                if self._maximo_previo is None or o > self._maximo_previo:
                    self._decidir(o, o)
                self._maximo_previo = h
                ultimo = self._recorrer_hora(ts, bid, fechas, int(i), int(f), ultimo, atajo, (o, h, l, c))
                self._anotar_cuenta(ts, c)
            else:
                self.horas_sin_ticks += 1
                r.Simulador.vela(self, ts, o, h, l, c)  # decide, baja a minutos si hace falta y anota la cuenta
                ultimo = c
            self._cerrar_hora(ts, h, l, c)
            if self.terminado:
                break
        return {**self.resultado(self._precio), 'horas_sin_ticks': self.horas_sin_ticks,
                'minutos_sin_ticks': self.minutos_sin_ticks}

    def _recorrer_hora(self, ts, bid: np.ndarray, fechas: np.ndarray, i: int, f: int, ultimo: float, atajo: bool,
                       vela: tuple) -> float:
        """Los ticks de la hora `ts` (`bid[i:f]`). Un minuto con vela M1 y sin ticks se recorre como esa vela."""
        tramo = self.minutos.por_hora.get(ts) if self.minutos is not None else None
        if tramo is None:
            return self._recorrer(ts, bid, i, f, ultimo, atajo)
        minutos = self.minutos.fechas[tramo[0]:tramo[1]]
        desde = np.searchsorted(fechas, minutos, side='left')
        huecos = np.flatnonzero(desde == np.searchsorted(fechas, minutos + np.timedelta64(1, 'm'), side='left'))
        if not huecos.size:
            return self._recorrer(ts, bid, i, f, ultimo, atajo)
        bloque = self.minutos.bloque(dict(zip(('Open', 'High', 'Low', 'Close'), vela)), ts).to_numpy()
        cursor = i
        for k in huecos:
            if desde[k] > cursor:
                ultimo = self._recorrer(ts, bid, cursor, int(desde[k]), ultimo, atajo)
                cursor = int(desde[k])
            self.minutos_sin_ticks += 1
            self._paso(ts, *bloque[k])
            ultimo = float(bloque[k][3])
        return self._recorrer(ts, bid, cursor, f, ultimo, atajo) if f > cursor else ultimo

    def _recorrer(self, ts, bid: np.ndarray, i: int, f: int, ultimo: float, atajo: bool) -> float:
        u, nivel = self._umbrales(ultimo)
        j = i
        while j < f:
            if atajo:
                while j < f:
                    tramo = bid[j:min(j + BLOQUE, f)]
                    golpes = np.flatnonzero((tramo >= u) | (tramo <= nivel))
                    if golpes.size:
                        j += int(golpes[0])
                        break
                    j += BLOQUE
                if j >= f:
                    break
            precio, previo = float(bid[j]), (ultimo if j == i else float(bid[j - 1]))
            if precio < previo:
                self._bajar(ts, previo, precio)
            else:
                self._punto(ts, precio)
            ultimo = precio
            u, nivel = self._umbrales(precio)
            j += 1
        return float(bid[f - 1])


# ─── Hipótesis de prueba ─────────────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Hipotesis:
    """Niveles y parámetros de una prueba. `modo`: 'grilla' (equidistante entre el mínimo y el máximo vistos), 'azar'
    (`n` precios al azar en ese rango) o 'cerca' (equidistante entre `frac` bajo el precio y `frac / 2` sobre él). Los
    niveles se regeneran cada `delta_h` horas, contadas desde `ORIGEN`."""
    nombre: str
    modo: str
    n: int
    delta_h: int
    a: float
    factor_b: float
    perdida_max: float
    frac: float = 0.1
    semilla: int = 0

    def politica(self) -> Politica:
        modo, n, delta, frac, semilla = self.modo, self.n, self.delta_h, self.frac, self.semilla

        def politica(e: Estado):
            horas = int((e.ts - ORIGEN) / pd.Timedelta(hours=1))
            if e.niveles and horas % delta:
                return None
            if modo == 'cerca':
                niveles = np.linspace(e.precio * (1 - frac), e.precio * (1 + frac / 2), n)
            elif modo == 'azar':
                niveles = np.random.default_rng([semilla, horas]).uniform(e.minimo, e.maximo, n)
            else:
                niveles = np.linspace(e.minimo, e.maximo, n)
            return Ajuste(niveles=niveles.tolist())

        return politica


# ─── Datos y un caso ─────────────────────────────────────────────────────────────────────────────

class Datos:
    """Velas H1, minutos y ticks de un activo. Los ticks se leen por periodo."""

    def __init__(self, activo: str):
        self.activo = activo
        self.ficha = activos.ficha_de(activo)
        with contextlib.redirect_stdout(io.StringIO()):
            self.h1, self.minutos = r.cargar_datos(activo)
        self.ruta_ticks = gc.CARPETA_DATA_TICKS / f'{activo}.parquet'

    def ticks(self, ini: pd.Timestamp, fin: pd.Timestamp) -> tuple:
        t = pd.read_parquet(self.ruta_ticks, columns=['DateTime', 'Bid'],
                            filters=[('DateTime', '>=', ini), ('DateTime', '<', fin)])
        return t['DateTime'].to_numpy(), t['Bid'].to_numpy(dtype=float)

    def periodos(self, desde: str | None = None, hasta: str | None = None) -> list:
        return periodos(self.ficha, desde, hasta, fin_de_ticks(self.activo))


def fin_de_ticks(activo: str) -> pd.Timestamp:
    """Primer instante después del último día con ticks de `activo`."""
    ultimo = pd.read_parquet(gc.CARPETA_DATA_TICKS / f'{activo}.parquet', columns=['DateTime'])['DateTime'].max()
    return ultimo.normalize() + pd.Timedelta(days=1)


def periodos(ficha: activos.Ficha, desde: str | None = None, hasta: str | None = None,
             fin_datos: pd.Timestamp | None = None) -> list:
    """[(nombre, ini, fin)] mes a mes dentro de los ticks: hasta el mes de `hasta` o, sin él, hasta `fin_datos` (el día del
    último tick, `fin_de_ticks`). No hay tramo apartado (`[X5V5-R1]`)."""
    if not desde and not ficha.ticks_desde:
        raise ValueError(f'La ficha de {ficha.activo} no tiene `ticks_desde` (el activo no tenía ticks al darlo de alta): '
                         'pon en su ficha la fecha del primer tick, o pasa `desde`')
    ini = pd.Timestamp(desde) if desde else pd.Timestamp(ficha.ticks_desde)
    if hasta:
        fin = pd.Timestamp(hasta) + pd.offsets.MonthBegin(1)
        fin = min(fin, fin_datos) if fin_datos is not None else fin
    elif fin_datos is not None:
        fin = fin_datos
    else:
        raise ValueError('falta `hasta` o `fin_datos`: sin tramo apartado, los ticks no traen un fin propio')
    salida = []
    for mes in pd.period_range(ini, fin - pd.Timedelta(days=1), freq='M'):
        salida.append((str(mes), max(mes.start_time, ini), min(mes.end_time.ceil('D'), fin)))
    return salida


def construir(motor_cls, datos: Datos, h: Hipotesis, ini: pd.Timestamp, politica=None):
    """Motor listo para correr desde `ini`, con la historia anterior sembrada (cierre, mínimo y máximo vistos)."""
    params = r.construir_params(datos.activo, h.a, h.factor_b, h.perdida_max, gc.tope_oa_fraccion(datos.activo),
                                limite_oe=gc.LIMITE_OE_ACTIVO)
    motor = motor_cls([], params, datos.minutos, politica or h.politica())
    previo = datos.h1[(datos.h1.index >= pd.Timestamp(datos.ficha.inicio)) & (datos.h1.index < ini)]
    motor.sembrar(float(previo['Close'].iloc[-1]), float(previo['Low'].min()), float(previo['High'].max()))
    return motor


def correr_caso(datos: Datos, h: Hipotesis, ini: pd.Timestamp, fin: pd.Timestamp, fechas, bid,
                fabrica_politica=None) -> dict:
    """Una hipótesis en un periodo: minutos (solo donde hace falta y siempre) y ticks."""
    velas = datos.h1[(datos.h1.index >= ini) & (datos.h1.index < fin)]
    fila = {**asdict(h), 'ini': ini, 'fin': fin, 'velas': len(velas), 'ticks': len(bid)}
    corridas = {
        'minutos': lambda: construir(Motor, datos, h, ini, fabrica_politica and fabrica_politica()).correr(velas),
        'minutos_siempre': lambda: construir(Motor, datos, h, ini, fabrica_politica and fabrica_politica()).correr(
            velas, usar_minutos=True),
        'ticks': lambda: construir(MotorSobreTicks, datos, h, ini, fabrica_politica and fabrica_politica()
                                   ).correr_ticks(velas, fechas, bid),
    }
    for nombre, correr in corridas.items():
        t0 = time.time()
        res = correr()
        fila.update({f'resultado_{nombre}': res['resultado_usd'],
                     f'cerradas_{nombre}': int(res['operaciones']['ts_cierre'].notna().sum()),
                     f'max_oa_{nombre}': res['max_oa'], f'tope_{nombre}': res['tope_activado'],
                     f'quemada_{nombre}': res['ts_quemado'] is not None, f'seg_{nombre}': time.time() - t0})
        if nombre == 'ticks':
            fila['horas_sin_ticks'] = res['horas_sin_ticks']
            fila['minutos_sin_ticks'] = res['minutos_sin_ticks']
    return fila


# ─── Comparar una hipótesis ──────────────────────────────────────────────────────────────────────

def comparar(datos: Datos, h: Hipotesis, desde=None, hasta=None, fabrica_politica=None) -> pd.DataFrame:
    filas = []
    for mes, ini, fin in datos.periodos(desde, hasta):
        fechas, bid = datos.ticks(ini, fin)
        filas.append({'mes': mes, **correr_caso(datos, h, ini, fin, fechas, bid, fabrica_politica)})
        f = filas[-1]
        print(f'  {mes}: minutos {f["resultado_minutos"]:>9.1f}  ticks {f["resultado_ticks"]:>9.1f}  '
              f'diferencia {f["resultado_minutos"] - f["resultado_ticks"]:>+8.1f}  '
              f'cerradas {f["cerradas_minutos"]}/{f["cerradas_ticks"]}  ({f["seg_ticks"]:.0f} s con ticks)'
              + (f'  [{f["horas_sin_ticks"]} horas sin ticks]' if f['horas_sin_ticks'] else '')
              + (f'  [{f["minutos_sin_ticks"]} minutos sin ticks]' if f['minutos_sin_ticks'] else ''), flush=True)
    return pd.DataFrame(filas)


# ─── Medición de `[X5V5-A3]` ─────────────────────────────────────────────────────────────────────

A_GRILLA = (1.0, 2.0, 3.0, 4.0, 5.0, 7.0, 10.0, 15.0)
HIPOTESIS_POR_A = 5


def familia(activo: str, por_a: int = HIPOTESIS_POR_A) -> list:
    """Hipótesis de prueba: por cada `A`, la de la demo (grilla de 180 niveles cada 24 horas, `factor_B` 0,5, pérdida
    máxima de `config.py`) y `por_a - 1` más con niveles, reloj, `factor_B` y pérdida máxima al azar (semilla fija)."""
    perdida_demo = float(gc.PERDIDA_MAX[activo])
    hipotesis = []
    for a in A_GRILLA:
        hipotesis.append(Hipotesis(f'demo_A{a:g}', 'grilla', 180, 24, a, 0.5, perdida_demo))
        rng = random.Random(f'a3|{activo}|{a}')
        for k in range(1, por_a):
            modo = rng.choice(['grilla', 'azar', 'cerca'])
            hipotesis.append(Hipotesis(
                f'{modo}_A{a:g}_{k}', modo, rng.choice([60, 120, 180, 300]), rng.choice([24, 72, 168]), a,
                rng.choice([0.2, 0.35, 0.5, 0.7]), rng.choice([perdida_demo * 0.6, perdida_demo, perdida_demo * 1.6]),
                frac=rng.choice([0.05, 0.1, 0.2]), semilla=rng.randrange(10 ** 6)))
    return hipotesis


_DATOS = None


def _iniciar(activo: str):
    global _DATOS
    _DATOS = Datos(activo)


def _tarea(args) -> list:
    mes, ini, fin, hipotesis = args
    fechas, bid = _DATOS.ticks(ini, fin)
    return [{'mes': mes, **correr_caso(_DATOS, h, ini, fin, fechas, bid)} for h in hipotesis]


def medir(activo: str, salida: Path, por_a: int = HIPOTESIS_POR_A, desde=None, hasta=None, procesos: int = PROCESOS):
    salida.mkdir(parents=True, exist_ok=True)
    hipotesis = familia(activo, por_a)
    trozos = [hipotesis[i:i + 4] for i in range(0, len(hipotesis), 4)]
    tareas = [(mes, ini, fin, t) for mes, ini, fin in periodos(activos.ficha_de(activo), desde, hasta, fin_de_ticks(activo)) for t in trozos]
    print(f'{len(hipotesis)} hipótesis x {len(tareas) // len(trozos)} meses = {len(hipotesis) * len(tareas) // len(trozos)} '
          f'casos, {procesos} procesos', flush=True)
    filas, t0 = [], time.time()
    with ProcessPoolExecutor(procesos, initializer=_iniciar, initargs=(activo,)) as ex:
        for i, parte in enumerate(ex.map(_tarea, tareas), 1):
            filas.extend(parte)
            pd.DataFrame(filas).to_csv(salida / 'a3_casos.csv', index=False)
            resto = (time.time() - t0) / i * (len(tareas) - i)
            print(f'  {i}/{len(tareas)} tareas, quedan {resto / 60:.0f} min', flush=True)
    resumen(salida / 'a3_casos.csv')


# ─── Resumen ─────────────────────────────────────────────────────────────────────────────────────

# Criterio para fijar el `A` mínimo (se fijó antes de ver los datos): el menor `A0` de la grilla tal que, con las
# hipótesis de `A >= A0`, (1) el orden de su resultado total (suma de los meses) es casi el de los ticks, (2) ningún par
# con una diferencia en ticks de 50 USD por mes o más queda al revés en minutos y (3) elegir la mejor en minutos no
# cuesta más de 50 USD por mes contra la mejor en ticks. Vale para `A0` y para todo `A0` mayor.
SPEARMAN_MIN = 0.95
BRECHA_USD_MES = 50.0


def _evaluar(g: pd.DataFrame, meses: int, col_minutos: str) -> dict:
    total = g.groupby('nombre')[[col_minutos, 'resultado_ticks']].sum()
    m, t = total[col_minutos], total['resultado_ticks']
    rho = m.rank().corr(t.rank())
    brecha = BRECHA_USD_MES * meses
    dt = t.to_numpy()[:, None] - t.to_numpy()[None, :]
    dm = m.to_numpy()[:, None] - m.to_numpy()[None, :]
    pares = int((np.abs(dt) >= brecha).sum() // 2)
    invertidos = int(((np.abs(dt) >= brecha) & (dt * dm < 0)).sum() // 2)
    arrepentimiento = (t.max() - t[m.idxmax()]) / meses
    return {'hipotesis': len(total), 'spearman': rho, 'pares_con_brecha': pares, 'pares_invertidos': invertidos,
            'arrepentimiento_usd_mes': arrepentimiento,
            'cumple': bool(rho >= SPEARMAN_MIN and invertidos == 0 and arrepentimiento <= BRECHA_USD_MES)}


def resumen(csv: Path, col_minutos: str = 'resultado_minutos'):
    t = pd.read_csv(csv)
    meses = t['mes'].nunique()
    t['error'] = t[col_minutos] - t['resultado_ticks']
    print(f'{len(t)} casos: {t["nombre"].nunique()} hipótesis x {meses} meses ({col_minutos} contra ticks)')
    print('\nError por caso (USD; positivo = el motor gana de más), por `A`')
    por_a = t.groupby('a').agg(casos=('error', 'size'), sesgo=('error', 'mean'), error_abs=('error', lambda e: e.abs().mean()),
                               resultado_ticks=('resultado_ticks', 'mean'),
                               cerradas_minutos=('cerradas_minutos', 'sum'), cerradas_ticks=('cerradas_ticks', 'sum'))
    por_a['cerradas_dif'] = por_a['cerradas_minutos'] - por_a['cerradas_ticks']
    print(por_a.drop(columns='cerradas_minutos').round(1).to_string())
    demo = t[t['nombre'].str.startswith('demo_')].groupby('a')[[col_minutos, 'resultado_ticks']].sum()
    if len(demo) > 1:
        demo['orden_minutos'] = demo[col_minutos].rank(ascending=False).astype(int)
        demo['orden_ticks'] = demo['resultado_ticks'].rank(ascending=False).astype(int)
        print('\nLa hipótesis de la demo (suma de los meses) para cada `A`')
        print(demo.round(0).to_string())
    print('\nOrden entre hipótesis con `A >= A0`')
    filas = [{'A0': a0, **_evaluar(t[t['a'] >= a0], meses, col_minutos)} for a0 in sorted(t['a'].unique())]
    ev = pd.DataFrame(filas)
    print(ev.round(3).to_string(index=False))
    ok = [a0 for a0 in ev['A0'] if ev.loc[ev['A0'] >= a0, 'cumple'].all()]
    print(f'\nA mínimo que cumple el criterio (y todo A mayor): {min(ok) if ok else "ninguno de la grilla"}')
    for col in ('minutos_siempre',):
        if f'resultado_{col}' in t:
            d = (t['resultado_minutos'] - t[f'resultado_{col}']).abs()
            print(f'Minutos solo donde hace falta contra minutos siempre: {int((d > 0.005).sum())} de {len(t)} casos distintos')
    return ev


# ─── Línea de comandos ───────────────────────────────────────────────────────────────────────────

def _hipotesis_de_args(args) -> Hipotesis:
    return Hipotesis(args.politica or 'prueba', args.niveles, args.n, args.delta_h, args.a, args.factor_b, args.perdida_max,
                     args.frac, args.semilla)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description='Motor de X5 v5 contra ticks')
    sub = parser.add_subparsers(dest='orden', required=True)

    c = sub.add_parser('comparar', help='una hipótesis en minutos y en ticks, mes a mes')
    c.add_argument('--activo', default='BTCUSD')
    c.add_argument('--politica', help='modulo:fabrica (función sin argumentos que devuelve la política)')
    c.add_argument('--niveles', default='grilla', choices=['grilla', 'azar', 'cerca'])
    c.add_argument('--n', type=int, default=180)
    c.add_argument('--delta-h', type=int, default=24)
    c.add_argument('--frac', type=float, default=0.1)
    c.add_argument('--semilla', type=int, default=0)
    c.add_argument('--a', type=float, default=3.0)
    c.add_argument('--factor-b', type=float, default=0.5)
    c.add_argument('--perdida-max', type=float, default=None, help='por defecto la de config.py')
    c.add_argument('--desde', help='primer mes, ej. 2026-03')
    c.add_argument('--hasta', help='último mes, ej. 2026-03')

    m = sub.add_parser('medir', help='la medición de [X5V5-A3]: una familia de hipótesis en todos los meses')
    m.add_argument('--activo', default='BTCUSD')
    m.add_argument('--salida', type=Path, default=Path('X5/verificaciones_v5/A3'))
    m.add_argument('--por-a', type=int, default=HIPOTESIS_POR_A)
    m.add_argument('--desde')
    m.add_argument('--hasta')
    m.add_argument('--procesos', type=int, default=PROCESOS)

    s = sub.add_parser('resumen', help='vuelve a calcular el resumen de un a3_casos.csv')
    s.add_argument('csv', type=Path)
    s.add_argument('--col-minutos', default='resultado_minutos')

    args = parser.parse_args(argv)
    if args.orden == 'comparar':
        if args.perdida_max is None:
            args.perdida_max = float(gc.PERDIDA_MAX[args.activo])
        fabrica = None
        if args.politica:
            modulo, nombre = args.politica.split(':')
            fabrica = getattr(importlib.import_module(modulo), nombre)
        t = comparar(Datos(args.activo), _hipotesis_de_args(args), args.desde, args.hasta, fabrica)
        d = t['resultado_minutos'] - t['resultado_ticks']
        print(f'Suma: minutos {t["resultado_minutos"].sum():.1f}, ticks {t["resultado_ticks"].sum():.1f}, '
              f'diferencia {d.sum():+.1f} (error absoluto medio por mes {d.abs().mean():.1f})')
    elif args.orden == 'medir':
        medir(args.activo, args.salida, args.por_a, args.desde, args.hasta, args.procesos)
    else:
        resumen(args.csv, args.col_minutos)
    return 0


if __name__ == '__main__':
    sys.exit(main())
