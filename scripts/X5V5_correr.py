"""
X5V5_correr.py

Corre una hipótesis de X5 v5 sobre todo el periodo y guarda lo necesario para reconstruirla (`[X5V5-B2]`).

    caffeinate -i python scripts/X5V5_correr.py --activo BTCUSD --hipotesis H000
    caffeinate -i python scripts/X5V5_correr.py --activo BTCUSD --hipotesis H002 --reanalizar   # sin correr: rehace analisis.json

Qué hace: carga la hipótesis y la sella (`X5V5_hipotesis`), parte con una cuenta de 3.000 USD y los valores `inicial` que
declara, y corre su política (con la guardia de límites) en el motor (`X5V5_motor`, con el `Reloj` de su `delta_h`) sobre
todas las velas H1 desde el inicio de la ficha hasta la última que haya. La cuenta sigue de corrido hasta el final: el
tramo reservado no la reinicia. El tope de OA sale del `nivel_riesgo` de la hipótesis, no de `config.py`.

Qué se guarda, en `resources/x5/v5/{ACTIVO}/{H}/` (fuera de git):
  - `corrida.json`: todo lo que identifica la corrida: hipótesis declarada y su huella, parámetros de partida, semillas,
    versión del código, huella de los datos, y la huella de cada archivo de la carpeta.
  - `curva.parquet`: una fila por vela H1: valor de la cuenta, saldo, resultado flotante, caída desde el máximo (con los
    3.000 iniciales dentro), OA y OE, precio de cierre, exposición (OA × precio de cierre × unidades) y los `a`,
    `factor_b` y `perdida_max` vigentes.
  - `actualizaciones.parquet`: una fila por actualización de niveles: hora prevista y efectiva, `delta_h`, si cambió algo,
    los niveles puestos y cuántos quedaron en O0, OE y OA, y por qué cada O0 no es OE.
  - `eventos.parquet`: las compras (OE → OA) y los cierres (OA → OC, con su motivo y ganancia); `operacion` une la compra
    con su cierre. Lo que el simulador no anota (poner y sacar OE) no está.
  - `corridas.parquet` y `analisis.json` (solo con variantes, `[X5V5-B5]`): una fila por corrida y las conclusiones de la
    hipótesis; en ellas, la confiabilidad de la combinación ganadora (`[X5V5-C3]`).
  - `reservado/`: las mismas tres tablas con lo que cae desde `reservado_desde` de la ficha, más `estado.json` con el
    resultado final de toda la cuenta. Con variantes trae además `corridas_reservado.parquet`: una fila por corrida con
    su valor al partir el tramo, su valor final y su peor caída ahí (`[X5V5-G4]`; lo lee `X5V5_brecha.py`). Lo que
    formula hipótesis no abre esa carpeta. Esta orden tampoco imprime nada de él.
  - `ejecucion.json`: hora, duración y versiones. Es lo único que cambia entre dos corridas iguales.

Una corrida se arma en `.{H}.corriendo/` y se renombra a `{H}/` recién cuando está completa, así que una corrida cortada
a la mitad no queda como buena. Una corrida que ya existe no se repite (los datos pueden haber cambiado: la siguiente
hipótesis toma los nuevos). Un error técnico no deja carpeta de corrida: queda en `{ACTIVO}/errores/{H}_{fecha}.json`,
aparte de los malos resultados, que son corridas completas.
"""

import os

# Antes de cargar numpy. Con `fork`, un hijo que usa álgebra lineal pesada (ajustar una RLM sobre 40.000 filas, por
# ejemplo) se cae con un segmentation fault en la Accelerate de Apple si ésta puede usar varios hilos (`[X5V5-D7]`).
os.environ.setdefault('VECLIB_MAXIMUM_THREADS', '1')

import argparse
import hashlib
import json
import math
import multiprocessing
import platform
import shutil
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

import config as gc
import X4_v4_recolector as r
import X5V4_recolectar as recolector
import X5V5_activos as activos
import X5V5_estado as estado
import X5V5_hipotesis as hip
import X5V5_metricas as met
import X5V5_motor as motor
import X5V5_sesion as sesion

CURVA = ['ts', 'saldo', 'valor', 'flotante', 'caida', 'n_oa', 'n_oe', 'precio', 'exposicion_usd', 'a', 'factor_b',
         'perdida_max']
MOTIVOS_O0 = ('tope_oa', 'pausa_x1', 'sobre_el_precio', 'distancia_menor_a_A', 'otro')
TABLAS = {'curva': 'ts', 'actualizaciones': 'ts_efectiva', 'eventos': 'ts'}  # tabla -> columna con la que se parte


def tope_de(nivel_riesgo: int) -> float:
    """La misma recta de `config.py` (`TOPE_OA_FRACCION`): nivel 0 -> 0,5 y nivel 100 -> 4,0."""
    return 0.5 + 3.5 * nivel_riesgo / 100


class Grabador(motor.Motor):
    """El `Motor` más lo que la corrida guarda y el simulador no lleva: la exposición de cada hora y los niveles que se
    pusieron en cada cambio."""

    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self.horas: list = []
        self.niveles_puestos: dict = {}

    def _aplicar(self, ajuste, ts, apertura: float):
        antes = self.soportes
        super()._aplicar(ajuste, ts, apertura)
        if self.soportes != antes:
            self.niveles_puestos[ts] = tuple(self.soportes)

    def _cerrar_hora(self, ts, maximo: float, minimo: float, cierre: float):
        super()._cerrar_hora(ts, maximo, minimo, cierre)  # si la cuenta se quemó, ya cerró las OA y reescribió la curva
        _, saldo, valor, n_oa, n_oe = self.curva[-1]
        self.horas.append((ts, saldo, valor, valor - saldo, 1 - valor / self._valor_maximo, n_oa, n_oe, cierre,
                           n_oa * cierre * self.L, self.p.a, self.factor_b, self.p.perdida_max))


# ─── Tablas ──────────────────────────────────────────────────────────────────────────────────────

def tabla_curva(horas: list) -> pd.DataFrame:
    df = pd.DataFrame(horas, columns=CURVA)
    df['ts'] = pd.to_datetime(df['ts'])
    return df.astype({'n_oa': 'int64', 'n_oe': 'int64'})


def tabla_actualizaciones(sim: Grabador) -> pd.DataFrame:
    registro = {x['ts']: x for x in sim.registro_niveles}
    filas = []
    for a in sim.actualizaciones:
        ts = a['ts_efectiva']
        reg = registro[ts] if a['cambio'] else None
        filas.append({
            'ts_prevista': a['ts_prevista'], 'ts_efectiva': ts, 'delta_h': float(a['delta_h']), 'cambio': a['cambio'],
            'n_niveles': a['niveles'], 'niveles': list(sim.niveles_puestos[ts]) if reg else None,
            'o0': reg['o0'] if reg else None, 'oe': reg['oe'] if reg else None, 'oa': reg['oa'] if reg else None,
            **{k: reg['motivos_o0'].get(k, 0) if reg else None for k in MOTIVOS_O0}})
    columnas = ['ts_prevista', 'ts_efectiva', 'delta_h', 'cambio', 'n_niveles', 'niveles', 'o0', 'oe', 'oa', *MOTIVOS_O0]
    df = pd.DataFrame(filas, columns=columnas)
    for c in ('ts_prevista', 'ts_efectiva'):
        df[c] = pd.to_datetime(df[c])
    enteros = ['n_niveles', 'o0', 'oe', 'oa', *MOTIVOS_O0]
    return df.astype({**{c: 'Int64' for c in enteros}, 'cambio': 'bool', 'delta_h': 'float64'})


def tabla_eventos(operaciones: pd.DataFrame, L: float) -> pd.DataFrame:
    """Una fila por compra y una por cierre, ordenadas por hora (a igual hora, primero las compras). `operacion` es la
    fila de `operaciones` del simulador: une cada compra con su cierre."""
    op = operaciones.reset_index(drop=True).rename_axis('operacion').reset_index()
    cerradas = op[op['ts_cierre'].notna()]
    compras = pd.DataFrame({'ts': op['ts_apertura'], 'evento': 'compra', 'operacion': op['operacion'],
                            'soporte': op['soporte'], 'precio': op['precio_apertura'], 'motivo': None,
                            'ganancia_usd': float('nan'), 'en_salto_multiple': op['en_salto_multiple']})
    cierres = pd.DataFrame({'ts': cerradas['ts_cierre'], 'evento': 'cierre', 'operacion': cerradas['operacion'],
                            'soporte': cerradas['soporte'], 'precio': cerradas['precio_cierre'],
                            'motivo': cerradas['motivo'],
                            'ganancia_usd': (cerradas['precio_cierre'] - cerradas['precio_apertura']) * L,
                            'en_salto_multiple': cerradas['en_salto_multiple']})
    df = pd.concat([compras, cierres], ignore_index=True)
    df['ts'] = pd.to_datetime(df['ts'])
    df = df.astype({'operacion': 'int64', 'soporte': 'float64', 'precio': 'float64', 'ganancia_usd': 'float64',
                    'en_salto_multiple': 'bool'})
    return df.sort_values('ts', kind='stable', ignore_index=True)


def partir(tabla: pd.DataFrame, columna: str, corte: pd.Timestamp) -> tuple:
    """(lo anterior a `corte`, el resto), por la hora de `columna`."""
    antes = (tabla[columna] < corte).to_numpy()
    return tabla[antes].reset_index(drop=True), tabla[~antes].reset_index(drop=True)


# ─── Variantes: todas las corridas de la hipótesis (`[X5V5-B5]`) ──────────────────────────────────

_CTX: dict = {}   # lo que heredan los procesos de la pool (fork): hipótesis, plan, datos, corte y carpeta de corridas


def sesion_de(activo: str, velas: pd.DataFrame) -> tuple:
    """(aperturas, velas fuera de la sesión regular) del activo (`[X5V5-F2]`). Un activo 24/7 no tiene ni una cosa ni la otra."""
    ficha = activos.ficha_de(activo)
    if ficha.opera != 'sesion':
        return None, frozenset()
    if ficha.sesion is None:
        raise ValueError(f'{activo} opera por sesión y su ficha no trae `sesion` (zona, apertura y cierre de la sesión regular)')
    return (sesion.aperturas(velas.index, ficha.sesion),
            frozenset(velas.index[~sesion.en_sesion(velas.index, ficha.sesion)]))


def _armar(cargada: hip.Cargada, valores: hip.Combinacion, datos: tuple) -> tuple:
    """(Grabador listo para correr, parámetros, declaración con los valores de esta corrida)."""
    velas, minutos, mercado = datos
    decl = hip.fijar(cargada.declaracion, valores)
    reglas = decl['reglas']
    params = r.construir_params(cargada.activo, reglas['a']['inicial'], reglas['factor_b']['inicial'],
                                reglas['perdida_max']['inicial'], tope_de(decl['nivel_riesgo']))
    aperturas, fuera = sesion_de(cargada.activo, velas)
    sim = Grabador([], params, minutos, hip.vigilar(hip.politica_de(cargada, valores), decl), mercado,
                   motor.Reloj(reglas['delta_h']['inicial'], aperturas), fuera_de_sesion=fuera)
    return sim, params, decl


def _tablas(sim: Grabador, res: dict, corte: pd.Timestamp) -> tuple:
    """({tabla: lo anterior al corte}, {tabla: el resto})."""
    tablas = {'curva': tabla_curva(sim.horas), 'actualizaciones': tabla_actualizaciones(sim),
              'eventos': tabla_eventos(res['operaciones'], sim.L)}
    aprendizaje, reservado = {}, {}
    for nombre, columna in TABLAS.items():
        aprendizaje[nombre], reservado[nombre] = partir(tablas[nombre], columna, corte)
    return aprendizaje, reservado


def _metricas(activo: str, aprendizaje: dict, res: dict, corte: pd.Timestamp, params, decl: dict) -> dict:
    """Las mismas métricas que `X5V5_metricas.de_corrida` saca de lo guardado: solo el tramo de aprendizaje."""
    quemada = res['ts_quemado'] is not None and res['ts_quemado'] < corte
    return met.de_tablas(activo, aprendizaje['curva'], aprendizaje['eventos'], capital=params.capital,
                         nivel_riesgo=decl['nivel_riesgo'], quemada=quemada)


def _ruta_corrida(runs: Path, indice: int) -> Path:
    return runs / f'{indice:05d}.json'


def _una(indice: int) -> None:
    """Corre una corrida del plan y deja sus métricas de aprendizaje en un archivo (así una corrida cortada retoma)."""
    c = _CTX['plan'][indice]
    cargada, datos, corte = _CTX['cargada'], _CTX['datos'], _CTX['corte']
    sim, params, decl = _armar(cargada, c.valores, datos)
    res = sim.correr(datos[0])
    aprendizaje, reservado = _tablas(sim, res, corte)
    m = _metricas(cargada.activo, aprendizaje, res, corte, params, decl)
    fila = {'indice': c.indice, 'combinacion': c.combinacion, 'j': c.j, **asdict(c.valores),
            'puntaje': m['puntaje'], 'valor_final': m['valor_final'], 'resultado': m['resultado'],
            'peor_caida': m['peor_caida'], 'compras': m['compras'], 'max_oa': m['max_oa'], 'quemada': m['quemada'],
            'por_anio': {str(a): x for a, x in m['por_anio'].items()},
            # Del tramo final solo lo que `X5V5_brecha.py` necesita; va a `reservado/`, no a `corridas.parquet` (`[X5V5-G4]`).
            'reservado': met.tramo_final(float(aprendizaje['curva']['valor'].iloc[-1]), reservado['curva'])}
    ruta = _ruta_corrida(_CTX['runs'], indice)
    tmp = ruta.with_suffix('.tmp')
    tmp.write_text(_json(fila), encoding='utf-8')
    os.replace(tmp, ruta)


def _correr_plan(tmp: Path, cargada: hip.Cargada, plan: list, datos: tuple, corte: pd.Timestamp, procesos: int) -> pd.DataFrame:
    """Corre las corridas que faltan (en paralelo si `procesos` > 1) y devuelve una fila por corrida."""
    runs = tmp / 'runs'
    runs.mkdir(exist_ok=True)
    _CTX.update(cargada=cargada, plan=plan, datos=datos, corte=corte, runs=runs)
    pendientes = [c.indice for c in plan if not _ruta_corrida(runs, c.indice).exists()]
    hechas_antes = len(plan) - len(pendientes)
    decl = cargada.declaracion
    print(f'{cargada.activo} {cargada.id}: {len(plan)} corridas ({hip.n_combinaciones(decl)} combinaciones x '
          f'{hip.semillas_por_combinacion(decl)} semillas); ya hechas {hechas_antes}; procesos {procesos}', flush=True)

    t0 = ultimo = time.time()
    hechas = 0

    def avanzar():
        nonlocal hechas, ultimo
        hechas += 1
        ahora = time.time()
        if hechas == len(pendientes) or ahora - ultimo >= 10:
            ultimo = ahora
            faltan = (ahora - t0) / hechas * (len(pendientes) - hechas)
            print(f'  {hechas_antes + hechas}/{len(plan)} corridas, faltan unos {faltan / 60:.0f} min', flush=True)

    if procesos <= 1 or len(pendientes) <= 1:
        for i in pendientes:
            _una(i)
            avanzar()
    else:
        with ProcessPoolExecutor(max_workers=min(procesos, len(pendientes)),
                                 mp_context=multiprocessing.get_context('fork')) as pool:
            futuros = [pool.submit(_una, i) for i in pendientes]
            try:
                for f in as_completed(futuros):
                    f.result()
                    avanzar()
            except BaseException:
                for f in futuros:
                    f.cancel()
                raise
    return _leer_corridas(runs, plan)


def _leer_reservado(runs: Path, plan: list) -> pd.DataFrame:
    """Una fila por corrida con lo que dejó su tramo final (`[X5V5-G4]`): va a `reservado/corridas_reservado.parquet`."""
    filas = []
    for c in plan:
        f = json.loads(_ruta_corrida(runs, c.indice).read_text(encoding='utf-8'))
        filas.append({'indice': f['indice'], 'combinacion': f['combinacion'], 'semilla': f['semilla'], **f['reservado']})
    return pd.DataFrame(filas).astype({'indice': 'int64', 'combinacion': 'int64', 'semilla': 'Int64', 'base': 'float64',
                                       'valor_final': 'float64', 'peor_caida': 'float64', 'quemada': 'bool'})


def _leer_corridas(runs: Path, plan: list) -> pd.DataFrame:
    filas = [json.loads(_ruta_corrida(runs, c.indice).read_text(encoding='utf-8')) for c in plan]
    por_anio = [f.pop('por_anio') for f in filas]
    for f in filas:
        f.pop('reservado')   # el tramo final no entra a `corridas.parquet`: de ahí lee el análisis y todo lo que ve el loop
    df = pd.DataFrame(filas)
    for a in sorted({a for d in por_anio for a in d}, key=int):
        df[f'res_{a}'] = [d.get(a, float('nan')) for d in por_anio]
    return df.astype({'indice': 'int64', 'combinacion': 'int64', 'j': 'int64', 'n': 'float64', 'a': 'float64',
                      'factor_b': 'float64', 'perdida_max': 'float64', 'delta_h': 'float64', 'd': 'string',
                      'semilla': 'Int64', 'compras': 'int64', 'max_oa': 'int64', 'quemada': 'bool'})


def _python(x):
    """Un valor de pandas o numpy como valor de Python (para el JSON); NA pasa a None."""
    if x is None or x is pd.NA or (isinstance(x, float) and math.isnan(x)):
        return None
    return x.item() if hasattr(x, 'item') else x


def _confiabilidad_de(corridas: pd.DataFrame, comb: pd.DataFrame, g: int, opciones_de, tol: float) -> dict | None:
    """El KPI de la combinación ganadora (`[X5V5-C3]`): su confiabilidad (`X5V5_metricas.confiabilidad`), el promedio y el
    desvío de su valor final y de su peor caída, y cuánto se separa de la segunda combinación (en errores estándar).
    None si sus semillas no alcanzan para medir un desvío (una sola corrida por combinación)."""
    de = lambda i: corridas[corridas['combinacion'] == i]
    kpi = met.confiabilidad(de(g)['puntaje'], tol)
    if kpi is None:
        return None
    segunda = None
    otras = comb['puntaje'].drop(g).sort_values(ascending=False, kind='stable')
    if len(otras):
        s = int(otras.index[0])
        kpi_s = met.confiabilidad(de(s)['puntaje'], tol)
        segunda = {'combinacion': s, 'opciones': opciones_de(s), 'n': kpi_s['n'], 'promedio': kpi_s['promedio'],
                   'ee': kpi_s['ee'], 'separacion': met.separacion(kpi, kpi_s)}
    return {'tol': float(tol), 'combinacion': g, 'opciones': opciones_de(g),
            'ganadora': {**kpi, 'valor_final': met.resumen_semillas(de(g)['valor_final']),
                         'peor_caida': met.resumen_semillas(de(g)['peor_caida'])},
            'segunda': segunda}


def _puntaje_por_semilla(corridas: pd.DataFrame, ficha) -> list:
    return [met.puntaje(v, c, met.CAPITAL, ficha.peso_valor, ficha.peso_caida)
            for v, c in zip(corridas['valor_final'], corridas['peor_caida'])]


def analizar(corridas: pd.DataFrame, declaracion: dict, ficha) -> dict:
    """Las conclusiones de una hipótesis con variantes: cuál combinación gana (por su puntaje: el promedio de sus semillas
    menos el descuento por dispersión, `X5V5_metricas.objetivos`, con los pesos de `ficha`), qué
    decisión mueve el resultado (puntaje promedio por opción), cuánto se mueve el puntaje solo por la semilla y qué tan
    confiable es el promedio de la ganadora (`tol_confiabilidad` de la ficha). Usa solo el tramo de aprendizaje."""
    tol = ficha.tol_confiabilidad
    corridas = corridas.assign(puntaje=_puntaje_por_semilla(corridas, ficha))
    decisiones = list(hip.DECISIONES)
    k = hip.semillas_por_combinacion(declaracion)
    por = corridas.groupby('combinacion')
    comb = por[decisiones].first()
    comb['puntaje_promedio'] = por['puntaje'].mean()
    comb['puntaje_desvio'] = por['puntaje'].std(ddof=1).fillna(0.0) if k > 1 else 0.0
    comb['puntaje'] = [met.objetivos(g['valor_final'], g['peor_caida'], met.CAPITAL, ficha.peso_valor, ficha.peso_caida,
                                     ficha.peso_error)['puntaje'] for _, g in por]
    comb['quemadas'] = por['quemada'].mean()
    comb['valor_final_promedio'] = por['valor_final'].mean()
    comb['peor_caida_promedio'] = por['peor_caida'].mean()

    def opciones_de(i):
        return {d: _python(comb.loc[i, d]) for d in decisiones}

    def ficha(i):
        return {'combinacion': int(i), 'opciones': opciones_de(i),
                **{c: float(comb.loc[i, c]) for c in ('puntaje', 'puntaje_promedio', 'puntaje_desvio', 'quemadas',
                                                      'valor_final_promedio', 'peor_caida_promedio')}}

    g = int(comb['puntaje'].idxmax())
    de_g = corridas[corridas['combinacion'] == g]
    media = float(comb.loc[g, 'puntaje_promedio'])
    guardada = de_g.loc[(de_g['puntaje'] - media).abs().idxmin()]

    media_total = float(corridas['puntaje'].mean())
    efecto = {}
    for d, opciones in hip.opciones_de(declaracion).items():
        if len(opciones) < 2:
            continue
        filas = []
        for o in opciones:
            en_corridas = corridas[d] == o
            en_comb = comb[d] == o
            filas.append({'opcion': o, 'puntaje_promedio': float(corridas.loc[en_corridas, 'puntaje'].mean()),
                          'diferencia_con_el_promedio': float(corridas.loc[en_corridas, 'puntaje'].mean() - media_total),
                          'mejor_combinacion': float(comb.loc[en_comb, 'puntaje'].max()),
                          'corridas': int(en_corridas.sum()), 'quemadas': float(corridas.loc[en_corridas, 'quemada'].mean())})
        efecto[d] = filas

    semilla = None
    if k > 1:
        dentro = float(por['puntaje'].var(ddof=0).mean())
        total = float(corridas['puntaje'].var(ddof=0))
        semilla = {'desvio_dentro_de_una_combinacion': math.sqrt(dentro),
                   'parte_de_la_varianza': dentro / total if total > 0 else 0.0}

    return {
        'corridas': int(len(corridas)), 'combinaciones': int(len(comb)), 'semillas_por_combinacion': k,
        'puntaje_promedio_de_todas': media_total,
        'ganadora': {**ficha(g), 'corrida_guardada': int(guardada['indice']), 'semilla_guardada': _python(guardada['semilla']),
                     'puntaje_guardada': float(guardada['puntaje'])},
        'efecto_por_decision': efecto,
        'semilla': semilla,
        'confiabilidad': _confiabilidad_de(corridas, comb, g, opciones_de, tol),
        'mejores': [ficha(i) for i in comb['puntaje'].sort_values(ascending=False, kind='stable').index[:10]],
    }


def resumen_analisis(a: dict) -> str:
    g = a['ganadora']
    lineas = [f'Ganadora (combinación {g["combinacion"]}): ' + ', '.join(f'{d}={o}' for d, o in g['opciones'].items() if o is not None)
              + f' -> puntaje {g["puntaje"]:.3f} (promedio por semilla {g["puntaje_promedio"]:.3f}, desvío entre semillas {g["puntaje_desvio"]:.3f}, '
              f'{g["quemadas"]:.0%} quemadas)']
    for d, filas in a['efecto_por_decision'].items():
        lineas.append(f'  {d}: ' + ' | '.join(f'{f["opcion"]} -> {f["puntaje_promedio"]:.3f}' for f in filas))
    if a['semilla']:
        lineas.append(f'  la semilla explica el {a["semilla"]["parte_de_la_varianza"]:.0%} de la varianza del puntaje')
    c = a['confiabilidad']
    if c:
        k = c['ganadora']
        lineas.append(f'  confiabilidad {k["confiabilidad"]:.0%} (promedio {k["promedio"]:.3f}, desvío {k["desvio"]:.3f}, '
                      f'EE {k["ee"]:.3f}, {k["n"]} semillas, tol {c["tol"]}); para {met.NIVEL_CONFIABLE:.0%} harían falta '
                      f'unas {k["semillas_para_confiable"]}')
    return '\n'.join(lineas)


# ─── Corrida ─────────────────────────────────────────────────────────────────────────────────────

def _json(obj) -> str:
    return json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True, default=str) + '\n'


def _huella_archivo(ruta: Path) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest()[:16]


def _cargar(activo: str, inicio: str) -> tuple:
    velas, minutos = r.cargar_datos(activo, inicio)
    return velas, minutos, estado.tabla_estado(activo)


def _anotar_error(carpeta_activo: Path, id_: str, e: Exception, ts_simulado, version: str) -> Path:
    carpeta = carpeta_activo / 'errores'
    carpeta.mkdir(parents=True, exist_ok=True)
    ahora = datetime.now(timezone.utc)
    ruta = carpeta / f'{id_}_{ahora:%Y%m%dT%H%M%S}.json'
    ruta.write_text(_json({'hipotesis': id_, 'fecha': ahora.isoformat(timespec='seconds'), 'tipo': type(e).__name__,
                           'mensaje': str(e), 'ts_simulado': ts_simulado, 'version_codigo': version,
                           'traza': traceback.format_exception(e)}), encoding='utf-8')
    return ruta


def _preparar_carpeta(tmp: Path, huella_plan: dict | None):
    """Carpeta de trabajo limpia. Con variantes, si había una de la misma hipótesis, datos y código se conservan las
    corridas hechas y la corrida retoma desde ahí."""
    ruta = tmp / 'plan.json'
    if huella_plan is not None and ruta.exists() and json.loads(ruta.read_text(encoding='utf-8')) == json.loads(_json(huella_plan)):
        for p in tmp.iterdir():
            if p.name not in ('runs', 'plan.json'):
                shutil.rmtree(p) if p.is_dir() else p.unlink()
    else:
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.mkdir(parents=True)
        if huella_plan is not None:
            ruta.write_text(_json(huella_plan), encoding='utf-8')
    (tmp / 'reservado').mkdir(exist_ok=True)


def correr(activo: str, id_: str, destino: Path = gc.CARPETA_X5_V5, carpeta_hipotesis: Path = gc.CARPETA_X5_V5_HIPOTESIS,
           datos: tuple | None = None, huella: dict | None = None, version: str | None = None,
           procesos: int = 1) -> Path:
    """Corre la hipótesis y devuelve la carpeta de la corrida. `datos` = (velas H1, `Minutos`, tabla `S_t`); `huella`
    y `version` se calculan si no se pasan (se pasan solo en las pruebas).

    Con variantes (más de una corrida: combinaciones, o niveles al azar con varias semillas) se corren todas, en
    `procesos` procesos, y la carpeta guarda la corrida completa de una sola (la de la combinación ganadora cuyo puntaje
    queda más cerca de su promedio) más `corridas.parquet` y `analisis.json`. Si se corta, la siguiente retoma."""
    ficha = activos.ficha_de(activo)
    hip.sellar(activo, id_, carpeta_hipotesis)
    cargada = hip.cargar(activo, id_, carpeta_hipotesis)
    plan = hip.plan_de(cargada.declaracion)
    multi = len(plan) > 1

    carpeta_activo = Path(destino) / activo
    final = carpeta_activo / id_
    if (final / 'corrida.json').exists():
        print(f'{activo} {id_}: ya está corrida en {final}; no se repite.', flush=True)
        return final
    tmp = carpeta_activo / f'.{id_}.corriendo'

    version = version or recolector.version_codigo()
    sim = None
    inicio = datetime.now(timezone.utc)
    t0 = time.time()
    try:
        huella = huella if huella is not None else activos.huella_datos(activo)
        velas, minutos, mercado = datos if datos is not None else _cargar(activo, ficha.inicio)
        datos = (velas, minutos, mercado)
        _preparar_carpeta(tmp, {'huella_hipotesis': cargada.huella, 'datos': huella, 'version_codigo': version,
                                'corridas': len(plan)} if multi else None)

        corte = pd.Timestamp(ficha.reservado_desde)
        analisis = corridas = None
        if multi:
            corridas = _correr_plan(tmp, cargada, plan, datos, corte, procesos)
            corridas['puntaje'] = _puntaje_por_semilla(corridas, ficha)
            analisis = analizar(corridas, cargada.declaracion, ficha)
            tramo_por_corrida = _leer_reservado(tmp / 'runs', plan)
        elegida = plan[analisis['ganadora']['corrida_guardada']] if multi else plan[0]

        sim, params, decl = _armar(cargada, elegida.valores, datos)
        res = sim.correr(velas)
        aprendizaje, reservado = _tablas(sim, res, corte)
        for nombre in TABLAS:
            aprendizaje[nombre].to_parquet(tmp / f'{nombre}.parquet', index=False)
            reservado[nombre].to_parquet(tmp / 'reservado' / f'{nombre}.parquet', index=False)

        variantes = None
        if multi:
            puntaje = _metricas(activo, aprendizaje, res, corte, params, decl)['puntaje']
            if abs(puntaje - analisis['ganadora']['puntaje_guardada']) > 1e-9:
                raise RuntimeError(f'la corrida guardada da puntaje {puntaje} y en la tanda dio '
                                   f'{analisis["ganadora"]["puntaje_guardada"]}: la corrida no es determinista')
            corridas.to_parquet(tmp / 'corridas.parquet', index=False)
            tramo_por_corrida.to_parquet(tmp / 'reservado' / 'corridas_reservado.parquet', index=False)
            (tmp / 'analisis.json').write_text(_json(analisis), encoding='utf-8')
            g = analisis['ganadora']
            variantes = {'corridas': analisis['corridas'], 'combinaciones': analisis['combinaciones'],
                         'semillas_por_combinacion': analisis['semillas_por_combinacion'],
                         'combinacion_ganadora': g['combinacion'], 'opciones': g['opciones'],
                         'semilla_guardada': g['semilla_guardada'], 'puntaje_promedio': g['puntaje_promedio'],
                         'puntaje': g['puntaje'], 'puntaje_desvio': g['puntaje_desvio'],
                         'puntaje_guardada': g['puntaje_guardada']}

        quemada = res['ts_quemado']
        (tmp / 'reservado' / 'estado.json').write_text(_json({
            'resultado_usd': res['resultado_usd'], 'cerrado_usd': res['cerrado_usd'], 'abierto_usd': res['abierto_usd'],
            'max_oa': res['max_oa'], 'tope_activado': res['tope_activado'], 'ts_quemado': quemada,
            'velas': int((velas.index >= corte).sum())}), encoding='utf-8')

        reglas = decl['reglas']
        archivos = {str(p.relative_to(tmp)): _huella_archivo(p) for p in sorted(tmp.rglob('*'))
                    if p.is_file() and p.relative_to(tmp).parts[0] not in ('runs', 'plan.json')}
        manifiesto = {
            'activo': activo, 'hipotesis': id_, 'declaracion': cargada.declaracion, 'huella_hipotesis': cargada.huella,
            'sello': hip.leer_sellos(activo, carpeta_hipotesis)[id_],
            'partida': {'capital': params.capital, 'a': params.a, 'factor_b': reglas['factor_b']['inicial'],
                        'perdida_max': params.perdida_max, 'nivel_riesgo': decl['nivel_riesgo'], 'tope': params.tope,
                        'delta_h': reglas['delta_h']['inicial']},
            'semillas': {'d': elegida.valores.semilla if multi else reglas['d']['semilla']},
            'version_codigo': version, 'datos': huella, 'reservado_desde': ficha.reservado_desde,
            'velas': {'aprendizaje': int((velas.index < corte).sum()), 'reservado': int((velas.index >= corte).sum()),
                      'simuladas': len(sim.horas), 'con_minutos': res['velas_con_minutos'],
                      'sin_m1': res['velas_sin_m1']},
            'ts_quemado': quemada if quemada is not None and quemada < corte else None,
            'archivos': archivos}
        if variantes:
            manifiesto['variantes'] = variantes
        (tmp / 'corrida.json').write_text(_json(manifiesto), encoding='utf-8')
        (tmp / 'ejecucion.json').write_text(_json({
            'inicio': inicio.isoformat(timespec='seconds'), 'segundos': round(time.time() - t0, 1),
            'python': platform.python_version(), 'pandas': pd.__version__,
            **({'procesos': procesos, 'corridas': len(plan)} if multi else {})}), encoding='utf-8')
        if multi:
            shutil.rmtree(tmp / 'runs')
            (tmp / 'plan.json').unlink()
        tmp.rename(final)
    except BaseException as e:
        # Con variantes se conservan las corridas hechas para retomar; sin ellas una corrida cortada no deja nada.
        if not (multi and (tmp / 'runs').exists()):
            shutil.rmtree(tmp, ignore_errors=True)
        if isinstance(e, Exception):
            _anotar_error(carpeta_activo, id_, e, sim.horas[-1][0] if sim is not None and sim.horas else None, version)
        raise

    curva = aprendizaje['curva']
    resumen = f'valor {curva["valor"].iloc[-1]:,.2f} al {curva["ts"].iloc[-1]}' if len(curva) else 'sin velas de aprendizaje'
    if multi:
        print(resumen_analisis(analisis), flush=True)
    print(f'{activo} {id_}: lista en {time.time() - t0:.0f} s, {len(plan)} corridas; aprendizaje de la guardada: {resumen}. '
          f'Guardada en {final}' if multi else
          f'{activo} {id_}: lista en {time.time() - t0:.0f} s, {len(sim.horas)} velas; aprendizaje: {resumen}. '
          f'Guardada en {final}', flush=True)
    return final


def reanalizar(activo: str, id_: str, destino: Path = gc.CARPETA_X5_V5) -> dict:
    """Vuelve a armar `analisis.json` de una corrida con variantes desde su `corridas.parquet`, sin correr nada: sirve cuando
    cambia lo que se calcula del análisis (`tol` de la ficha o lo que agregó `[X5V5-C3]`). Deja en `corrida.json` la huella
    nueva de `analisis.json`; el resto de la corrida no se toca. Devuelve el análisis."""
    carpeta = Path(destino) / activo / id_
    manifiesto = json.loads((carpeta / 'corrida.json').read_text(encoding='utf-8'))
    if not (carpeta / 'corridas.parquet').exists():
        raise FileNotFoundError(f'{activo} {id_}: no tuvo variantes, no hay análisis que rehacer.')
    analisis = analizar(pd.read_parquet(carpeta / 'corridas.parquet'), manifiesto['declaracion'], activos.ficha_de(activo))
    (carpeta / 'analisis.json').write_text(_json(analisis), encoding='utf-8')
    manifiesto['archivos']['analisis.json'] = _huella_archivo(carpeta / 'analisis.json')
    (carpeta / 'corrida.json').write_text(_json(manifiesto), encoding='utf-8')
    return analisis


def realinear(activo: str, id_: str, destino: Path = gc.CARPETA_X5_V5, carpeta_hipotesis: Path = gc.CARPETA_X5_V5_HIPOTESIS,
              datos: tuple | None = None, huella: dict | None = None, version: str | None = None) -> bool:
    """Tras un cambio de criterio o de pesos (`[X5V5-D5]`): vuelve a analizar una hipótesis con variantes y, si la corrida
    completa guardada ya no es la de la combinación ganadora, rehace solo esa corrida (las demás filas no se repiten).
    Comprueba que dé el mismo valor final y la misma peor caída que en la tanda. True si cambió la corrida guardada."""
    carpeta = Path(destino) / activo / id_
    manifiesto = json.loads((carpeta / 'corrida.json').read_text(encoding='utf-8'))
    if not (carpeta / 'corridas.parquet').exists():
        return False
    ficha = activos.ficha_de(activo)
    corridas = pd.read_parquet(carpeta / 'corridas.parquet')
    corridas['puntaje'] = _puntaje_por_semilla(corridas, ficha)
    analisis = analizar(corridas, manifiesto['declaracion'], ficha)
    g = analisis['ganadora']

    tmp = carpeta.with_name(f'.{id_}.realineando')
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(carpeta, tmp)
    fila = corridas[corridas['indice'] == g['corrida_guardada']].iloc[0]
    anterior = manifiesto['variantes']
    cambia = (anterior['combinacion_ganadora'], anterior['semilla_guardada']) != (g['combinacion'], g['semilla_guardada'])
    if cambia:
        cargada = hip.cargar(activo, id_, carpeta_hipotesis)
        if cargada.huella != manifiesto['huella_hipotesis']:
            raise RuntimeError(f'{activo} {id_}: el archivo de la hipótesis cambió desde la corrida')
        datos = datos if datos is not None else _cargar(activo, ficha.inicio)
        velas = datos[0]
        corte = pd.Timestamp(manifiesto['reservado_desde'])
        valores = hip.plan_de(cargada.declaracion)[g['corrida_guardada']].valores
        sim, params, decl = _armar(cargada, valores, datos)
        res = sim.correr(velas)
        aprendizaje, reservado = _tablas(sim, res, corte)
        m = _metricas(activo, aprendizaje, res, corte, params, decl)
        if abs(m['valor_final'] - fila['valor_final']) > 1e-6 or abs(m['peor_caida'] - fila['peor_caida']) > 1e-9:
            raise RuntimeError(f'{activo} {id_}: la corrida rehecha no calza con la de la tanda ({m["valor_final"]} contra '
                               f'{fila["valor_final"]}): ¿cambiaron los datos o el código?')
        for nombre in TABLAS:
            aprendizaje[nombre].to_parquet(tmp / f'{nombre}.parquet', index=False)
            reservado[nombre].to_parquet(tmp / 'reservado' / f'{nombre}.parquet', index=False)
        quemada = res['ts_quemado']
        (tmp / 'reservado' / 'estado.json').write_text(_json({
            'resultado_usd': res['resultado_usd'], 'cerrado_usd': res['cerrado_usd'], 'abierto_usd': res['abierto_usd'],
            'max_oa': res['max_oa'], 'tope_activado': res['tope_activado'], 'ts_quemado': quemada,
            'velas': int((velas.index >= corte).sum())}), encoding='utf-8')
        reglas = decl['reglas']
        manifiesto['partida'] = {'capital': params.capital, 'a': params.a, 'factor_b': reglas['factor_b']['inicial'],
                                 'perdida_max': params.perdida_max, 'nivel_riesgo': decl['nivel_riesgo'],
                                 'tope': params.tope, 'delta_h': reglas['delta_h']['inicial']}
        manifiesto['semillas'] = {'d': valores.semilla}
        manifiesto['ts_quemado'] = quemada if quemada is not None and quemada < corte else None
        manifiesto['realineada'] = {
            'cuando': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'criterio': met.VERSION_CRITERIO,
            'version_codigo': version or recolector.version_codigo(),
            'datos': huella if huella is not None else activos.huella_datos(activo),
            'combinacion_anterior': anterior['combinacion_ganadora']}

    manifiesto['variantes'] = {**anterior, 'combinacion_ganadora': g['combinacion'], 'opciones': g['opciones'],
                               **{k: g[k] for k in ('semilla_guardada', 'puntaje', 'puntaje_promedio', 'puntaje_desvio',
                                                    'puntaje_guardada')}}
    corridas.to_parquet(tmp / 'corridas.parquet', index=False)
    (tmp / 'analisis.json').write_text(_json(analisis), encoding='utf-8')
    manifiesto['archivos'] = {a: _huella_archivo(tmp / a) for a in manifiesto['archivos']}
    (tmp / 'corrida.json').write_text(_json(manifiesto), encoding='utf-8')
    viejo = carpeta.with_name(f'.{id_}.anterior')
    carpeta.rename(viejo)
    tmp.rename(carpeta)
    shutil.rmtree(viejo)
    return cambia


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Corre una hipótesis de X5 v5 y guarda la corrida.')
    ap.add_argument('--activo', default='BTCUSD')
    ap.add_argument('--hipotesis', required=True, help='por ejemplo H000')
    ap.add_argument('--destino', type=Path, default=gc.CARPETA_X5_V5)
    ap.add_argument('--procesos', type=int, default=os.cpu_count() or 1,
                    help='procesos en paralelo cuando la hipótesis tiene variantes (por defecto, los núcleos del equipo)')
    ap.add_argument('--reanalizar', action='store_true',
                    help='no corre nada: vuelve a armar analisis.json de una corrida con variantes ya guardada')
    ap.add_argument('--realinear', action='store_true',
                    help='tras un cambio de criterio: reanaliza y rehace la corrida guardada si cambió la ganadora')
    args = ap.parse_args(argv)
    try:
        if args.realinear:
            cambia = realinear(args.activo, args.hipotesis, args.destino)
            print(f'{args.activo} {args.hipotesis}: ' + ('corrida guardada rehecha' if cambia else 'sin cambios en la guardada'))
            return 0
        if args.reanalizar:
            print(resumen_analisis(reanalizar(args.activo, args.hipotesis, args.destino)))
            return 0
        correr(args.activo, args.hipotesis, args.destino, procesos=args.procesos)
    except KeyError as e:
        print(f'Error: {e.args[0]}', file=sys.stderr)
        return 1
    except FileNotFoundError as e:
        print(f'Error: {e}', file=sys.stderr)
        return 1
    except hip.HipotesisInvalida as e:
        print(f'{args.activo} {args.hipotesis}: {len(e.problemas)} problemas', file=sys.stderr)
        for p in e.problemas:
            print(f'  - {p}', file=sys.stderr)
        return 1
    except Exception as e:
        print(f'{args.activo} {args.hipotesis}: error técnico ({type(e).__name__}: {e}); queda en '
              f'{Path(args.destino) / args.activo / "errores"}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
