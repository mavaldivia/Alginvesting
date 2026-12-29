"""
X5V5_correr.py

Corre una hipótesis de X5 v5 sobre todo el periodo y guarda lo necesario para reconstruirla (`[X5V5-B2]`).

    caffeinate -i python scripts/X5V5_correr.py --activo BTCUSD --hipotesis H000
    caffeinate -i python scripts/X5V5_correr.py --activo BTCUSD --hipotesis H002 --reanalizar   # sin correr: rehace analisis.json
    caffeinate -i python scripts/X5V5_correr.py --activo BTCUSD --rehacer-todas                 # tras [X5V5-R1]

Qué hace: carga la hipótesis y la sella (`X5V5_hipotesis`), parte con una cuenta de 3.000 USD y los valores `inicial` que
declara, y corre su política (con la guardia de límites) en el motor (`X5V5_motor`, con el `Reloj` de su `delta_h`) sobre
todas las velas H1 desde el inicio de la ficha hasta la última que haya, sin tramo apartado (`[X5V5-R1]`). El tope de OA
sale del `nivel_riesgo` de la hipótesis, no de `config.py`.

Qué se guarda, en `resources/x5/v5/{ACTIVO}/{H}/` (fuera de git):
  - `corrida.json`: todo lo que identifica la corrida: hipótesis declarada y su huella, parámetros de partida, semillas,
    versión del código, huella de los datos, y la huella de cada archivo de la carpeta.
  - `curva.parquet`: una fila por vela H1: valor de la cuenta, saldo, resultado flotante, caída desde el máximo (con los
    3.000 iniciales dentro), OA y OE, precio de cierre, exposición (OA × precio de cierre × unidades) y los `a`,
    `factor_b`, `perdida_max` y `tope` vigentes, más `cupo_oa`: el último tope de OA que usó el motor esa hora (`[X5V5-C8]`;
    las corridas hechas antes no traen `tope` ni `cupo_oa`).
  - `actualizaciones.parquet`: una fila por actualización de niveles: hora prevista y efectiva, `delta_h`, si cambió algo,
    los niveles puestos y cuántos quedaron en O0, OE y OA, y por qué cada O0 no es OE.
  - `eventos.parquet`: las compras (OE → OA) y los cierres (OA → OC, con su motivo y ganancia); `operacion` une la compra
    con su cierre. Lo que el simulador no anota (poner y sacar OE) no está.
  - `corridas.parquet` y `analisis.json` (solo con variantes, `[X5V5-B5]`): una fila por corrida y las conclusiones de la
    hipótesis; en ellas, la confiabilidad de la combinación ganadora (`[X5V5-C3]`).
  - `pendientes.json` (solo si el tope de 2 horas cortó la tanda, `[X5V5-R5]`): lo que no alcanzó a correr (cuántas faltaron, qué
    combinaciones, con qué valores y semillas), para que la hipótesis siguiente lo tenga en su contexto. La memoria lo muestra sola.
  - `estado.json`: el resultado final de toda la cuenta (resultado, cerrado, abierto, máximo de OA, tope y vela de
    quiebra) tal como lo cierra el simulador: sirve para comprobar que la curva guardada llega al mismo número.
  - `ejecucion.json`: hora, duración y versiones. Es lo único que cambia entre dos corridas iguales.

Una corrida se arma en `.{H}.corriendo/` y se renombra a `{H}/` recién cuando está completa, así que una corrida cortada
a la mitad no queda como buena. Una corrida que ya existe no se repite (los datos pueden haber cambiado: la siguiente
hipótesis toma los nuevos). Un error técnico no deja carpeta de corrida: queda en `{ACTIVO}/errores/{H}_{fecha}.json`,
aparte de los malos resultados, que son corridas completas.

`--rehacer` vuelve a correr una hipótesis que ya está corrida (tras `[X5V5-R1]`: sin tramo apartado, con los datos de hoy).
La corrida anterior sigue en su lugar hasta que la nueva está completa; entonces pasa a `{ACTIVO}/.previas/{H}_{fecha}/`.
`--rehacer-todas` lo hace con todas las hipótesis del activo que siguen en el formato anterior (las retiradas no), con los
mismos datos para todas, y retoma donde quedó si se corta:

    caffeinate -i python scripts/X5V5_correr.py --activo ETHUSD --rehacer-todas
"""

import os

# Antes de cargar numpy. Con `fork`, un hijo que usa álgebra lineal pesada (ajustar una RLM sobre 40.000 filas, por
# ejemplo) se cae con un segmentation fault en la Accelerate de Apple si ésta puede usar varios hilos (`[X5V5-D7]`).
os.environ.setdefault('VECLIB_MAXIMUM_THREADS', '1')

import argparse
import hashlib
import io
import json
import math
import multiprocessing
import platform
import random
import shutil
import sys
import time
import traceback
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from tqdm import tqdm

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
         'perdida_max', 'tope', 'cupo_oa']
MOTIVOS_O0 = ('tope_oa', 'pausa_x1', 'sobre_el_precio', 'distancia_menor_a_A', 'otro')
TABLAS = ('curva', 'actualizaciones', 'eventos')
TRABAJO = ('runs', 'plan.json', 'tiempo.json')   # lo que solo existe mientras la hipótesis se corre
PENDIENTES = 'pendientes.json'                  # lo que no alcanzó a correr una hipótesis cortada por tiempo (`[X5V5-R5]`)
PREVIAS = '.previas'   # corridas anteriores a `--rehacer`, junto a las de cada activo (el punto las deja fuera de `corridas`)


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
        self._cupo_usado = None

    def _aplicar(self, ajuste, ts, apertura: float):
        antes = self.soportes
        super()._aplicar(ajuste, ts, apertura)
        if self.soportes != antes:
            self.niveles_puestos[ts] = tuple(self.soportes)

    def _cupo(self, valor: float) -> int:
        # El último cupo de OA que el motor usó para decidir; `cupo_oa` de la curva guarda el de cada hora (`[X5V5-C8]`).
        self._cupo_usado = super()._cupo(valor)
        return self._cupo_usado

    def _cerrar_hora(self, ts, maximo: float, minimo: float, cierre: float):
        super()._cerrar_hora(ts, maximo, minimo, cierre)  # si la cuenta se quemó, ya cerró las OA y reescribió la curva
        _, saldo, valor, n_oa, n_oe = self.curva[-1]
        self.horas.append((ts, saldo, valor, valor - saldo, 1 - valor / self._valor_maximo, n_oa, n_oe, cierre,
                           n_oa * cierre * self.L, self.p.a, self.factor_b, self.p.perdida_max, self.p.tope, self._cupo_usado))


# ─── Tablas ──────────────────────────────────────────────────────────────────────────────────────

def tabla_curva(horas: list) -> pd.DataFrame:
    df = pd.DataFrame(horas, columns=CURVA)
    df['ts'] = pd.to_datetime(df['ts'])
    return df.astype({'n_oa': 'int64', 'n_oe': 'int64', 'tope': 'float64', 'cupo_oa': 'Int64'})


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


# ─── Variantes: todas las corridas de la hipótesis (`[X5V5-B5]`) ──────────────────────────────────

_CTX: dict = {}   # lo que heredan los procesos de la pool (fork): hipótesis, plan, datos y carpeta de corridas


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
                                reglas['perdida_max']['inicial'], tope_de(decl['nivel_riesgo']),
                                limite_oe=gc.LIMITE_OE_ACTIVO)
    aperturas, fuera = sesion_de(cargada.activo, velas)
    sim = Grabador([], params, minutos, hip.vigilar(hip.politica_de(cargada, valores), decl), mercado,
                   motor.Reloj(reglas['delta_h']['inicial'], aperturas), fuera_de_sesion=fuera)
    return sim, params, decl


def _tablas(sim: Grabador, res: dict) -> dict:
    """{tabla: su contenido de toda la corrida}."""
    return {'curva': tabla_curva(sim.horas), 'actualizaciones': tabla_actualizaciones(sim),
            'eventos': tabla_eventos(res['operaciones'], sim.L)}


def _metricas(activo: str, tablas: dict, res: dict, params, decl: dict) -> dict:
    """Las mismas métricas que `X5V5_metricas.de_corrida` saca de lo guardado: de principio a fin."""
    return met.de_tablas(activo, tablas['curva'], tablas['eventos'], capital=params.capital,
                         nivel_riesgo=decl['nivel_riesgo'], quemada=res['ts_quemado'] is not None)


def _ruta_corrida(runs: Path, indice: int) -> Path:
    return runs / f'{indice:05d}.json'


def _una(indice: int) -> None:
    """Corre una corrida del plan y deja sus métricas en un archivo (así una corrida cortada retoma)."""
    c = _CTX['plan'][indice]
    cargada, datos = _CTX['cargada'], _CTX['datos']
    sim, params, decl = _armar(cargada, c.valores, datos)
    res = sim.correr(datos[0])
    m = _metricas(cargada.activo, _tablas(sim, res), res, params, decl)
    fila = {'indice': c.indice, 'combinacion': c.combinacion, 'j': c.j, **asdict(c.valores),
            'puntaje': m['puntaje'], 'valor_final': m['valor_final'], 'resultado': m['resultado'],
            'peor_caida': m['peor_caida'], 'compras': m['compras'], 'max_oa': m['max_oa'], 'quemada': m['quemada'],
            'por_anio': {str(a): x for a, x in m['por_anio'].items()}}
    ruta = _ruta_corrida(_CTX['runs'], indice)
    tmp = ruta.with_suffix('.tmp')
    tmp.write_text(_json(fila), encoding='utf-8')
    os.replace(tmp, ruta)


def _reloj() -> float:
    """Segundos que no cuentan el Mac dormido (`monotonic` se detiene al suspender): el tope es de trabajo, no de calendario."""
    return time.monotonic()


def _orden(plan: list, huella: str) -> list:
    """Índices del plan en el orden en que se lanzan (`[X5V5-R5]`): las combinaciones barajadas, con una semilla que sale de la
    huella de la hipótesis (la misma hipótesis siempre en el mismo orden), y dentro de cada una sus semillas seguidas. Si el
    tope de tiempo corta la tanda, lo corrido cubre la grilla entera y no solo sus primeras filas, y una combinación casi
    nunca queda con semillas a medias. Los índices no cambian: la tabla de corridas sigue en el orden del plan."""
    por_combinacion = {}
    for c in plan:
        por_combinacion.setdefault(c.combinacion, []).append(c.indice)
    claves = list(por_combinacion)
    random.Random(int(huella, 16)).shuffle(claves)
    return [i for k in claves for i in por_combinacion[k]]


def _tiempo_previo(tmp: Path) -> float:
    """Segundos de tanda que ya se gastaron en sesiones anteriores de esta misma hipótesis (una tanda cortada que retoma no
    parte con el reloj en cero: el tope de 2 horas es de la hipótesis)."""
    ruta = tmp / 'tiempo.json'
    return float(json.loads(ruta.read_text(encoding='utf-8'))['segundos']) if ruta.exists() else 0.0


tqdm.monitor_interval = 0   # sin el hilo vigilante de tqdm: la tanda usa `fork` y un hilo de más puede dejar colgado al hijo


class Progreso:
    """La barra de `tqdm` de la tanda. En una terminal se sobrescribe en una sola línea; si la salida va a un archivo, la misma
    barra queda como una línea cada 10 segundos (y al terminar), sin llenar el log de `\r`. En los dos casos esas líneas se agregan
    además a `registro`, un archivo fijo para seguir con `tail -F` una corrida lanzada desde otro lado (`[X5V5-R10]`)."""

    def __init__(self, desc: str, total: int, hechas: int, registro: Path):
        self.registro = registro
        self.en_vivo = sys.stdout.isatty()
        self.barra = tqdm(total=total, initial=hechas, desc=desc, unit='corrida', file=sys.stdout if self.en_vivo else io.StringIO(),
                          dynamic_ncols=self.en_vivo, ncols=None if self.en_vivo else 100, ascii=False)
        self.ultima = _reloj()
        self._anotar()

    def avanzar(self):
        self.barra.update()
        if self.barra.n >= self.barra.total or _reloj() - self.ultima >= 10:
            self.ultima = _reloj()
            if not self.en_vivo:
                print(str(self.barra), flush=True)
            self._anotar()

    def _anotar(self):
        linea = tqdm.format_meter(**{**self.barra.format_dict, 'ncols': 100, 'ascii': False})
        with self.registro.open('a', encoding='utf-8') as f:
            f.write(linea + '\n')

    def latir(self):
        """Mueve el tiempo de la barra aunque no haya terminado ninguna corrida."""
        if self.en_vivo:
            self.barra.refresh()

    def cerrar(self):
        self.barra.close()


def _correr_plan(tmp: Path, cargada: hip.Cargada, plan: list, datos: tuple, procesos: int, tope_s: float) -> tuple:
    """Corre las corridas que faltan (en paralelo si `procesos` > 1), sin lanzar una nueva pasado `tope_s` segundos de tanda
    (`[X5V5-R5]`; las que ya van terminan). Devuelve (una fila por corrida de las combinaciones completas, lo que faltó o None).
    Una combinación con semillas a medias no entra a la tabla: no tiene puntaje."""
    runs = tmp / 'runs'
    runs.mkdir(exist_ok=True)
    _CTX.update(cargada=cargada, plan=plan, datos=datos, runs=runs)
    pendientes = [i for i in _orden(plan, cargada.huella) if not _ruta_corrida(runs, i).exists()]
    hechas_antes = len(plan) - len(pendientes)
    decl = cargada.declaracion
    print(f'{cargada.activo} {cargada.id}: {len(plan)} corridas ({hip.n_combinaciones(decl)} combinaciones x '
          f'{hip.semillas_por_combinacion(decl)} semillas); ya hechas {hechas_antes}; procesos {procesos}; '
          f'no se lanzan nuevas pasados {tope_s / 60:.0f} min', flush=True)

    previo = _tiempo_previo(tmp)
    t0 = _reloj()
    progreso = Progreso(f'{cargada.activo} {cargada.id}', len(plan), hechas_antes, tmp.parent.parent / 'progreso.log')

    def transcurrido() -> float:
        return previo + _reloj() - t0

    def anotar_tiempo():
        ruta = tmp / 'tiempo.json'
        ruta.with_suffix('.tmp').write_text(json.dumps({'segundos': transcurrido()}), encoding='utf-8')
        os.replace(ruta.with_suffix('.tmp'), ruta)

    def avanzar():
        anotar_tiempo()   # cada corrida que termina: si se corta, la siguiente sabe cuánto de las 2 horas ya se gastó
        progreso.avanzar()

    try:
        cola = iter(pendientes)
        if procesos <= 1 or len(pendientes) <= 1:
            for i in cola:
                if transcurrido() > tope_s:
                    break
                _una(i)
                avanzar()
        else:
            with ProcessPoolExecutor(max_workers=min(procesos, len(pendientes)),
                                     mp_context=multiprocessing.get_context('fork')) as pool:
                en_vuelo = set()
                lugares = min(procesos, len(pendientes))
                agotado = False

                def lanzar():
                    nonlocal agotado
                    # Solo hasta `lugares` en vuelo: lo que se manda de más queda en la cola interna de la pool y ya no se puede cancelar.
                    while not agotado and len(en_vuelo) < lugares:
                        if transcurrido() > tope_s:
                            agotado = True
                            return
                        i = next(cola, None)
                        if i is None:
                            agotado = True
                            return
                        en_vuelo.add(pool.submit(_una, i))

                try:
                    lanzar()
                    while en_vuelo:
                        listos, _ = wait(en_vuelo, timeout=1, return_when=FIRST_COMPLETED)
                        if not listos:
                            progreso.latir()
                        for f in listos:
                            en_vuelo.discard(f)
                            f.result()
                            avanzar()
                        lanzar()
                except BaseException:
                    for f in en_vuelo:
                        f.cancel()
                    raise
    finally:
        progreso.cerrar()
    anotar_tiempo()
    return _leer_corridas(runs, plan, cargada.declaracion, transcurrido())


def _leer_corridas(runs: Path, plan: list, declaracion: dict, segundos: float) -> tuple:
    """(una fila por corrida de las combinaciones que terminaron todas sus semillas, en el orden del plan; `_pendientes_de` si
    faltó algo o None). Con la tanda completa es la tabla de siempre."""
    hechas = {c.indice for c in plan if _ruta_corrida(runs, c.indice).exists()}
    k = hip.semillas_por_combinacion(declaracion)
    cuenta = {}
    for c in plan:
        cuenta[c.combinacion] = cuenta.get(c.combinacion, 0) + (c.indice in hechas)
    completas = [c for c in plan if c.indice in hechas and cuenta[c.combinacion] == k]
    filas = [json.loads(_ruta_corrida(runs, c.indice).read_text(encoding='utf-8')) for c in completas]
    por_anio = [f.pop('por_anio') for f in filas]
    df = pd.DataFrame(filas)
    if df.empty:
        return df, _pendientes_de(plan, hechas, declaracion, segundos)
    for a in sorted({a for d in por_anio for a in d}, key=int):
        df[f'res_{a}'] = [d.get(a, float('nan')) for d in por_anio]
    df = df.astype({'indice': 'int64', 'combinacion': 'int64', 'j': 'int64', 'n': 'float64', 'a': 'float64',
                    'factor_b': 'float64', 'perdida_max': 'float64', 'delta_h': 'float64', 'd': 'string',
                    'semilla': 'Int64', 'compras': 'int64', 'max_oa': 'int64', 'quemada': 'bool'})
    return df, _pendientes_de(plan, hechas, declaracion, segundos)


def _pendientes_de(plan: list, hechas: set, declaracion: dict, segundos: float) -> dict | None:
    """Lo que no alcanzó a correr una tanda cortada por tiempo (`[X5V5-R5]`), para que la hipótesis siguiente lo tenga en su
    contexto: cuántas faltaron, qué combinaciones quedaron completas, a medias o sin correr, cuánto muestreo tuvo cada opción de
    cada decisión y, combinación por combinación, qué valores y qué semillas faltaron. None si corrió todo."""
    if len(hechas) == len(plan):
        return None
    k = hip.semillas_por_combinacion(declaracion)
    por_combinacion = {}
    for c in plan:
        por_combinacion.setdefault(c.combinacion, []).append(c)
    completas = a_medias = sin_correr = 0
    faltantes = []
    for ic, corridas in por_combinacion.items():
        hechas_c = sum(c.indice in hechas for c in corridas)
        if hechas_c == k:
            completas += 1
            continue
        a_medias, sin_correr = a_medias + (hechas_c > 0), sin_correr + (hechas_c == 0)
        valores = corridas[0].valores
        faltantes.append({'combinacion': ic, 'opciones': {d: _python(getattr(valores, d)) for d in hip.DECISIONES},
                          'corridas_hechas': hechas_c,
                          'semillas_faltantes': [c.valores.semilla for c in corridas if c.indice not in hechas]
                          if corridas[0].valores.semilla is not None else None})
    por_decision = {}
    for d, opciones in hip.opciones_de(declaracion).items():
        if len(opciones) > 1:
            por_decision[d] = [{'opcion': o, 'programadas': sum(getattr(c.valores, d) == o for c in plan),
                                'hechas': sum(c.indice in hechas and getattr(c.valores, d) == o for c in plan)}
                               for o in opciones]
    return {'motivo': 'tiempo', 'tope_horas': hip.HORAS_MAX, 'segundos': round(segundos), 'programadas': len(plan),
            'hechas': len(hechas), 'faltan': len(plan) - len(hechas), 'combinaciones': len(por_combinacion),
            'completas': completas, 'a_medias': a_medias, 'sin_correr': sin_correr, 'semillas_por_combinacion': k,
            'por_decision': por_decision, 'combinaciones_faltantes': faltantes}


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


def _dias_de(ts) -> float:
    """Días que cubre el periodo simulado, de su primera a su última hora (el `dias` con que `X5V5_metricas` cuenta las
    compras al año)."""
    ts = pd.Series(pd.to_datetime(ts))
    return float((ts.max() - ts.min()).total_seconds() / 86400)


def analizar(corridas: pd.DataFrame, declaracion: dict, ficha, dias: float) -> dict:
    """Las conclusiones de una hipótesis con variantes: cuál combinación gana (por su puntaje: el promedio de sus semillas
    menos el descuento por dispersión, `X5V5_metricas.objetivos`, con los pesos de `ficha`), qué
    decisión mueve el resultado (puntaje promedio por opción), cuánto se mueve el puntaje solo por la semilla y qué tan
    confiable es el promedio de la ganadora (`tol_confiabilidad` de la ficha). `dias`: días del periodo simulado. La ganadora
    es la de mayor puntaje entre las combinaciones que operan al menos `MIN_COMPRAS_ANIO` compras al año (`[X5V5-F16]`); si
    ninguna opera, la de mayor puntaje sin más, y el análisis lo dice (`ninguna_opera`)."""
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
    comb['compras_anio'] = [met.compras_por_anio(c, dias) for c in por['compras'].mean()]
    comb['opera'] = comb['compras_anio'] >= met.MIN_COMPRAS_ANIO

    def opciones_de(i):
        return {d: _python(comb.loc[i, d]) for d in decisiones}

    def ficha(i):
        return {'combinacion': int(i), 'opciones': opciones_de(i),
                **{c: float(comb.loc[i, c]) for c in ('puntaje', 'puntaje_promedio', 'puntaje_desvio', 'quemadas',
                                                      'valor_final_promedio', 'peor_caida_promedio', 'compras_anio')},
                'opera': bool(comb.loc[i, 'opera'])}

    ninguna_opera = not bool(comb['opera'].any())
    g = int((comb if ninguna_opera else comb[comb['opera']])['puntaje'].idxmax())
    de_g = corridas[corridas['combinacion'] == g]
    media = float(comb.loc[g, 'puntaje_promedio'])
    # Con dos semillas las dos están a la misma distancia del promedio: se redondea para que el empate lo resuelva el orden
    # (la primera) y no el ruido de la última cifra.
    guardada = de_g.loc[(de_g['puntaje'] - media).abs().round(12).idxmin()]

    media_total = float(corridas['puntaje'].mean())
    efecto = {}
    for d, opciones in hip.opciones_de(declaracion).items():
        if len(opciones) < 2:
            continue
        filas = []
        for o in opciones:
            en_corridas = corridas[d] == o
            en_comb = comb[d] == o
            if not en_corridas.any():   # tanda cortada por tiempo (`[X5V5-R5]`): esta opción no alcanzó a correr
                continue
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
        'puntaje_promedio_de_todas': media_total, 'minimo_compras_anio': met.MIN_COMPRAS_ANIO, 'ninguna_opera': ninguna_opera,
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
              f'{g["quemadas"]:.0%} quemadas, {g["compras_anio"]:.1f} compras al año)']
    if a.get('ninguna_opera'):
        lineas.append(f'  ninguna combinación opera {a["minimo_compras_anio"]} compras al año: no cuenta como mejor')
    elif not all(f['opera'] for f in a['mejores'][:1]):
        lineas.append(f'  hay combinaciones con más puntaje que no operan {a["minimo_compras_anio"]} compras al año: no se eligen')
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
            if p.name not in TRABAJO:
                shutil.rmtree(p) if p.is_dir() else p.unlink()
    else:
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.mkdir(parents=True)
        if huella_plan is not None:
            ruta.write_text(_json(huella_plan), encoding='utf-8')


def correr(activo: str, id_: str, destino: Path = gc.CARPETA_X5_V5, carpeta_hipotesis: Path = gc.CARPETA_X5_V5_HIPOTESIS,
           datos: tuple | None = None, huella: dict | None = None, version: str | None = None,
           procesos: int = 1, rehacer: bool = False, tiempo_max_s: float | None = None) -> Path:
    """Corre la hipótesis y devuelve la carpeta de la corrida. `datos` = (velas H1, `Minutos`, tabla `S_t`); `huella`
    y `version` se calculan si no se pasan (se pasan en las pruebas y cuando varias corridas comparten datos).
    `rehacer`: si ya estaba corrida, la corre otra vez; la anterior pasa a `PREVIAS` solo cuando la nueva está completa.

    Con variantes (más de una corrida: combinaciones, o niveles al azar con varias semillas) se corren todas, en
    `procesos` procesos, y la carpeta guarda la corrida completa de una sola (la de la combinación ganadora cuyo puntaje
    queda más cerca de su promedio) más `corridas.parquet` y `analisis.json`. Si se corta, la siguiente retoma.

    Tope de tiempo (`[X5V5-R5]`): pasados `tiempo_max_s` segundos de tanda (por defecto `hip.segundos_para_lanzar`) no se lanza
    ninguna corrida nueva; las que ya van terminan. Si faltó algo, la hipótesis se analiza con las combinaciones que quedaron
    completas y lo que faltó queda en `pendientes.json` y en `variantes.pendientes` de `corrida.json`, de donde lo toma la memoria."""
    ficha = activos.ficha_de(activo)
    hip.sellar(activo, id_, carpeta_hipotesis)
    cargada = hip.cargar(activo, id_, carpeta_hipotesis)
    plan = hip.plan_de(cargada.declaracion)
    multi = len(plan) > 1

    carpeta_activo = Path(destino) / activo
    final = carpeta_activo / id_
    if (final / 'corrida.json').exists() and not rehacer:
        print(f'{activo} {id_}: ya está corrida en {final}; no se repite.', flush=True)
        return final
    tmp = carpeta_activo / f'.{id_}.corriendo'
    tope_s = hip.segundos_para_lanzar(activo) if tiempo_max_s is None else tiempo_max_s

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

        analisis = corridas = pendientes = None
        if multi:
            corridas, pendientes = _correr_plan(tmp, cargada, plan, datos, procesos, tope_s)
            if corridas.empty:
                raise RuntimeError(f'ninguna combinación alcanzó a correr todas sus semillas en {pendientes["segundos"]} s '
                                   f'(tope {tope_s:.0f} s para lanzar): no hay con qué analizar la hipótesis')
            corridas['puntaje'] = _puntaje_por_semilla(corridas, ficha)
            analisis = analizar(corridas, cargada.declaracion, ficha, _dias_de(velas.index))
        elegida = plan[analisis['ganadora']['corrida_guardada']] if multi else plan[0]

        sim, params, decl = _armar(cargada, elegida.valores, datos)
        res = sim.correr(velas)
        tablas = _tablas(sim, res)
        for nombre in TABLAS:
            tablas[nombre].to_parquet(tmp / f'{nombre}.parquet', index=False)

        variantes = None
        if multi:
            puntaje = _metricas(activo, tablas, res, params, decl)['puntaje']
            if abs(puntaje - analisis['ganadora']['puntaje_guardada']) > 1e-9:
                raise RuntimeError(f'la corrida guardada da puntaje {puntaje} y en la tanda dio '
                                   f'{analisis["ganadora"]["puntaje_guardada"]}: la corrida no es determinista')
            corridas.to_parquet(tmp / 'corridas.parquet', index=False)
            (tmp / 'analisis.json').write_text(_json(analisis), encoding='utf-8')
            g = analisis['ganadora']
            variantes = {'corridas': analisis['corridas'], 'combinaciones': analisis['combinaciones'],
                         'semillas_por_combinacion': analisis['semillas_por_combinacion'],
                         'combinacion_ganadora': g['combinacion'], 'opciones': g['opciones'],
                         'semilla_guardada': g['semilla_guardada'], 'puntaje_promedio': g['puntaje_promedio'],
                         'puntaje': g['puntaje'], 'puntaje_desvio': g['puntaje_desvio'],
                         'puntaje_guardada': g['puntaje_guardada']}
            if pendientes:
                (tmp / PENDIENTES).write_text(_json(pendientes), encoding='utf-8')
                variantes['programadas'] = pendientes['programadas']
                variantes['pendientes'] = {**{k: pendientes[k] for k in ('motivo', 'tope_horas', 'segundos', 'programadas', 'hechas',
                                                                         'faltan', 'combinaciones', 'completas', 'a_medias', 'sin_correr')},
                                           'archivo': PENDIENTES}

        quemada = res['ts_quemado']
        _escribir_estado(tmp, res, len(velas))

        reglas = decl['reglas']
        archivos = {str(p.relative_to(tmp)): _huella_archivo(p) for p in sorted(tmp.rglob('*'))
                    if p.is_file() and p.relative_to(tmp).parts[0] not in TRABAJO}
        manifiesto = {
            'activo': activo, 'hipotesis': id_, 'declaracion': cargada.declaracion, 'huella_hipotesis': cargada.huella,
            'sello': hip.leer_sellos(activo, carpeta_hipotesis)[id_],
            'partida': {'capital': params.capital, 'a': params.a, 'factor_b': reglas['factor_b']['inicial'],
                        'perdida_max': params.perdida_max, 'nivel_riesgo': decl['nivel_riesgo'], 'tope': params.tope,
                        'delta_h': reglas['delta_h']['inicial']},
            'semillas': {'d': elegida.valores.semilla if multi else reglas['d']['semilla']},
            'version_codigo': version, 'datos': huella,
            'velas': {'total': len(velas), 'simuladas': len(sim.horas), 'con_minutos': res['velas_con_minutos'],
                      'sin_m1': res['velas_sin_m1']},
            'ts_quemado': quemada,
            'archivos': archivos}
        if variantes:
            manifiesto['variantes'] = variantes
        (tmp / 'corrida.json').write_text(_json(manifiesto), encoding='utf-8')
        (tmp / 'ejecucion.json').write_text(_json({
            'inicio': inicio.isoformat(timespec='seconds'), 'segundos': round(time.time() - t0, 1),
            'python': platform.python_version(), 'pandas': pd.__version__,
            **({'procesos': procesos, 'corridas': len(plan)} if multi else {}),
            **({'corridas_hechas': pendientes['hechas'], 'cortada_por_tiempo': True} if pendientes else {})}), encoding='utf-8')
        if multi:
            shutil.rmtree(tmp / 'runs')
            (tmp / 'plan.json').unlink()
            (tmp / 'tiempo.json').unlink(missing_ok=True)
        if final.exists():   # solo con `rehacer`: la anterior se guarda aparte recién ahora que la nueva está completa
            previa = carpeta_activo / PREVIAS / f'{id_}_{inicio:%Y%m%dT%H%M%S}'
            previa.parent.mkdir(exist_ok=True)
            final.rename(previa)
        tmp.rename(final)
    except BaseException as e:
        # Con variantes se conservan las corridas hechas para retomar; sin ellas una corrida cortada no deja nada.
        if not (multi and (tmp / 'runs').exists()):
            shutil.rmtree(tmp, ignore_errors=True)
        if isinstance(e, Exception):
            _anotar_error(carpeta_activo, id_, e, sim.horas[-1][0] if sim is not None and sim.horas else None, version)
        raise

    curva = tablas['curva']
    resumen = f'valor {curva["valor"].iloc[-1]:,.2f} al {curva["ts"].iloc[-1]}' if len(curva) else 'sin velas'
    if multi:
        print(resumen_analisis(analisis), flush=True)
    if pendientes:
        print(f'{activo} {id_}: CORTADA POR TIEMPO. Corrieron {pendientes["hechas"]} de {pendientes["programadas"]} backtestings '
              f'({pendientes["completas"]} de {pendientes["combinaciones"]} combinaciones completas, {pendientes["a_medias"]} a medias '
              f'fuera del análisis); lo que faltó queda en {final / PENDIENTES}.', flush=True)
    print(f'{activo} {id_}: lista en {time.time() - t0:.0f} s, {len(plan)} corridas; la guardada termina en {resumen}. '
          f'Guardada en {final}' if multi else
          f'{activo} {id_}: lista en {time.time() - t0:.0f} s, {len(sim.horas)} velas; termina en {resumen}. '
          f'Guardada en {final}', flush=True)
    return final


def _escribir_estado(carpeta: Path, res: dict, velas: int) -> None:
    (carpeta / 'estado.json').write_text(_json({
        'resultado_usd': res['resultado_usd'], 'cerrado_usd': res['cerrado_usd'], 'abierto_usd': res['abierto_usd'],
        'max_oa': res['max_oa'], 'tope_activado': res['tope_activado'], 'ts_quemado': res['ts_quemado'],
        'velas': velas}), encoding='utf-8')


def reanalizar(activo: str, id_: str, destino: Path = gc.CARPETA_X5_V5) -> dict:
    """Vuelve a armar `analisis.json` de una corrida con variantes desde su `corridas.parquet`, sin correr nada: sirve cuando
    cambia lo que se calcula del análisis (`tol` de la ficha o lo que agregó `[X5V5-C3]`). Deja en `corrida.json` la huella
    nueva de `analisis.json`; el resto de la corrida no se toca. Devuelve el análisis."""
    carpeta = Path(destino) / activo / id_
    manifiesto = json.loads((carpeta / 'corrida.json').read_text(encoding='utf-8'))
    if not (carpeta / 'corridas.parquet').exists():
        raise FileNotFoundError(f'{activo} {id_}: no tuvo variantes, no hay análisis que rehacer.')
    analisis = analizar(pd.read_parquet(carpeta / 'corridas.parquet'), manifiesto['declaracion'], activos.ficha_de(activo),
                        _dias_de(pd.read_parquet(carpeta / 'curva.parquet', columns=['ts'])['ts']))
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
    analisis = analizar(corridas, manifiesto['declaracion'], ficha,
                        _dias_de(pd.read_parquet(carpeta / 'curva.parquet', columns=['ts'])['ts']))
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
        valores = hip.plan_de(cargada.declaracion)[g['corrida_guardada']].valores
        sim, params, decl = _armar(cargada, valores, datos)
        res = sim.correr(velas)
        tablas = _tablas(sim, res)
        m = _metricas(activo, tablas, res, params, decl)
        if abs(m['valor_final'] - fila['valor_final']) > 1e-6 or abs(m['peor_caida'] - fila['peor_caida']) > 1e-9:
            raise RuntimeError(f'{activo} {id_}: la corrida rehecha no calza con la de la tanda ({m["valor_final"]} contra '
                               f'{fila["valor_final"]}): ¿cambiaron los datos o el código?')
        for nombre in TABLAS:
            tablas[nombre].to_parquet(tmp / f'{nombre}.parquet', index=False)
        quemada = res['ts_quemado']
        _escribir_estado(tmp, res, len(velas))
        reglas = decl['reglas']
        manifiesto['partida'] = {'capital': params.capital, 'a': params.a, 'factor_b': reglas['factor_b']['inicial'],
                                 'perdida_max': params.perdida_max, 'nivel_riesgo': decl['nivel_riesgo'],
                                 'tope': params.tope, 'delta_h': reglas['delta_h']['inicial']}
        manifiesto['semillas'] = {'d': valores.semilla}
        manifiesto['ts_quemado'] = quemada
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


def en_formato_anterior(carpeta: Path) -> bool:
    """True si la corrida es anterior a `[X5V5-R1]`: partía la cuenta en aprendizaje y `reservado/`."""
    return (Path(carpeta) / 'reservado').exists()


def rehacer_todas(activo: str, destino: Path = gc.CARPETA_X5_V5, carpeta_hipotesis: Path = gc.CARPETA_X5_V5_HIPOTESIS,
                  procesos: int = 1) -> dict:
    """Rehace todas las hipótesis del activo que siguen en el formato anterior (`en_formato_anterior`; las retiradas no),
    en orden y con los mismos datos y la misma versión del código: así quedan comparables entre sí. Una que falla no
    frena a las demás. Si se corta, la siguiente llamada sigue con las que faltan. Devuelve {'hechas': [...], 'fallas': {H: error}}."""
    pendientes = [p.name for p in met.corridas(activo, destino) if en_formato_anterior(p)]
    resultado = {'hechas': [], 'fallas': {}}
    if not pendientes:
        print(f'{activo}: no queda ninguna hipótesis en el formato anterior.', flush=True)
        return resultado
    huella = activos.huella_datos(activo)
    datos = _cargar(activo, activos.ficha_de(activo).inicio)
    version = recolector.version_codigo()
    print(f'{activo}: {len(pendientes)} hipótesis por rehacer ({pendientes[0]} a {pendientes[-1]}), datos hasta {huella["corte"]}.', flush=True)
    for i, id_ in enumerate(pendientes, 1):
        print(f'[{i}/{len(pendientes)}] {activo} {id_}', flush=True)
        try:
            correr(activo, id_, destino, carpeta_hipotesis, datos, huella, version, procesos, rehacer=True)
            resultado['hechas'].append(id_)
        except Exception as e:
            resultado['fallas'][id_] = f'{type(e).__name__}: {e}'
            print(f'  {activo} {id_}: falló ({resultado["fallas"][id_]}); sigue con la siguiente.', file=sys.stderr, flush=True)
    return resultado


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Corre una hipótesis de X5 v5 y guarda la corrida.')
    ap.add_argument('--activo', default='BTCUSD')
    ap.add_argument('--hipotesis', help='por ejemplo H000')
    ap.add_argument('--destino', type=Path, default=gc.CARPETA_X5_V5)
    ap.add_argument('--procesos', type=int, default=os.cpu_count() or 1,
                    help='procesos en paralelo cuando la hipótesis tiene variantes (por defecto, los núcleos del equipo)')
    ap.add_argument('--reanalizar', action='store_true',
                    help='no corre nada: vuelve a armar analisis.json de una corrida con variantes ya guardada')
    ap.add_argument('--realinear', action='store_true',
                    help='tras un cambio de criterio: reanaliza y rehace la corrida guardada si cambió la ganadora')
    ap.add_argument('--rehacer', action='store_true',
                    help='vuelve a correr una hipótesis que ya estaba corrida; la anterior pasa a .previas/ al terminar la nueva')
    ap.add_argument('--rehacer-todas', action='store_true',
                    help='rehace todas las hipótesis del activo que siguen en el formato anterior a [X5V5-R1] (no pide --hipotesis)')
    args = ap.parse_args(argv)
    if not args.hipotesis and not args.rehacer_todas:
        ap.error('falta --hipotesis (o --rehacer-todas)')
    try:
        if args.rehacer_todas:
            r = rehacer_todas(args.activo, args.destino, procesos=args.procesos)
            print(f'{args.activo}: {len(r["hechas"])} rehechas, {len(r["fallas"])} con error' + (f' ({", ".join(r["fallas"])})' if r['fallas'] else ''))
            return 1 if r['fallas'] else 0
        if args.realinear:
            cambia = realinear(args.activo, args.hipotesis, args.destino)
            print(f'{args.activo} {args.hipotesis}: ' + ('corrida guardada rehecha' if cambia else 'sin cambios en la guardada'))
            return 0
        if args.reanalizar:
            print(resumen_analisis(reanalizar(args.activo, args.hipotesis, args.destino)))
            return 0
        correr(args.activo, args.hipotesis, args.destino, procesos=args.procesos, rehacer=args.rehacer)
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
