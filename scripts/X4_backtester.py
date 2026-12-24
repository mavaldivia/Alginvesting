
"""
X4_backtester.py

Simula la estrategia completa (X0 + lógica de X1) sobre datos históricos,
avanzando vela H1 a vela H1. Recalcula soportes periódicamente, gestiona
un libro de órdenes en memoria, y registra cada trade cerrado en trades.json.

Uso:
  python scripts/X4_backtester.py                     # usa X4_VERSION_ACTIVA de config.py
  python scripts/X4_backtester.py --version V1
  python scripts/X4_backtester.py --version V1 --reset
"""

import argparse
import csv
import importlib.util
import json
import os
import random
import shutil
import sys
import time
import zlib
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from X0_data_supports import _procesar_valor_N, _bt_warm_start


# ─── Config ───────────────────────────────────────────────────────────────────

def _cargar_config(version: str):
    base_dir = Path(__file__).parent.parent
    config_path = base_dir / 'resources' / 'x4' / f'version{version}' / f'config_{version}.py'
    if not config_path.exists():
        raise FileNotFoundError(f'Config no encontrada: {config_path}')
    spec = importlib.util.spec_from_file_location(f'config_{version}', config_path)
    cfg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cfg)
    return cfg


# ─── Carga de datos ───────────────────────────────────────────────────────────

def _cargar_datos_h1(cfg) -> dict:
    datos = {}
    for activo in cfg.valores:
        parquet_path = cfg.CARPETA_DATA / f'{activo}.parquet'
        if not parquet_path.exists():
            print(f'  Advertencia: sin datos H1 para {activo} en {parquet_path}, skip.')
            continue
        df = pd.read_parquet(parquet_path)
        df['DateTime'] = pd.to_datetime(df['DateTime'])
        df = (df.sort_values('DateTime')
                .drop_duplicates(subset=['DateTime'])
                .reset_index(drop=True))
        df = df[df['DateTime'] >= pd.Timestamp(cfg.fecha_inicio)].reset_index(drop=True)
        if getattr(cfg, 'fecha_fin', 'F') != 'F':  # exclusiva: la vela de `fecha_fin` ya no se procesa
            df = df[df['DateTime'] < pd.Timestamp(cfg.fecha_fin)].reset_index(drop=True)
        if len(df) == 0:
            print(f'  Advertencia: sin datos desde {cfg.fecha_inicio} para {activo}, skip.')
            continue
        print(f'  {activo}: {len(df)} velas H1 ({df["DateTime"].iloc[0]} → {df["DateTime"].iloc[-1]})')
        datos[activo] = df.set_index('DateTime')
    return datos


def _cargar_datos_m1(cfg) -> dict:
    datos = {}
    for activo in cfg.valores:
        parquet_path = cfg.CARPETA_DATA_MINUTO / f'{activo}.parquet'
        if parquet_path.exists():
            df = pd.read_parquet(parquet_path)
            df['DateTime'] = pd.to_datetime(df['DateTime'])
            df = (df.sort_values('DateTime')
                    .drop_duplicates(subset=['DateTime'])
                    .reset_index(drop=True))
            datos[activo] = df.reset_index(drop=True)
        else:
            datos[activo] = None
    return datos


# ─── Checkpoint ───────────────────────────────────────────────────────────────

def _limpiar_resources_version(cfg) -> None:
    """--reset en modo versión: vacía la carpeta de resultados de la versión (checkpoint, trades,
    events, equity, caché de soportes y logs). Sin esto el caché `_bt.json` (indexado por fecha)
    sirve de warm start a la corrida nueva y los CSV/JSON se siguen agregando a los viejos.
    Solo toca `resources_{version}`; el log de convergencia de X0 (`resources/x0/logs`) es global
    y compartido entre versiones, así que no se borra."""
    carpeta = cfg.CARPETA_RESOURCES
    if carpeta.name != f'resources_{cfg.version}' or not carpeta.exists():
        return
    n = 0
    for item in carpeta.iterdir():
        shutil.rmtree(item) if item.is_dir() else item.unlink()
        n += 1
    print(f'Reset: {carpeta.name} limpiada ({n} elementos: checkpoint, trades, events, equity, caché de soportes y logs).')


def _cargar_checkpoint(cfg) -> dict | None:
    ckpt_path = cfg.CARPETA_RESOURCES / 'checkpoint.json'
    if not ckpt_path.exists():
        return None
    with open(ckpt_path) as f:
        ckpt = json.load(f)
    for est_a in ckpt['por_activo'].values():
        est_a['OE'] = {float(k): v for k, v in est_a['OE'].items()}
        est_a['OA'] = {float(k): v for k, v in est_a['OA'].items()}
    print(f'  Checkpoint cargado: capital={ckpt["capital"]:.2f}, ts={ckpt["ts_ultimo_procesado"]}')
    return ckpt


def _guardar_checkpoint(estado: dict, cfg):
    cfg.CARPETA_RESOURCES.mkdir(parents=True, exist_ok=True)
    ckpt = {
        'version': cfg.version,
        'ts_ultimo_procesado': estado['ts_ultimo_procesado'],
        'ts_ultimo_recalculo': estado['ts_ultimo_recalculo'],
        'capital': estado['capital'],
        'stop_out': estado.get('stop_out', False),
        'por_activo': {
            activo: {
                'soportes': sorted(est_a['soportes']),
                'OE': {str(k): v for k, v in est_a['OE'].items()},
                'OA': {str(k): v for k, v in est_a['OA'].items()},
                'GC': est_a['GC'],
            }
            for activo, est_a in estado['por_activo'].items()
        },
    }
    with open(cfg.CARPETA_RESOURCES / 'checkpoint.json', 'w') as f:
        json.dump(ckpt, f, indent=2, default=str)


# ─── Recálculo de soportes ────────────────────────────────────────────────────

def _worker_recalcular(args):
    (activo, N, carpeta_data, carpeta_n_prod, carpeta_n_bt, ts_actual, oa_bt,
     params_soporte, warm_start, ruta_plot, tiempo_limite_s, tope_fase_gruesa_s) = args[:12]
    semilla = args[12] if len(args) > 12 else None
    if semilla is not None:  # el worker es un proceso nuevo: sin esto los puntos aleatorios del optimizador cambian en cada vuelta
        random.seed(semilla)
        np.random.seed(semilla)
    return _procesar_valor_N(
        activo, N,
        carpeta_data,
        carpeta_n_prod,
        carpeta_n_bt,
        [],          # ordenes_activas MT5 — vacío en bt
        ts_actual,   # fecha_hora_max → activa modo bt
        None,        # estado_compartido
        False,       # verbose
        oa_bt,       # ordenes_abiertas_bt
        params_soporte,  # K/N_EXP/LAMBDA del ciclo (None → globales de config.py)
        warm_start,      # usa la solución de (valor, N) en t* <= t como punto de partida
        ruta_plot,       # demo: PNG de precios + soportes de esta búsqueda
        tiempo_limite_s, # tope de la búsqueda (X4_TIEMPO_MAX_BUSQUEDA_SOPORTES_MIN)
        tope_fase_gruesa_s,  # tope de la fase M_COARSE (X4_TIEMPO_MAX_FASE_GRUESA_MIN)
    )


def _informar_recalculo(infos: list, ts_actual) -> None:
    """Reporta el rango de precios (t0 → tf) que alimentó cada búsqueda de soportes."""
    for info in infos:
        if not info:
            continue
        ws = (f'{info["warm_start_n"]} soportes desde t*={info["warm_start_t"]}'
              if info['warm_start_n'] else 'sin solución previa (aleatorio)')
        print(f'  [{ts_actual}] {info["valor"]} N={info["N"]}: precios '
              f'{info["t0"]} → {info["tf"]} ({info["n_velas"]} velas) | '
              f'warm start: {ws} | {info["duracion"]}s'
              + (' (cortada por tope de tiempo)' if info['tiempo_agotado'] else ''))


def _lote_pos(pos: dict, activo: str, cfg) -> float:
    """Lote de una OE/OA: el que se fijó al crearla. `cfg.LOTAJES` solo si la posición no lo trae."""
    return pos.get('lote', cfg.LOTAJES[activo])


def _L_min(activo: str, cfg) -> float:
    """L a lotaje mínimo: base de A, B y `_distancia_ok`, invariantes en precio como en X1.

    Sin `cfg.MIN_LOTAJES` cae en `cfg.LOTAJES` (m = 1, comportamiento de siempre)."""
    return getattr(cfg, 'MIN_LOTAJES', cfg.LOTAJES)[activo] * cfg.UNITS[activo]


def _distancia_ok(precio_ref: float, soporte: float, L: float, cfg) -> bool:
    return (precio_ref - soporte) * L >= cfg.A


def _reporte_soportes(estado: dict, precios_ref: dict, cfg) -> None:
    """Por activo: cuántos soportes hay, entre qué precios y en qué estado está cada uno.

    Partición: ya OA, ya OE, OK (se puede activar como OE) y O0 (aún cerca del precio, o por encima)."""
    for activo, est_a in estado['por_activo'].items():
        soportes = est_a['soportes']
        precio = precios_ref.get(activo)
        if not soportes or precio is None:
            continue
        L = _L_min(activo, cfg)
        ya_oa = [s for s in soportes if s in est_a['OA']]
        ya_oe = [s for s in soportes if s in est_a['OE']]
        libres = [s for s in soportes if s not in est_a['OA'] and s not in est_a['OE']]
        ok = [s for s in libres if _distancia_ok(precio, s, L, cfg)]
        o0 = [s for s in libres if not _distancia_ok(precio, s, L, cfg)]
        print(f'    {activo}: {len(soportes)} soportes entre {min(soportes):.2f} y {max(soportes):.2f}'
              f' | precio={precio:.2f}')
        print(f'      ya OA={len(ya_oa)} [{_fmt_rango(ya_oa)}] | ya OE={len(ya_oe)} [{_fmt_rango(ya_oe)}]'
              f' | OK por activar={len(ok)} [{_fmt_rango(ok)}]'
              f' | O0 (aún cerca del precio)={len(o0)} [{_fmt_rango(o0)}]')


def _recalcular_soportes(estado: dict, ts_actual, cfg) -> list:
    """Busca los soportes de cada activo en `ts_actual` (X0) y los carga al estado.

    Con `cfg.SOPORTES_PRECALCULADOS` no busca: toma del cache bt el conjunto más reciente <= `ts_actual`
    (lo dejó una búsqueda previa, ej. `X5_piloto.py`) y falla si no hay ninguno."""
    precalculados = bool(getattr(cfg, 'SOPORTES_PRECALCULADOS', False))
    infos = []
    if not precalculados:
        carpeta_n_prod = Path(__file__).parent.parent / 'resources' / 'conjuntos_N'
        import config as _gc
        tope_min = getattr(cfg, 'TIEMPO_MAX_BUSQUEDA_MIN', None) or _gc.X4_TIEMPO_MAX_BUSQUEDA_SOPORTES_MIN
        tiempo_limite_s = tope_min * 60
        # la fase gruesa mantiene su proporción (60 %) cuando el tope viene de la config, no de config.py
        tope_fase_gruesa_s = (0.6 * tiempo_limite_s if getattr(cfg, 'TIEMPO_MAX_BUSQUEDA_MIN', None)
                              else _gc.X4_TIEMPO_MAX_FASE_GRUESA_MIN * 60)
        tasks = []
        for activo in cfg.valores:
            if activo not in estado['por_activo']:
                continue
            N = cfg.n_sizes[activo]
            oa_bt = list(estado['por_activo'][activo]['OA'].keys())
            semilla_base = getattr(cfg, 'SEMILLA_BUSQUEDA', None)
            semilla = (None if semilla_base is None
                       else zlib.crc32(f'{semilla_base}|{activo}|{pd.Timestamp(ts_actual).isoformat()}'.encode()))
            tasks.append((activo, N, cfg.CARPETA_DATA, carpeta_n_prod, cfg.CARPETA_N_BT,
                          ts_actual, oa_bt, None, True, None, tiempo_limite_s,
                          tope_fase_gruesa_s, semilla))

        n_workers = min(len(tasks), 4)
        with ProcessPoolExecutor(max_workers=n_workers) as executor:
            infos = list(executor.map(_worker_recalcular, tasks))

        _informar_recalculo(infos, ts_actual)

    # Cargar soportes recalculados desde cache bt
    for activo in cfg.valores:
        N = cfg.n_sizes[activo]
        nuevos = _bt_warm_start(cfg.CARPETA_N_BT, activo, N, ts_actual)
        if nuevos:
            estado['por_activo'][activo]['soportes'] = sorted(nuevos)
        elif precalculados:
            raise RuntimeError(f'Sin soportes precalculados para {activo} N={N} en {ts_actual} '
                               f'(carpeta {cfg.CARPETA_N_BT}).')
        elif not estado['por_activo'][activo]['soportes']:
            print(f'  Advertencia: sin soportes para {activo} tras recálculo.')

    estado['ts_ultimo_recalculo'] = ts_actual.isoformat()
    return [i for i in infos if i]


# ─── Métricas de cuenta ───────────────────────────────────────────────────────

def _calcular_estado_cuenta(estado: dict, precios_cierre: dict, cfg) -> dict:
    balance = estado['capital']
    GA_global = 0.0
    margen_usado = 0.0
    n_OA = n_OE = 0

    for activo, est_a in estado['por_activo'].items():
        units = cfg.UNITS[activo]
        apal = cfg.APALANCAMIENTO[activo]
        precio_actual = precios_cierre.get(activo, 0.0)
        for precio_ap, pos in est_a['OA'].items():
            lote = _lote_pos(pos, activo, cfg)
            GA_global += (precio_actual - precio_ap) * lote * units
            margen_usado += precio_ap * lote * units / apal
            n_OA += 1
        n_OE += len(est_a['OE'])

    equity = balance + GA_global
    margen_libre = equity - margen_usado
    margin_level = (equity / margen_usado * 100) if margen_usado > 0 else None
    return {
        'balance': balance, 'equity': equity,
        'margen_usado': margen_usado, 'margen_libre': margen_libre,
        'margin_level': margin_level, 'n_OA': n_OA, 'n_OE': n_OE,
    }


def _calcular_GA(est_a: dict, precio_actual: float, lote: float, units: int) -> float:
    return sum((precio_actual - p) * pos.get('lote', lote) * units for p, pos in est_a['OA'].items())


# ─── Eventos y trades ─────────────────────────────────────────────────────────

def _evt(tipo: str, activo: str, ts, cfg, usa_intravela: bool = False, **kwargs) -> dict:
    e = {
        'ts': ts.isoformat() if hasattr(ts, 'isoformat') else str(ts),
        'version': cfg.version, 'activo': activo,
        'tipo': tipo, 'usa_intravela': usa_intravela,
    }
    e.update(kwargs)
    return e


def _id_orden(activo: str, ts_apertura, precio_ap: float) -> str:
    """ID determinístico de una orden a partir de su momento y precio de apertura.

    Se puede reconstruir tanto al abrir la OA (para el print OE→OA) como al
    cerrarla (OA→OC, vía `_registrar_trade`) sin guardar estado adicional: mismo
    `ts_apertura` + mismo `precio_ap` → mismo id."""
    ts_ap = pd.Timestamp(ts_apertura)
    return f"{activo}_{ts_ap.strftime('%Y%m%dT%H%M')}_{precio_ap:.1f}"


def _registrar_trade(pos: dict, precio_ap: float, precio_cierre: float,
                     motivo: str, ts_cierre, activo: str, N: int,
                     capital_estado: float, cfg) -> dict:
    # Usa el capital al momento de apertura si está disponible, si no el actual
    capital = pos.get('capital_apertura', capital_estado)
    lote = _lote_pos(pos, activo, cfg)
    units = cfg.UNITS[activo]
    L = lote * units
    retorno_usd = (precio_cierre - precio_ap) * L
    trade_id = _id_orden(activo, pos['ts_apertura'], precio_ap)
    return {
        'id': trade_id,
        'version': cfg.version,
        'activo': activo,
        'N': N,
        'soporte_nivel': precio_ap,
        'timestamp_apertura': pos['ts_apertura'],
        'precio_apertura': precio_ap,
        'lote': lote, 'L': L,
        'timestamp_cierre': ts_cierre.isoformat(),
        'precio_cierre': precio_cierre,
        'motivo_cierre': motivo,
        'retorno_usd': round(retorno_usd, 4),
        'retorno_pct': round(retorno_usd / capital, 6) if capital > 0 else 0.0,
        'duracion_velas_h1': pos.get('duracion_velas', 0),
        'drawdown_max_usd': round(pos.get('drawdown_max', 0.0), 4),
        'ganancia_flotante_max_usd': round(pos.get('ganancia_max', 0.0), 4),
        'capital_cuenta_apertura': round(capital, 2),
        'usa_intravela': pos.get('usa_intravela', False),
        'parametros': {
            'A': cfg.A, 'B': cfg.B, 'PERDIDA_MAX': cfg.PERDIDA_MAX_BT,
            'N': N, 'K': cfg.K, 'LAMBDA': cfg.LAMBDA, 'N_EXP': cfg.N_EXP,
            'LOTAJE': lote, 'UNITS': units,
        },
        'features_x2': None,
        'features_x3': None,
    }


# ─── Pasos A → F ──────────────────────────────────────────────────────────────

def _paso_A(est_a: dict, activo: str, ts, cfg, events: list, usa_iv: bool = False):
    """Cancela OE cuyo soporte ya no está en la lista actual.

    Retorna el precio más alto entre las OE canceladas (o None). _paso_F lo usa
    para recuperar la cobertura cercana al precio del buy limit saliente (misma
    regla de reemplazo que X1.crear_ordenes_espera)."""
    soportes_set = set(est_a['soportes'])
    a_eliminar = [p for p in list(est_a['OE'].keys()) if p not in soportes_set]
    for precio in a_eliminar:
        events.append(_evt('OE_eliminada', activo, ts, cfg, usa_iv, precio=precio, motivo='soporte_desactivado'))
        del est_a['OE'][precio]
    return max(a_eliminar) if a_eliminar else None


def _margen_libre_actual(estado: dict, precios: dict, cfg, extra_usado: float = 0.0) -> float:
    mc = _calcular_estado_cuenta(estado, precios, cfg)
    return mc['margen_libre'] - extra_usado


def _paso_B(est_a: dict, candle, activo: str, ts, estado: dict, precios: dict,
            capital_ap: float, cfg, events: list, trades: list, usa_iv: bool = False):
    """Ejecuta OE. Detecta gap de mercado. La OA hereda el lote de su OE."""
    units = cfg.UNITS[activo]
    apal = cfg.APALANCAMIENTO[activo]
    N = cfg.n_sizes[activo]

    # Detectar gap: OEs con precio >= Open
    oes_gap = sorted([p for p in est_a['OE'] if p >= candle['Open']])
    if oes_gap:
        precio_gap = min(oes_gap)
        for precio_oe in oes_gap:
            if precio_oe not in est_a['OE']:
                continue
            lote = _lote_pos(est_a['OE'][precio_oe], activo, cfg)
            margen_nueva = precio_gap * lote * units / apal
            if _margen_libre_actual(estado, precios, cfg) - margen_nueva < cfg.MARGEN_LIBRE_MIN_BT:
                events.append(_evt('OE_eliminada', activo, ts, cfg, usa_iv,
                                   precio=precio_oe, motivo='margen_insuficiente'))
                del est_a['OE'][precio_oe]
                continue
            _oe_d = est_a['OE'].pop(precio_oe)
            ts_creacion = _oe_d.get('ts_creacion', ts.isoformat())
            _oa_entry = {
                'lote': lote, 'sl': 0,
                'ts_apertura': ts.isoformat(),
                'capital_apertura': estado['capital'],
                'ganancia_max': 0.0, 'drawdown_max': 0.0,
                'usa_intravela': usa_iv, 'duracion_velas': 0,
            }
            est_a['OA'][precio_gap] = _oa_entry
            events.append(_evt('OE_ejecutada', activo, ts, cfg, usa_iv,
                               precio=precio_oe, precio_ejecucion=precio_gap,
                               lote=lote, ts_oe_creacion=ts_creacion, es_gap=True))

    # Caso normal: OEs por debajo del Open
    for precio_oe in sorted([p for p in list(est_a['OE'].keys()) if p < candle['Open']]):
        if precio_oe not in est_a['OE']:
            continue
        if candle['Low'] <= precio_oe:
            lote = _lote_pos(est_a['OE'][precio_oe], activo, cfg)
            margen_nueva = precio_oe * lote * units / apal
            if _margen_libre_actual(estado, precios, cfg) - margen_nueva < cfg.MARGEN_LIBRE_MIN_BT:
                events.append(_evt('OE_eliminada', activo, ts, cfg, usa_iv,
                                   precio=precio_oe, motivo='margen_insuficiente'))
                del est_a['OE'][precio_oe]
                continue
            _oe_d = est_a['OE'].pop(precio_oe)
            ts_creacion = _oe_d.get('ts_creacion', ts.isoformat())
            _oa_entry = {
                'lote': lote, 'sl': 0,
                'ts_apertura': ts.isoformat(),
                'capital_apertura': estado['capital'],
                'ganancia_max': 0.0, 'drawdown_max': 0.0,
                'usa_intravela': usa_iv, 'duracion_velas': 0,
            }
            est_a['OA'][precio_oe] = _oa_entry
            events.append(_evt('OE_ejecutada', activo, ts, cfg, usa_iv,
                               precio=precio_oe, precio_ejecucion=precio_oe,
                               lote=lote, ts_oe_creacion=ts_creacion, es_gap=False))


def _paso_C(est_a: dict, precio_max: float, activo: str, ts, cfg, events: list, usa_iv: bool = False):
    """Trailing stop: actualiza SL cuando la posición alcanza ganancia suficiente.

    A y B se miden a lotaje mínimo (`_L_min`): la distancia en precio no depende del lote de la posición."""
    lote = cfg.LOTAJES[activo]  # lote vigente, solo para la OE repuesta
    units = cfg.UNITS[activo]
    L_min = _L_min(activo, cfg)

    for precio_ap, pos in est_a['OA'].items():
        L = _lote_pos(pos, activo, cfg) * units
        ga_flotante = (precio_max - precio_ap) * L
        pos['ganancia_max'] = max(pos.get('ganancia_max', 0.0), ga_flotante)

        sl = pos['sl']
        if sl == 0:
            if (precio_max - precio_ap) * L_min >= cfg.A:
                sl_nuevo = precio_max - cfg.B / L_min
                pos['sl'] = sl_nuevo
                # Reponer OE en el nivel de apertura
                if precio_ap not in est_a['OE']:
                    est_a['OE'][precio_ap] = {'lote': lote, 'ts_creacion': ts.isoformat()}
                events.append(_evt('SL_cambiado', activo, ts, cfg, usa_iv,
                                   precio_apertura=precio_ap, sl_anterior=0,
                                   sl_nuevo=sl_nuevo, precio_max_vela=precio_max))
        else:
            sl_nuevo = precio_max - cfg.B / L_min
            if sl_nuevo > sl:
                pos['sl'] = sl_nuevo
                events.append(_evt('SL_cambiado', activo, ts, cfg, usa_iv,
                                   precio_apertura=precio_ap, sl_anterior=sl,
                                   sl_nuevo=sl_nuevo, precio_max_vela=precio_max))


def _paso_D(est_a: dict, precio_min: float, activo: str, ts, estado: dict,
            capital_ap: float, N: int, cfg, events: list, trades: list, usa_iv: bool = False):
    """Cierra posiciones cuya pérdida en USD (con su propio lote) supera PERDIDA_MAX_BT."""
    units = cfg.UNITS[activo]

    a_cerrar = [p for p, pos in est_a['OA'].items()
                if (p - precio_min) * _lote_pos(pos, activo, cfg) * units > cfg.PERDIDA_MAX_BT]
    for precio_ap in a_cerrar:
        pos = est_a['OA'].pop(precio_ap)
        lote = _lote_pos(pos, activo, cfg)
        L = lote * units
        # Actualizar drawdown_max
        dd = (precio_min - precio_ap) * L
        pos['drawdown_max'] = min(pos.get('drawdown_max', 0.0), dd)
        precio_cierre = precio_min
        retorno_usd = (precio_cierre - precio_ap) * L
        estado['capital'] += retorno_usd
        estado['por_activo'][activo]['GC'] += retorno_usd
        _trade = _registrar_trade(pos, precio_ap, precio_cierre, 'perdida_max',
                                  ts, activo, N, capital_ap, cfg)
        trades.append(_trade)
        print(f'  [A→C] {activo}  id={_trade["id"]}  motivo=perdida_max  '
              f'lote={lote}  precio_apertura={precio_ap:.2f}  precio_cierre={precio_cierre:.2f}  '
              f'retorno=${retorno_usd:.2f}  ts={ts}')
        events.append(_evt('posicion_cerrada', activo, ts, cfg, usa_iv,
                           precio_apertura=precio_ap, precio_cierre=precio_cierre,
                           motivo='perdida_max', retorno_usd=round(retorno_usd, 4), lote=lote))


def _paso_E(est_a: dict, precio_min: float, activo: str, ts, estado: dict,
            capital_ap: float, N: int, cfg, events: list, trades: list, usa_iv: bool = False):
    """Cierra posiciones cuyo SL fue tocado."""
    units = cfg.UNITS[activo]

    a_cerrar = [p for p, pos in est_a['OA'].items()
                if pos['sl'] > 0 and precio_min <= pos['sl']]
    for precio_ap in a_cerrar:
        pos = est_a['OA'].pop(precio_ap)
        lote = _lote_pos(pos, activo, cfg)
        L = lote * units
        dd = (precio_min - precio_ap) * L
        pos['drawdown_max'] = min(pos.get('drawdown_max', 0.0), dd)
        precio_cierre = pos['sl']
        retorno_usd = (precio_cierre - precio_ap) * L
        estado['capital'] += retorno_usd
        estado['por_activo'][activo]['GC'] += retorno_usd
        _trade = _registrar_trade(pos, precio_ap, precio_cierre, 'trailing_stop',
                                  ts, activo, N, capital_ap, cfg)
        trades.append(_trade)
        print(f'  [A→C] {activo}  id={_trade["id"]}  motivo=trailing_stop  '
              f'lote={lote}  precio_apertura={precio_ap:.2f}  precio_cierre={precio_cierre:.2f}  '
              f'retorno=${retorno_usd:.2f}  ts={ts}')
        events.append(_evt('posicion_cerrada', activo, ts, cfg, usa_iv,
                           precio_apertura=precio_ap, precio_cierre=precio_cierre,
                           motivo='trailing_stop', retorno_usd=round(retorno_usd, 4), lote=lote))


def _paso_F(est_a: dict, precio_ref: float, activo: str, ts, estado: dict,
            precios: dict, cfg, events: list, usa_iv: bool = False,
            precio_max_saliente: float = None):
    """Crea OE en soportes con distancia suficiente, respetando el guard de margen.

    Regla de reemplazo (paridad con X1.crear_ordenes_espera): si _paso_A canceló
    un buy limit este ciclo (precio_max_saliente), un soporte también entra si queda
    por debajo del promedio entre el precio y ese buy limit saliente.

    Tope de OA (solo si `cfg.R_TOPE_OA`, backtesting inteligente): cupo = floor(r * Z / PERDIDA_MAX_BT). Con las OA
    en el cupo se cancelan las OE colocadas y no se crean nuevas; no cierra OA. Una vela que cruza varios soportes
    puede llenar más OE que el cupo (el tope cuenta solo OA, decidido 2026-11-18)."""
    r_tope = getattr(cfg, 'R_TOPE_OA', None)
    if r_tope is not None:
        z = _calcular_estado_cuenta(estado, precios, cfg)['equity']
        cupo = int(np.floor(r_tope * z / cfg.PERDIDA_MAX_BT))
        if len(est_a['OA']) >= cupo:
            for precio in list(est_a['OE']):
                events.append(_evt('OE_eliminada', activo, ts, cfg, usa_iv, precio=precio, motivo='tope_oa'))
                del est_a['OE'][precio]
            return

    lote = cfg.LOTAJES[activo]  # lote vigente: el que queda fijo en las OE que se crean ahora
    units = cfg.UNITS[activo]
    apal = cfg.APALANCAMIENTO[activo]
    L = _L_min(activo, cfg)  # distancia_ok a lotaje mínimo, como X1
    margen_comprometido = 0.0  # margen reservado dentro de este ciclo por nuevas OE
    umbral_reemplazo = None
    if precio_max_saliente is not None and precio_max_saliente < precio_ref:
        umbral_reemplazo = (precio_ref + precio_max_saliente) / 2

    for soporte in sorted(est_a['soportes'], reverse=True):
        if soporte in est_a['OA'] or soporte in est_a['OE']:
            continue
        distancia_ok = _distancia_ok(precio_ref, soporte, L, cfg)
        reemplazo_ok = umbral_reemplazo is not None and soporte < umbral_reemplazo
        if not (distancia_ok or reemplazo_ok):
            continue
        margen_nueva = soporte * lote * units / apal
        if (_margen_libre_actual(estado, precios, cfg, margen_comprometido) - margen_nueva
                < cfg.MARGEN_LIBRE_MIN_BT):
            continue
        margen_comprometido += margen_nueva
        est_a['OE'][soporte] = {'lote': lote, 'ts_creacion': ts.isoformat()}
        events.append(_evt('OE_creada', activo, ts, cfg, usa_iv, precio=soporte, lote=lote))


# ─── Intra-vela ───────────────────────────────────────────────────────────────

def _necesita_intravela(est_a: dict, candle, activo: str, cfg) -> bool:
    rango = candle['High'] - candle['Low']
    units = cfg.UNITS[activo]
    L_min = _L_min(activo, cfg)
    for precio_ap, pos in est_a['OA'].items():
        L = _lote_pos(pos, activo, cfg) * units
        sl = pos['sl']
        if sl == 0:
            if rango * L_min >= cfg.A or (precio_ap - candle['Low']) * L >= cfg.PERDIDA_MAX_BT:
                return True
        else:
            sl_nuevo = candle['High'] - cfg.B / L_min
            if sl_nuevo > sl and candle['Low'] <= sl_nuevo:
                return True
    for precio_oe, oe in est_a['OE'].items():
        if candle['Low'] <= precio_oe:
            L = _lote_pos(oe, activo, cfg) * units
            if rango * L_min >= cfg.A or (precio_oe - candle['Low']) * L >= cfg.PERDIDA_MAX_BT:
                return True
    return False


def _escalar_valores_m1(valores: np.ndarray, candle_h1) -> np.ndarray:
    """Los minutos (columnas Open, High, Low, Close) ajustados al OHLC de la vela H1, como arreglo nuevo. Es la cuenta de
    `_escalar_bloque_m1` sin pandas (`[X5V5-R6]`): las mismas operaciones, una por una, así que da los mismos números
    (`tests/test_x4_v4_recolector.py` lo compara con la versión de pandas sobre minutos reales)."""
    orig_high = np.nanmax(valores[:, 1])
    orig_low = np.nanmin(valores[:, 2])
    h1_high = candle_h1['High']
    h1_low = candle_h1['Low']
    h1_open = candle_h1['Open']
    h1_close = candle_h1['Close']

    orig_rango = orig_high - orig_low
    h1_rango = h1_high - h1_low

    if orig_rango == 0 or h1_rango == 0:
        return np.full(valores.shape, h1_close, dtype=float)

    scale = h1_rango / orig_rango
    escalado = h1_low + (valores - orig_low) * scale
    escalado[0, 0] = h1_open
    escalado[-1, 3] = h1_close
    return escalado


def _escalar_bloque_m1(bloque_raw: pd.DataFrame, candle_h1) -> pd.DataFrame:
    columnas = ['Open', 'High', 'Low', 'Close']
    return pd.DataFrame(_escalar_valores_m1(bloque_raw[columnas].to_numpy(dtype=float), candle_h1), columns=columnas)


def _bloque_m1(datos_m1: pd.DataFrame, candle_h1, activo: str, ts, semilla=None) -> pd.DataFrame:
    """60 minutos al azar de `datos_m1`, ajustados al OHLC de la vela H1.

    Con `semilla` el bloque depende solo de (semilla, valor, ts): dos vueltas con los mismos parámetros dan el
    mismo premio. Sin ella, aleatorio como siempre."""
    rng = random if semilla is None else random.Random(f'{semilla}|{activo}|{ts.isoformat()}')
    t = rng.randint(0, len(datos_m1) - 60)
    return _escalar_bloque_m1(datos_m1.iloc[t: t + 60], candle_h1)


def _simular_intravela(est_a: dict, candle_h1, activo: str, ts, estado: dict,
                        precios: dict, capital_ap: float, N: int, datos_m1,
                        cfg, events: list, trades: list, precio_max_saliente: float = None):
    if datos_m1 is None or len(datos_m1) < 60:
        return

    bloque = _bloque_m1(datos_m1, candle_h1, activo, ts, getattr(cfg, 'SEMILLA_INTRAVELA', None))

    for _, vela_m1 in bloque.iterrows():
        _paso_B(est_a, vela_m1, activo, ts, estado, precios, capital_ap, cfg, events, trades, usa_iv=True)
        _paso_C(est_a, vela_m1['High'], activo, ts, cfg, events, usa_iv=True)
        _paso_D(est_a, vela_m1['Low'], activo, ts, estado, capital_ap, N, cfg, events, trades, usa_iv=True)
        _paso_E(est_a, vela_m1['Low'], activo, ts, estado, capital_ap, N, cfg, events, trades, usa_iv=True)
        _paso_F(est_a, vela_m1['Close'], activo, ts, estado, precios, cfg, events, usa_iv=True, precio_max_saliente=precio_max_saliente)


# ─── Procesamiento por vela ───────────────────────────────────────────────────

def _procesar_candle(ts, candle, activo: str, est_a: dict, estado: dict,
                     datos_m1, precios: dict, N: int,
                     cfg, events: list, trades: list):
    units = cfg.UNITS[activo]
    capital_ap = estado['capital']

    # Actualizar contadores por vela (duracion y drawdown flotante)
    for precio_ap, pos in est_a['OA'].items():
        pos['duracion_velas'] = pos.get('duracion_velas', 0) + 1
        dd_flotante = (candle['Low'] - precio_ap) * _lote_pos(pos, activo, cfg) * units
        pos['drawdown_max'] = min(pos.get('drawdown_max', 0.0), dd_flotante)

    # Paso A: siempre primero
    precio_max_saliente = _paso_A(est_a, activo, ts, cfg, events)

    usar_iv = _necesita_intravela(est_a, candle, activo, cfg)

    if usar_iv and datos_m1 is not None and len(datos_m1) >= 60:
        _simular_intravela(est_a, candle, activo, ts, estado, precios, capital_ap, N, datos_m1, cfg, events, trades, precio_max_saliente)
    else:
        if usar_iv:
            print(f'  [{ts}] {activo}: intra-vela necesaria pero sin datos M1, degradando a H1.')
        _paso_B(est_a, candle, activo, ts, estado, precios, capital_ap, cfg, events, trades)
        _paso_C(est_a, candle['High'], activo, ts, cfg, events)
        _paso_D(est_a, candle['Low'], activo, ts, estado, capital_ap, N, cfg, events, trades)
        _paso_E(est_a, candle['Low'], activo, ts, estado, capital_ap, N, cfg, events, trades)
        _paso_F(est_a, candle['Close'], activo, ts, estado, precios, cfg, events, precio_max_saliente=precio_max_saliente)


# ─── Equity CSV ───────────────────────────────────────────────────────────────

def _append_equity(ts, estado: dict, precios: dict, cfg) -> dict:
    mc = _calcular_estado_cuenta(estado, precios, cfg)

    eq_g = cfg.CARPETA_RESOURCES / 'equity_global.csv'
    write_hdr = not eq_g.exists()
    with open(eq_g, 'a', newline='') as f:
        w = csv.writer(f)
        if write_hdr:
            w.writerow(['ts', 'balance', 'equity', 'margen_usado', 'margen_libre',
                        'margin_level', 'n_OA', 'n_OE'])
        w.writerow([
            ts.isoformat(),
            round(mc['balance'], 4), round(mc['equity'], 4),
            round(mc['margen_usado'], 4), round(mc['margen_libre'], 4),
            round(mc['margin_level'], 4) if mc['margin_level'] is not None else '',
            mc['n_OA'], mc['n_OE'],
        ])

    eq_a = cfg.CARPETA_RESOURCES / 'equity_activos.csv'
    write_hdr_a = not eq_a.exists()
    with open(eq_a, 'a', newline='') as f:
        w = csv.writer(f)
        if write_hdr_a:
            w.writerow(['ts', 'activo', 'GC', 'GA', 'GT'])
        for activo, est_a in estado['por_activo'].items():
            lote = cfg.LOTAJES[activo]
            units = cfg.UNITS[activo]
            precio_a = precios.get(activo, 0.0)
            GC = est_a['GC']
            GA = _calcular_GA(est_a, precio_a, lote, units)
            w.writerow([ts.isoformat(), activo, round(GC, 4), round(GA, 4), round(GC + GA, 4)])

    return mc


def _fmt_rango(precios) -> str:
    return f'{min(precios):.2f}–{max(precios):.2f}' if precios else '—'


def _resumen_diario(ts, mc: dict, estado: dict, precios_ts: dict, ventana_precios: dict,
                    balance_base: float, n_trades_total: int, cfg) -> str:
    """Resumen de cuenta + una línea por activo. `balance_base` es el balance de hace 24 h."""
    cerrado_acum = mc['balance'] - cfg.capital_inicial
    flotante = mc['equity'] - mc['balance']
    lineas = [
        f'  [{ts}] eq={mc["equity"]:.2f} bal={mc["balance"]:.2f} | OA={mc["n_OA"]} OE={mc["n_OE"]} | trades={n_trades_total}',
        f'    P&L total={cerrado_acum + flotante:.2f} (flotante={flotante:.2f}) | '
        f'cerrado 24h={mc["balance"] - balance_base:.2f} | cerrado acum={cerrado_acum:.2f}',
    ]
    for activo, est_a in estado['por_activo'].items():
        v = ventana_precios[activo]
        rango_24h = f'{min(l for _, l, _ in v):.2f}–{max(h for _, _, h in v):.2f}' if v else '—'
        precio = precios_ts.get(activo)
        lineas.append(
            f'    {activo} precio={f"{precio:.2f}" if precio is not None else "—"} 24h[{rango_24h}]'
            f' | OA={len(est_a["OA"])} [{_fmt_rango(list(est_a["OA"]))}]'
            f' | OE={len(est_a["OE"])} [{_fmt_rango(list(est_a["OE"]))}]'
        )
    return '\n'.join(lineas)


# ─── Flush a disco ────────────────────────────────────────────────────────────

def _flush_json_list(items: list, path: Path) -> int:
    """Acumula `items` en el JSON de `path`, vacía la lista en memoria y retorna cuántos se flushearon.

    Escritura atómica (tmp + os.replace) y lectura con reintentos: mismo patrón
    que `json_act` (X1_trading.py) para que un lock/sync transitorio de OneDrive
    sobre el archivo recién escrito no rompa el flush con OSError/JSONDecodeError.
    """
    if not items:
        return 0
    n = len(items)
    existing = []
    if path.exists():
        for intento in range(10):
            try:
                with open(path) as f:
                    existing = json.load(f)
                break
            except (json.JSONDecodeError, PermissionError, OSError):
                if intento == 9:
                    raise
                time.sleep(0.2)
    existing.extend(items)
    tmp_path = path.with_suffix(path.suffix + '.tmp')
    with open(tmp_path, 'w') as f:
        json.dump(existing, f, indent=2, default=str)
    os.replace(tmp_path, path)
    items.clear()
    return n


# ─── Loop principal ───────────────────────────────────────────────────────────

def ejecutar_backtest(cfg, reset: bool = False):
    t_inicio = time.time()
    print(f'\n{"═"*60}')
    print(f' X4 Backtester — versión {cfg.version}')
    print(f'{"═"*60}')

    if reset:
        _limpiar_resources_version(cfg)
    cfg.CARPETA_RESOURCES.mkdir(parents=True, exist_ok=True)
    cfg.CARPETA_N_BT.mkdir(parents=True, exist_ok=True)
    cfg.CARPETA_LOGS_BT.mkdir(parents=True, exist_ok=True)

    print('\nCargando datos H1...')
    datos_h1 = _cargar_datos_h1(cfg)
    if not datos_h1:
        print('Sin datos H1 disponibles. Saliendo.')
        return

    print('Cargando datos M1...')
    datos_m1 = _cargar_datos_m1(cfg)
    for activo in cfg.valores:
        if datos_m1.get(activo) is None:
            print(f'  {activo}: sin M1 — intra-vela degradará a H1.')
        else:
            print(f'  {activo}: {len(datos_m1[activo])} velas M1 disponibles.')

    # Estado inicial
    estado = None
    if not reset:
        print('\nBuscando checkpoint...')
        estado = _cargar_checkpoint(cfg)

    if estado is None:
        print('Iniciando desde cero.')
        estado = {
            'capital': cfg.capital_inicial,
            'GC_global': 0.0,
            'por_activo': {
                activo: {'soportes': [], 'OE': {}, 'OA': {}, 'GC': 0.0}
                for activo in cfg.valores
            },
            'ts_ultimo_procesado': None,
            'ts_ultimo_recalculo': None,
        }

    # Cold start: recalcular soportes si algún activo no tiene
    necesita_cold = any(
        not estado['por_activo'][a]['soportes']
        for a in cfg.valores if a in datos_h1
    )
    if necesita_cold:
        ts_cold = pd.Timestamp(cfg.fecha_inicio)
        import config as _gc
        print(f'\nCold start: recalculando soportes desde {_gc.FECHA_INICIAL} '
              f'hasta {ts_cold} ...')
        print('(puede tardar varios minutos)')
        _recalcular_soportes(estado, ts_cold, cfg)
        _reporte_soportes(estado, {a: df['Open'].iloc[0] for a, df in datos_h1.items()}, cfg)
        # La búsqueda ya usó la vela de t*: se opera desde la siguiente (igual que en los recálculos, que congelan su vela).
        estado['ts_ultimo_procesado'] = ts_cold.isoformat()
        _guardar_checkpoint(estado, cfg)
        print('Cold start completado.\n')

    ts_ultimo = (pd.Timestamp(estado['ts_ultimo_procesado'])
                 if estado['ts_ultimo_procesado'] else None)

    trades_log: list = []
    events_log: list = []
    n_trades_total = 0
    velas_procesadas = 0
    cierre_previo: dict = {a: None for a in cfg.valores}
    dia = pd.Timedelta(hours=24)
    ventana_precios: dict = {a: deque() for a in cfg.valores}  # (ts, Low, High) de las últimas 24 h
    hist_balance: deque = deque()                               # (ts, balance) de las últimas 24 h
    balance_base = estado['capital']                            # balance justo antes de la ventana de 24 h

    # Timestamps unión de todos los activos
    all_ts = sorted(set().union(*[set(df.index) for df in datos_h1.values()]))

    print(f'Loop: {len(all_ts)} timestamps disponibles'
          + (f', reanudando desde {ts_ultimo}' if ts_ultimo else '') + '\n')

    def _fmt_dur(s):
        s = int(s)
        h, r = divmod(s, 3600)
        m, seg = divmod(r, 60)
        return f'{h:02d}:{m:02d}:{seg:02d}'

    for ts in all_ts:
        # Actualizar cierre_previo (incluso para velas ya procesadas post-checkpoint)
        for activo, df in datos_h1.items():
            if ts in df.index and ts_ultimo is not None and ts <= ts_ultimo:
                cierre_previo[activo] = df.loc[ts, 'Close']
                ventana_precios[activo].append((ts, df.loc[ts, 'Low'], df.loc[ts, 'High']))

        if ts_ultimo is not None and ts <= ts_ultimo:
            continue

        # Check recálculo de soportes: dispara en la primera vela disponible tras
        # cumplirse el umbral de días, sin exigir una hora exacta — activos sin
        # sesión 24h (acciones) pueden no tener velas a una hora dada, y exigirla
        # dejaba el recálculo sin disparar nunca para esos activos.
        ts_rec = (pd.Timestamp(estado['ts_ultimo_recalculo'])
                  if estado['ts_ultimo_recalculo'] else None)
        if ts_rec is not None:
            horas = (ts - ts_rec).total_seconds() / 3600
            umbral = cfg.delta_recalculo_soportes * 24
            disparar = horas >= umbral
            if disparar:
                print(f'  [{ts}] Recalculando soportes...')
                _recalcular_soportes(estado, ts, cfg)
                _reporte_soportes(estado, cierre_previo, cfg)
                estado['ts_ultimo_procesado'] = ts.isoformat()
                n_trades_total += _flush_json_list(trades_log, cfg.CARPETA_RESOURCES / 'trades.json')
                _flush_json_list(events_log, cfg.CARPETA_RESOURCES / 'events.json')
                for activo, df in datos_h1.items():
                    if ts in df.index:
                        cierre_previo[activo] = df.loc[ts, 'Close']
                continue  # vela congelada

        # Precios de cierre para esta vela (Close de cada activo o último conocido)
        precios_ts: dict = {}
        for activo, df in datos_h1.items():
            if ts in df.index:
                precios_ts[activo] = df.loc[ts, 'Close']
            elif cierre_previo.get(activo):
                precios_ts[activo] = cierre_previo[activo]

        # Procesar cada activo
        for activo, df in datos_h1.items():
            if ts not in df.index:
                continue
            candle = df.loc[ts]
            N = cfg.n_sizes[activo]

            _procesar_candle(
                ts, candle, activo,
                estado['por_activo'][activo],
                estado, datos_m1.get(activo), precios_ts, N,
                cfg, events_log, trades_log,
            )
            cierre_previo[activo] = candle['Close']
            ventana_precios[activo].append((ts, candle['Low'], candle['High']))

        # Paso G: snapshot equity
        mc = _append_equity(ts, estado, precios_ts, cfg)
        hist_balance.append((ts, mc['balance']))

        estado['ts_ultimo_procesado'] = ts.isoformat()
        velas_procesadas += 1

        # Stop-out: equity <= 0 o margin level bajo el umbral con posiciones abiertas
        stop_out_level = getattr(cfg, 'STOP_OUT_LEVEL', 50)
        ml = mc['margin_level']
        cuenta_quemada = (
            mc['equity'] <= 0
            or (ml is not None and mc['margen_usado'] > 0 and ml <= stop_out_level)
        )
        if cuenta_quemada:
            events_log.append({
                'tipo': 'stop_out',
                'ts': ts.isoformat(),
                'equity': round(mc['equity'], 4),
                'balance': round(mc['balance'], 4),
                'margen_usado': round(mc['margen_usado'], 4),
                'margin_level': round(ml, 4) if ml is not None else None,
                'n_OA': mc['n_OA'],
            })
            estado['stop_out'] = True
            _guardar_checkpoint(estado, cfg)
            n_trades_total += _flush_json_list(trades_log, cfg.CARPETA_RESOURCES / 'trades.json')
            _flush_json_list(events_log, cfg.CARPETA_RESOURCES / 'events.json')
            print(f'\n  *** STOP OUT [{ts}] ***')
            print(f'  equity={mc["equity"]:.2f}  balance={mc["balance"]:.2f}'
                  f'  margin_level={f"{ml:.1f}%" if ml is not None else "N/A"}'
                  f'  OA={mc["n_OA"]}')
            break

        # Checkpoint + flush cada 24 velas
        if velas_procesadas % 24 == 0:
            _guardar_checkpoint(estado, cfg)
            n_trades_total += _flush_json_list(trades_log, cfg.CARPETA_RESOURCES / 'trades.json')
            _flush_json_list(events_log, cfg.CARPETA_RESOURCES / 'events.json')
            while hist_balance and hist_balance[0][0] <= ts - dia:
                balance_base = hist_balance.popleft()[1]
            for v in ventana_precios.values():
                while v and v[0][0] <= ts - dia:
                    v.popleft()
            print(_resumen_diario(ts, mc, estado, precios_ts, ventana_precios,
                                  balance_base, n_trades_total, cfg))

    # Fin de datos
    _guardar_checkpoint(estado, cfg)
    n_trades_total += _flush_json_list(trades_log, cfg.CARPETA_RESOURCES / 'trades.json')
    _flush_json_list(events_log, cfg.CARPETA_RESOURCES / 'events.json')

    dur = time.time() - t_inicio
    print(f'\n{"═"*60}')
    if estado.get('stop_out'):
        print(f' STOP OUT — cuenta quemada tras {velas_procesadas} velas procesadas')
    else:
        print(f' Backtest completado: {velas_procesadas} velas procesadas')
    print(f' Capital final:       {estado["capital"]:.2f} USD '
          f'(inicio: {cfg.capital_inicial:.2f})')
    n_oa = sum(len(e['OA']) for e in estado['por_activo'].values())
    print(f' Posiciones abiertas al cierre: {n_oa}  (sin cerrar — fecha_fin=F)')
    print(f' Tiempo total: {_fmt_dur(dur)}')
    print(f'{"═"*60}')


# ─── Entry point ──────────────────────────────────────────────────────────────

if __name__ == '__main__':
    from config import X4_VERSION_ACTIVA

    parser = argparse.ArgumentParser(description='X4 Backtester')
    parser.add_argument('--version', type=str, default=X4_VERSION_ACTIVA,
                        help=f'Versión a ejecutar (default: {X4_VERSION_ACTIVA})')
    parser.add_argument('--reset', action='store_true',
                        help='Partir de cero: limpia la carpeta de resultados de la versión (checkpoint, trades, events, equity, caché de soportes y logs)')
    args = parser.parse_args()

    cfg = _cargar_config(args.version)
    ejecutar_backtest(cfg, reset=args.reset)
