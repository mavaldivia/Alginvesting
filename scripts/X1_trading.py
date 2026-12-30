"""
X1_trading.py

Loop de trading semi-automático. Lee los N soportes generados por X0 y gestiona
órdenes en MetaTrader5 en tiempo real.

Por cada ciclo y activo, con el mercado abierto:
  A) Si el conjunto de soportes cambió (caso a): reemplaza el total de órdenes pendientes
     (OE) en 3 pasos, sin dejar nunca la zona cercana al precio sin cobertura
  B) Si no cambió: crea nuevas órdenes de compra pendientes (buy limit) en los soportes
     bajo el precio actual con suficiente margen, y poda las OE sobrantes si hay más
     que el N configurado (caso c)
  C) Gestiona el trailing stop en posiciones abiertas
  D) Cierra posiciones cuya pérdida supere perdida_max
  E) Registra las OE que el bróker eliminó por su cuenta (ej. '[session closed]')
  F) Elimina las OE de activos que no están en VALORES (OE > O0), antes del loop por activo

Con `--hipotesis` (`[X5V5-W3]`) los soportes, A, B, la pérdida máxima y el tope de OA de cada activo salen de su mejor
hipótesis de X5 v5 (`X1_hipotesis.py`) y no de X0 ni de `config.py`; los datos los deja `X0 --solo-datos`. Con
`--activos BTCUSD ...` solo esos operan así y los demás cancelan sus OE (sus OA se siguen cuidando).

Uso:
    python X1_trading.py
    python X1_trading.py --hipotesis [--activos BTCUSD]
"""

import argparse
import datetime
import json
import math
import os
import re
import sys
import time
import traceback
import warnings

import pandas as pd

import MetaTrader5 as mt5

warnings.filterwarnings('ignore')

from config import (
    CARPETA_LOGS_X1,
    CARPETA_N_PROD,
    VALORES, A, B, TS, PERDIDA_MAX, TOPE_OA_FRACCION, tope_oa_fraccion,
    LOTAJES, MIN_LOTAJES, UNITS, OFFSET_TRAILING,
    ICONOS_VALOR,
    n_sizes_ejecucion as n_sizes,
    X1_RETRY_BLOQUEADOS_S,
    X1_REEMPLAZO_FRACCION_INICIAL,
    X1_RETRY_RETCODE_MAX,
    X1_RETRY_RETCODE_SLEEP_S,
    X1_COMPACTAR_LOG_S,
    X1_LOG_CAMBIOS_MAX,
    X1_ELIMINADAS_BROKER_CADA_S,
    X1_ELIMINADAS_BROKER_VENTANA_H,
    soporte_de_orden as _soporte_de_orden,
)
from reglas_ordenes import Decision, cupo_oa, distancia_usd, limitar_oe, oe_a_liberar, pausa_por_stop


def _fmt_valor(valor: str) -> str:
    """Formato uniforme 'ícono valor' (ej. '₿ BTCUSD') para mostrar un activo en cualquier print de X1."""
    return f'{ICONOS_VALOR.get(valor, "?")} {valor}'


def _imprimir_tabla_reemplazo(valor: str, filas: list):
    """Imprime en una tabla alineada las filas (etiqueta, cantidad, desde, hasta, lotaje_total)
    del reemplazo O0→OE — reemplaza los 3 prints sueltos de antes por una sola vista por activo."""
    print(f'\n\n  {_fmt_valor(valor)}')
    print(f'  {"":<12}| {"#":^5}| {"Desde":^14}| {"Hasta":^14}| {"Lotaje total":^14}')
    for etiqueta, cantidad, desde, hasta, lotaje_total in filas:
        print(f'  {etiqueta:<12}| {cantidad:^5}| {desde:^14.2f}| {hasta:^14.2f}| {lotaje_total:^14.2f}')


class LimiteOrdenesError(Exception):
    """MT5 rechazó la orden por límite de posiciones/órdenes pendientes en la cuenta
    (retcode 10040) — hay demasiadas OA+OE abiertas simultáneamente."""


_ultimo_print_error = {}  # {(symbol, clave): timestamp} — throttle de prints de error MT5


def _print_throttled(symbol: str, clave, mensaje: str, intervalo: float = X1_RETRY_BLOQUEADOS_S):
    """Imprime mensaje solo si no se avisó el mismo (symbol, clave) hace menos de intervalo
    segundos. Evita spam cuando un retcode de MT5 (ej. servidor con autotrading deshabilitado)
    se repite en cada ciclo mientras persiste — sin ocultar que sigue ocurriendo."""
    ahora = time.time()
    if ahora - _ultimo_print_error.get((symbol, clave), 0) >= intervalo:
        print(mensaje)
        _ultimo_print_error[(symbol, clave)] = ahora


_mercado_cerrado_notificado = {}  # {symbol: bool} — estado de la notificación única por cierre de sesión


def _es_cierre_mercado(retcode, comment) -> bool:
    """True si (retcode, comment) indica que la sesión del símbolo está cerrada en el
    bróker (ej. retcode=10018 'Market closed', retcode=10044 'session closed') —
    distinto de trade_mode/tick (ver mercado_abierto), que puede seguir reportando el
    símbolo como operable un rato después de que la sesión real ya cerró."""
    return retcode == 10018 or bool(comment and 'closed' in comment.lower())


def _marcar_mercado_cerrado(symbol: str, retcode, comment) -> None:
    """Notifica el cierre de mercado de `symbol` una sola vez por bloque de cierre
    (una noche, un fin de semana, un feriado) — mientras el estado se mantenga en
    cerrado, los demás callers que detecten el mismo cierre (ejecutar_orden,
    _cancelar_orden, reemplazar_ordenes_espera) no imprimen nada más. Se resetea
    al reiniciar X1: si el mercado ya está cerrado al arrancar, avisa una vez."""
    if not _mercado_cerrado_notificado.get(symbol):
        print(f'\n\n  {_fmt_valor(symbol)}: mercado cerrado (retcode={retcode}, comment={comment}) — '
              f'sin más avisos hasta que reabra')
        _mercado_cerrado_notificado[symbol] = True


def _marcar_mercado_abierto(symbol: str) -> None:
    """Contraparte de _marcar_mercado_cerrado: se llama ante una orden real
    ejecutada con éxito, la única prueba fehaciente de que la sesión reabrió."""
    if _mercado_cerrado_notificado.get(symbol):
        print(f'\n\n  {_fmt_valor(symbol)}: mercado reabrió')
        _mercado_cerrado_notificado[symbol] = False


_ejecuciones_pendientes = {}  # {valor: {'precios': [...], 'lotaje': float, 'ultima': timestamp}}


def _acumular_ejecucion(valor: str, precios: list, lotaje: float) -> None:
    """Acumula precios ejecutados de `valor` en vez de imprimirlos de inmediato.
    crear_ordenes_espera se llama una vez por ciclo del loop (TS=0.01s de default)
    y en el régimen normal (precio avanzando de forma continua) cruza un soporte
    nuevo a la vez — sin esto, cada ciclo imprimiría su propia línea de '1 orden
    ejecutada'. _flush_ejecuciones_pendientes vuelca el acumulado a una sola línea
    cuando pasan X1_COMPACTAR_LOG_S segundos sin ejecuciones nuevas para `valor`."""
    pendiente = _ejecuciones_pendientes.setdefault(valor, {'precios': [], 'lotaje': lotaje})
    pendiente['precios'].extend(precios)
    pendiente['lotaje'] = lotaje
    pendiente['ultima'] = time.time()


def _flush_ejecuciones_pendientes(forzar: bool = False) -> None:
    """Imprime (y limpia) el resumen acumulado de cada activo cuyo último aporte
    ya lleva más de X1_COMPACTAR_LOG_S segundos (o todos, si forzar=True — usado
    al salir del loop principal para no perder el último tramo acumulado)."""
    ahora = time.time()
    for valor in list(_ejecuciones_pendientes):
        pendiente = _ejecuciones_pendientes[valor]
        if forzar or (ahora - pendiente['ultima']) >= X1_COMPACTAR_LOG_S:
            precios = pendiente['precios']
            print(f'\n\n  {_fmt_valor(valor)}: {len(precios)} órdenes ejecutadas desde {min(precios)} hasta {max(precios)}  '
                  f'lotaje={pendiente["lotaje"]}')
            del _ejecuciones_pendientes[valor]


def _log_traceback(contexto: str) -> None:
    """Imprime el traceback completo de la excepción en curso y lo agrega a
    resources/x1/logs/errores.log — el ciclo sigue igual (el except que rodea
    esta llamada ya decide seguir), pero sin el traceback completo diagnosticar
    una caída recurrente depende de reproducirla."""
    CARPETA_LOGS_X1.mkdir(parents=True, exist_ok=True)
    ts = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    tb = traceback.format_exc()
    print(f'[{ts}] {contexto}\n{tb}')
    with open(CARPETA_LOGS_X1 / 'errores.log', 'a') as f:
        f.write(f'\n[{ts}] {contexto}\n{tb}')


# ─── Utilidades ───────────────────────────────────────────────────────────────

def json_act(file_path: str, variable=None, mode: str = 'open'):
    """Guarda (mode='save') o carga (mode='open') una lista de soportes en disco como JSON.

    El guardado es atómico (escribe a un .tmp y hace os.replace) para que un lector
    concurrente nunca vea el archivo truncado a mitad de escritura. No imprime en
    errores de lectura: el retry vive en `leer_lista_N`, que ya loguea si agota
    sus intentos (mismo patrón "silencioso hasta el último intento" que el
    `json_act` de X0_data_supports.py).
    """
    path = f'{file_path}.json'
    if mode == 'save':
        try:
            tmp_path = f'{path}.tmp'
            with open(tmp_path, 'w') as f:
                json.dump(sorted(variable), f)
            os.replace(tmp_path, path)
            return None
        except Exception as e:
            print(f'Error json_act (save, {path}): {e}')
            raise
    with open(path, 'r') as f:
        return json.load(f)


def leer_lista_N(valor: str, N: int) -> list:
    """
    Lee el conjunto de N soportes desde el JSON generado por X0.
    Si el archivo no existe todavía (activo recién agregado, X0 aún no generó su
    primer conjunto_N), falla al instante sin reintentar: con TS tan bajo (ver
    config.py) reintentar 12x5s bloquearía el loop completo —y a todos los demás
    VALORES— por 60s en cada iteración mientras X0 no lo genere.
    Si el archivo existe pero no se puede leer, sí reintenta hasta 12 veces con
    pausa de 5s, por si X0 lo está reescribiendo en ese instante (OneDrive puede
    extender la ventana de lock/sync más allá de la propia escritura del proceso).
    """
    json_path = CARPETA_N_PROD / f'{valor}_{N}.json'
    if not json_path.exists():
        raise FileNotFoundError(f'{json_path} no existe todavía')
    ultimo_error = None
    for _ in range(12):
        try:
            lista_N = json_act(str(CARPETA_N_PROD / f'{valor}_{N}'))
            return [round(n, 2) for n in lista_N]
        except (json.JSONDecodeError, PermissionError, OSError) as e:
            ultimo_error = e
            print(f'\n\n{_fmt_valor(valor)}_{N}: lock transitorio al leer soportes ({e}), reintentando...')
            time.sleep(5)
    print(f'Error leer_lista_N ({json_path}): agotados 12 intentos — último error: {ultimo_error}')
    raise FileNotFoundError(f'No se encontró (o no se pudo leer) {json_path} después de 12 intentos')


# ─── Funciones MT5 ────────────────────────────────────────────────────────────

def obtener_precio_actual(valor: str, modo: str = 'B') -> float:
    """modo='B' → bid (precio de venta del mercado, precio de compra para nosotros)."""
    tick = mt5.symbol_info_tick(valor)
    if tick is None:
        raise RuntimeError(f'symbol_info_tick({valor}) retornó None: {mt5.last_error()}')
    return tick.bid if modo == 'B' else tick.ask


def obtener_spread(valor: str) -> float:
    """Diferencia ask-bid vigente, en unidades de precio (no points). Los soportes de
    X0 se calculan sobre OHLC basado en bid, pero un buy limit se activa cuando el
    ASK llega a su precio — declararlo en el soporte puro lo activaría antes de que
    el bid (el precio que realmente nos interesa) lo alcance. Por eso se declara en
    soporte + spread: se activa justo cuando el bid llega al soporte real."""
    tick = mt5.symbol_info_tick(valor)
    if tick is None:
        raise RuntimeError(f'symbol_info_tick({valor}) retornó None: {mt5.last_error()}')
    return tick.ask - tick.bid


def _servidor_ahora() -> int:
    """Aproxima la hora del servidor MT5 como el tick más reciente entre todos los
    símbolos. Los 24/7 (crypto) siempre están frescos, así que su timestamp sirve
    de reloj para medir cuán atrasado está el último tick de un símbolo cerrado."""
    ultimo = 0
    for v in VALORES:
        t = mt5.symbol_info_tick(v)
        if t is not None and t.time > ultimo:
            ultimo = t.time
    return ultimo


def mercado_abierto(valor: str, max_staleness_s: int = 300) -> bool:
    """True si el símbolo permite operar Y su sesión está abierta ahora.

    `trade_mode` es solo el permiso de trading del símbolo — los brokers lo dejan
    en FULL fuera del horario de la bolsa, así que no distingue sesión abierta de
    cerrada. Se compara además la frescura del último tick contra la hora del
    servidor (`_servidor_ahora`): si el último tick del símbolo está más de
    `max_staleness_s` atrasado, la sesión está cerrada aunque `trade_mode` sea FULL.
    Si todos los ticks estuvieran atrasados (broker caído), degrada a permitir."""
    info = mt5.symbol_info(valor)
    if info is None or info.trade_mode != mt5.SYMBOL_TRADE_MODE_FULL:
        return False
    tick = mt5.symbol_info_tick(valor)
    if tick is None or tick.time == 0:
        return False
    return (_servidor_ahora() - tick.time) <= max_staleness_s


def _cierre_historico(ticket: int) -> tuple:
    """Precio y ganancia reales de una posición ya cerrada, vía el historial de
    deals de MT5 (el deal de salida, DEAL_ENTRY_OUT). Retorna (None, None) si
    el historial todavía no tiene el deal de salida."""
    deals = mt5.history_deals_get(position=ticket)
    if not deals:
        return None, None
    salidas = [d for d in deals if d.entry == mt5.DEAL_ENTRY_OUT]
    if not salidas:
        return None, None
    return salidas[-1].price, salidas[-1].profit


def _informar_cierre(valor: str, ticket: int, info: dict) -> None:
    """Imprime lotaje, precio de apertura, precio de cierre y ganancia al detectar
    que una OA pasó a OC — por perdida_max, trailing stop (SL ejecutado por el
    broker) o cierre externo. Única fuente para esta transición: cubre las tres
    causas sin duplicar el print entre ellas."""
    precio_cierre, ganancia = _cierre_historico(ticket)
    pc_str = f'{precio_cierre:.2f}' if precio_cierre is not None else 'desconocido'
    g_str = f'${ganancia:.2f}' if ganancia is not None else 'desconocida'
    print(f'  [OA > OC] {_fmt_valor(valor)}  ticket={ticket}  lotaje={info["lote"]}  '
          f'precio_apertura={info["precio_apertura"]:.2f}  precio_cierre={pc_str}  ganancia={g_str}')


def obtener_conjuntos_actuales(valor: str, dic_seguimiento: dict, pos_info: dict,
                                valores_inicializados: set) -> tuple:
    """
    Devuelve las posiciones abiertas (OA) y órdenes pendientes (OE) actuales en MT5.
    Limpia dic_seguimiento de posiciones que ya fueron cerradas externamente.
    `pos_info` (ticket → lote/precio_apertura) se actualiza con las OA vivas: al
    ver un ticket nuevo informa la transición OE > OA (la única forma de abrir
    una posición en X1 es que una buy limit se ejecute), y al detectar que un
    ticket ya no está abierto, informa la transición OA > OC. `valores_inicializados`
    evita el falso positivo de reportar OE > OA para posiciones que ya estaban
    abiertas antes de arrancar X1 (primer ciclo de cada activo no notifica).
    """
    actual_OA = mt5.positions_get(symbol=valor)
    if actual_OA is None:
        raise RuntimeError(f'positions_get({valor}) retornó None: {mt5.last_error()}')
    actual_OE = mt5.orders_get(symbol=valor)
    if actual_OE is None:
        raise RuntimeError(f'orders_get({valor}) retornó None: {mt5.last_error()}')

    lista_OA = [_soporte_de_orden(p) for p in actual_OA]
    lista_OE = [_soporte_de_orden(o) for o in actual_OE]

    ya_inicializado = valor in valores_inicializados
    valores_inicializados.add(valor)

    actual_tickets = {p.ticket for p in actual_OA}
    for p in actual_OA:
        if p.ticket not in pos_info:
            if ya_inicializado:
                print(f'  [OE > OA] {_fmt_valor(valor)}  ticket={p.ticket}  lotaje={p.volume}  ejecutada @ {p.price_open:.2f}')
            pos_info[p.ticket] = {'valor': valor, 'lote': p.volume, 'precio_apertura': p.price_open}

    tickets_previos = [t for t, info in pos_info.items() if info['valor'] == valor]
    for ticket in tickets_previos:
        if ticket not in actual_tickets:
            _informar_cierre(valor, ticket, pos_info.pop(ticket))

    if valor in dic_seguimiento:
        for ticket in list(dic_seguimiento[valor]):
            if ticket not in actual_tickets:
                print(f'Posición cerrada externamente, eliminando de seguimiento: valor={_fmt_valor(valor)}, ticket={ticket}')
                dic_seguimiento[valor].remove(ticket)

    return lista_OA, lista_OE, actual_OA, actual_OE, dic_seguimiento


def _cancelar_orden(orden, valor: str) -> bool:
    """Cancela una orden pendiente (buy limit) en MT5. Retorna True si se canceló."""
    request = {
        'action': mt5.TRADE_ACTION_REMOVE,
        'order': orden.ticket,
        'symbol': valor,
        'type': orden.type,
        'position': orden.position_id,
        'comment': 'Eliminacion de orden',
    }
    result = mt5.order_send(request)
    if result is None:
        _print_throttled(valor, 'order_send_none',
                          f'\n\n  {_fmt_valor(valor)}: order_send failed: {mt5.last_error()}')
        return False
    if result.retcode != mt5.TRADE_RETCODE_DONE:
        comment = result._asdict().get('comment')
        if _es_cierre_mercado(result.retcode, comment):
            _marcar_mercado_cerrado(valor, result.retcode, comment)
        else:
            _print_throttled(valor, result.retcode,
                              f'\n\n  {_fmt_valor(valor)}: Error al eliminar orden {orden.ticket}: retcode={result.retcode}')
        return False
    return True


def generate_request_buy_limit(valor: str, order_type, volumen: float, precio: float,
                                soporte: float, sl: float = 0) -> dict:
    """`precio` es el nivel real enviado a MT5 (soporte + spread del instante). `soporte`
    es el nivel puro de X0 (lista_N) y se guarda en el comment para que
    `_soporte_de_orden` lo recupere más tarde sin depender de qué spread estaba
    vigente al colocar la orden — el spread cambia con el tiempo."""
    request = {
        'action': mt5.TRADE_ACTION_PENDING,
        'symbol': valor,
        'volume': volumen,
        'type': order_type,
        'price': precio,
        'deviation': 10,
        'magic': 123456,
        'comment': f'P0={soporte}',
        'type_time': mt5.ORDER_TIME_GTC,
        'type_filling': mt5.ORDER_FILLING_FOK,
    }
    if sl != 0:
        request['sl'] = float(sl)
    return request


def ejecutar_orden(request: dict, symbol: str, volumen: float, precio: float) -> tuple:
    """Retorna (ok, retcode, comment) — a diferencia de un bool simple, expone el
    retcode real para que callers que necesitan diagnosticar un fallo inesperado
    (ej. reemplazar_ordenes_espera tras confirmar que el mercado acepta órdenes)
    puedan reportarlo sin volver a golpear MT5."""
    if 'sl' in request:
        request['sl'] = float(round(request['sl'], 0))

    if volumen == 0:
        print('  Orden no ejecutada: volumen = 0')
        return False, None, 'volumen = 0'

    for intento in range(1, X1_RETRY_RETCODE_MAX + 1):
        result = mt5.order_send(request)
        try:
            if result.retcode != mt5.TRADE_RETCODE_DONE:
                result_dict = result._asdict()
                comment = result_dict.get('comment')
                if _es_cierre_mercado(result.retcode, comment):
                    _marcar_mercado_cerrado(symbol, result.retcode, comment)
                    return False, result.retcode, comment
                if result.retcode == 10040:  # límite de posiciones/órdenes pendientes de la cuenta
                    raise LimiteOrdenesError(f'{symbol}: límite de órdenes en la cuenta (retcode 10040)')
                if result.retcode in [10006]:  # rechazo transitorio del bróker: reintenta
                    if intento < X1_RETRY_RETCODE_MAX:
                        print(f'\n\n  {_fmt_valor(symbol)}: retcode={result.retcode} comment={comment} — '
                              f'reintento {intento}/{X1_RETRY_RETCODE_MAX} en {X1_RETRY_RETCODE_SLEEP_S}s')
                        time.sleep(X1_RETRY_RETCODE_SLEEP_S)
                        continue
                    return False, result.retcode, comment
                _print_throttled(symbol, result.retcode,
                                  f'\n\n  {_fmt_valor(symbol)}: Error al ejecutar orden: retcode={result.retcode}, comment={comment}')
                return False, result.retcode, comment
            else:
                _marcar_mercado_abierto(symbol)
                return True, result.retcode, ''
        except LimiteOrdenesError:
            raise
        except Exception as e:
            _print_throttled(symbol, 'excepcion', f'\n\n  {_fmt_valor(symbol)}: Excepción en ejecutar_orden: {e}')
            return False, None, str(e)


def liberar_orden_lejana(dic_bloqueados: dict, distancia_nueva: float):
    """Ante el límite de posiciones/órdenes pendientes de la cuenta (retcode 10040),
    cancela el buy limit más lejano del precio actual entre TODOS los activos con
    mercado abierto — libera espacio para priorizar los soportes más cercanos, sin
    importar qué activo sea dueño de la orden lejana. Solo cancela si esa OE está más
    lejos que la nueva (`distancia_nueva`, en USD, igual medida que las OE): si la nueva
    es la más lejana, no se toca nada y la nueva se queda en O0 (`oe_a_liberar`).
    Marca el precio cancelado como temporalmente bloqueado.

    Los activos con mercado cerrado (sin ticks frescos, o que ya rechazaron una orden con
    `session closed`) quedan excluidos: su último precio (bid) queda
    stale desde el cierre, así que la distancia calculada no refleja el precio real
    y puede aparentar ser la "más lejana" solo por el tiempo transcurrido sin ticks
    (ej. una acción recién cerrada) — cancelaría una OE que no debería tocarse hasta
    que el mercado reabra, igual que ya evita reemplazar_ordenes_espera / podar_ordenes_saturacion.

    Retorna (symbol, precio) de la orden liberada, o None si no había nada que liberar.
    """
    todas_OE = mt5.orders_get() or []
    candidatas = [o for o in todas_OE if o.type == mt5.ORDER_TYPE_BUY_LIMIT]

    ordenes, distancias = {}, {}
    for orden in candidatas:
        if orden.symbol not in LOTAJES:
            continue
        # Fuera de la sesión pueden seguir llegando ticks (mercado_abierto True) y el bróker deja cancelar pero no
        # volver a poner: sin este segundo filtro el activo amanece sin OE (demo TSLA, diciembre 2026).
        if not mercado_abierto(orden.symbol) or _mercado_cerrado_notificado.get(orden.symbol):
            continue
        try:
            P0 = obtener_precio_actual(orden.symbol, modo='B')
        except RuntimeError:
            continue
        ordenes[orden.ticket] = orden
        distancias[orden.ticket] = distancia_usd(P0, orden.price_open, LOTAJES[orden.symbol], UNITS[orden.symbol])

    ticket = oe_a_liberar(distancia_nueva, distancias)
    if ticket is None:
        return None
    mas_lejana, mayor_distancia = ordenes[ticket], distancias[ticket]

    request = {
        'action': mt5.TRADE_ACTION_REMOVE,
        'order': mas_lejana.ticket,
        'symbol': mas_lejana.symbol,
        'type': mas_lejana.type,
        'position': mas_lejana.position_id,
        'comment': 'Liberacion por limite ordenes',
    }
    result = mt5.order_send(request)
    if result is None or result.retcode != mt5.TRADE_RETCODE_DONE:
        return None

    symbol = mas_lejana.symbol
    precio = _soporte_de_orden(mas_lejana)
    dic_bloqueados.setdefault(symbol, {})[precio] = time.time()
    print(f'  Límite de órdenes alcanzado: liberando {_fmt_valor(symbol)} @ {precio:.2f}  lotaje={mas_lejana.volume_initial} '
          f'(distancia {mayor_distancia:.2f} USD) para priorizar soportes cercanos')
    return symbol, precio


def _ejecutar_con_liberacion(request: dict, symbol: str, volumen: float, precio: float,
                              dic_bloqueados: dict, silent: bool = False) -> tuple:
    """Envuelve ejecutar_orden: si MT5 rechaza por límite de posiciones/órdenes de la
    cuenta (retcode 10040), libera la orden más lejana del precio (de cualquier activo,
    vía liberar_orden_lejana) solo si está más lejos que la nueva, y reintenta una vez.
    Si no hay nada que liberar o el reintento vuelve a chocar con el límite, bloquea
    `precio` temporalmente — se reintenta recién pasado X1_RETRY_BLOQUEADOS_S.

    silent=True omite el print individual del bloqueo (usado por crear_ordenes_espera,
    que ya imprime un resumen agregado por activo al final del ciclo).

    Retorna (ok, retcode, comment) del último intento."""
    retcode, comment = 10040, 'límite de órdenes en la cuenta'
    try:
        ok, retcode, comment = ejecutar_orden(request, symbol, volumen, precio)
        if ok:
            return True, retcode, comment
    except LimiteOrdenesError:
        pass

    try:
        distancia_nueva = distancia_usd(obtener_precio_actual(symbol, modo='B'), precio, volumen, UNITS[symbol])
    except RuntimeError:
        distancia_nueva = None
    if distancia_nueva is not None and liberar_orden_lejana(dic_bloqueados, distancia_nueva) is not None:
        try:
            ok, retcode, comment = ejecutar_orden(request, symbol, volumen, precio)
            if ok:
                return True, retcode, comment
        except LimiteOrdenesError:
            retcode, comment = 10040, 'límite de órdenes en la cuenta'

    bloqueados_valor = dic_bloqueados.setdefault(symbol, {})
    if not silent and precio not in bloqueados_valor:
        print(f'\n\n  {_fmt_valor(symbol)}: buy limit @ {precio:.2f} bloqueado temporalmente (límite de órdenes en la cuenta)')
    bloqueados_valor[precio] = time.time()
    return False, retcode, comment


def _distancia_ok(Pi: float, P0: float, valor: str, a: float) -> bool:
    """Gate de distancia mínima (en USD, a lotaje MÍNIMO del activo) entre el precio
    actual y un soporte para que valga la pena declarar el buy limit — compartido por
    crear_ordenes_espera y reemplazar_ordenes_espera, ver docstring de la primera."""
    return (P0 - Pi) * MIN_LOTAJES[valor] * UNITS[valor] >= a


def crear_ordenes_espera(lista_OA: list, lista_OE: list, lista_N: list,
                          valor: str, a: float, lotajes: dict,
                          dic_bloqueados: dict):
    """
    Para cada soporte en lista_N que no tenga ya una orden activa o pendiente,
    crea una orden buy limit si el precio actual está al menos a distancia `a` USD por
    encima, evaluado a lotaje MÍNIMO del activo (`MIN_LOTAJES[valor]`) — independiente
    de `LOTAJES_M`/`lotajes[valor]` (el lotaje configurado para operar). Así el gap
    de activación no se relaja si se sube el multiplicador de lote: es una propiedad
    del activo (cuán lejos hay que estar del soporte para que valga la pena declarar
    la orden), no del tamaño de la posición que se abriría.

    Si la cuenta alcanza su límite de posiciones/órdenes (retcode 10040), se libera
    la orden más lejana del precio entre todos los activos y se reintenta una vez
    (`_ejecutar_con_liberacion`); los soportes bloqueados temporalmente (en
    `dic_bloqueados[valor]`) no se reintentan hasta pasado X1_RETRY_BLOQUEADOS_S.

    lista_N ya viene redondeada a 2 decimales (leer_lista_N) pero X0 optimiza a
    precisión float completa: dos soportes distintos pueden colapsar al mismo precio
    redondeado. Se deduplica antes de iterar para no crear más de una OE por precio
    en la misma pasada (el chequeo `Pi in lista_OAE` es un snapshot fijo tomado al
    inicio de la función y no ve las órdenes que este mismo loop ya creó).
    """
    P0 = obtener_precio_actual(valor, modo='B')
    spread = obtener_spread(valor)
    lista_OAE = lista_OA + lista_OE
    ejecutadas = []
    bloqueadas = []
    intentos = 0
    bloqueados_valor = dic_bloqueados.setdefault(valor, {})

    for Pi in sorted(set(lista_N), reverse=True):
        if Pi in lista_OAE:
            continue
        ts_bloqueo = bloqueados_valor.get(Pi)
        if ts_bloqueo is not None and (time.time() - ts_bloqueo) < X1_RETRY_BLOQUEADOS_S:
            continue
        if not _distancia_ok(Pi, P0, valor, a):
            continue
        request = generate_request_buy_limit(
            valor,
            order_type=mt5.ORDER_TYPE_BUY_LIMIT,
            volumen=lotajes[valor],
            precio=round(Pi + spread, 2),
            soporte=Pi,
        )
        intentos += 1
        ok, _retcode, _comment = _ejecutar_con_liberacion(request, valor, lotajes[valor], Pi, dic_bloqueados, silent=True)
        if ok:
            ejecutadas.append(Pi)
            bloqueados_valor.pop(Pi, None)
        elif Pi in bloqueados_valor:
            bloqueadas.append(Pi)

    if ejecutadas:
        _acumular_ejecucion(valor, ejecutadas, lotajes[valor])
    if bloqueadas:
        print(f'\n\n  {_fmt_valor(valor)}: {len(bloqueadas)} buy limits bloqueados temporalmente entre '
              f'{min(bloqueadas):.2f} y {max(bloqueadas):.2f}  lotaje={lotajes[valor]}  (límite de órdenes en la cuenta)')

    return ejecutadas, intentos


def _colocar_orden_real(Pi: float, spread: float, valor: str, lotajes: dict, dic_bloqueados: dict) -> tuple:
    """Intenta colocar un buy limit real en Pi + spread (order_send vía _ejecutar_con_liberacion,
    no un dry-run). Retorna (ok, retcode, comment)."""
    request = generate_request_buy_limit(
        valor, order_type=mt5.ORDER_TYPE_BUY_LIMIT, volumen=lotajes[valor],
        precio=round(Pi + spread, 2), soporte=Pi,
    )
    return _ejecutar_con_liberacion(request, valor, lotajes[valor], Pi, dic_bloqueados, silent=True)


_lineas_log_cambios = {}  # {valor: int} — líneas vigentes en cambios_{VALOR}.jsonl, contadas una vez al primer uso


def _registrar_cambio(valor: str, lista_N: list, lista_OA_antes: list, cambio: dict,
                      dic_bloqueados: dict) -> None:
    """Agrega a resources/x1/logs/cambios_{VALOR}.jsonl la foto de un reemplazo O0/OE
    (una línea JSON por evento, solo los últimos X1_LOG_CAMBIOS_MAX por activo).

    Se llama justo después de imprimir la tabla resumen de `reemplazar_ordenes_espera`.
    El estado "despues" se relee de MT5 en vez de derivarse de lo que X1 cree haber
    hecho, así que comparar el "despues" de un evento con el "antes" del siguiente
    muestra OE que desaparecieron entre ambos sin que X1 las tocara (broker, margen).

    O0 no existe como objeto en X1: aquí es lista_N menos OE y OA, o sea todo soporte
    sin orden, incluidos los bloqueados por límite de cuenta o sobre el umbral.

    Un fallo del log (lock de OneDrive, disco) no debe cortar el ciclo del activo —
    saltaría trailing_stop y controlar_perdida_max de ese ciclo—, por eso no propaga."""
    try:
        tick = mt5.symbol_info_tick(valor)
        OE_despues = mt5.orders_get(symbol=valor) or ()
        OA_despues = mt5.positions_get(symbol=valor) or ()
        oe_antes = cambio['oe_antes']
        oa_antes = sorted(lista_OA_antes)
        oe_despues = sorted(_soporte_de_orden(o) for o in OE_despues)
        oa_despues = sorted(_soporte_de_orden(p) for p in OA_despues)

        def _o0(oe, oa):
            return sorted(set(lista_N) - set(oe) - set(oa))

        json_x0 = CARPETA_N_PROD / f'{valor}_{n_sizes[valor]}.json'   # no existe en el modo `--hipotesis`
        ahora = time.time()
        evento = {
            'ts': datetime.datetime.now().isoformat(timespec='seconds'),
            'valor': valor,
            'p0': tick.bid,
            'spread': round(tick.ask - tick.bid, 4),
            'tick_ts_servidor': tick.time,
            'mercado_abierto': mercado_abierto(valor),
            'x0_json_mtime': (datetime.datetime.fromtimestamp(json_x0.stat().st_mtime).isoformat(timespec='seconds')
                              if json_x0.exists() else None),
            'umbral': cambio['umbral'],
            'lista_N': sorted(lista_N),
            'entrantes': cambio['entrantes'],
            'colocadas': sorted(cambio['colocadas']),
            'eliminadas': sorted(cambio['eliminadas']),
            'no_eliminadas': sorted(set(cambio['salientes']) - set(cambio['eliminadas'])),
            'fallas': cambio['fallas'],
            'antes': {'o0': _o0(oe_antes, oa_antes), 'oe': oe_antes, 'oa': oa_antes},
            'despues': {'o0': _o0(oe_despues, oa_despues), 'oe': oe_despues, 'oa': oa_despues},
            'oa_detalle': [
                {'ticket': p.ticket, 'soporte': _soporte_de_orden(p), 'precio_apertura': p.price_open,
                 'volumen': p.volume, 'sl': p.sl, 'ganancia': p.profit}
                for p in OA_despues
            ],
            'bloqueados': sorted(p for p, t in dic_bloqueados.get(valor, {}).items()
                                  if ahora - t < X1_RETRY_BLOQUEADOS_S),
            'ordenes_cuenta': mt5.orders_total(),
            'posiciones_cuenta': mt5.positions_total(),
        }

        CARPETA_LOGS_X1.mkdir(parents=True, exist_ok=True)
        path = CARPETA_LOGS_X1 / f'cambios_{valor}.jsonl'
        if valor not in _lineas_log_cambios:
            with open(path, 'a+', encoding='utf-8') as f:
                f.seek(0)
                _lineas_log_cambios[valor] = sum(1 for _ in f)
        with open(path, 'a', encoding='utf-8') as f:
            f.write(json.dumps(evento, separators=(',', ':')) + '\n')
        _lineas_log_cambios[valor] += 1

        if _lineas_log_cambios[valor] > X1_LOG_CAMBIOS_MAX:
            lineas = path.read_text(encoding='utf-8').splitlines()[-X1_LOG_CAMBIOS_MAX:]
            tmp = path.with_suffix('.jsonl.tmp')
            tmp.write_text('\n'.join(lineas) + '\n', encoding='utf-8')
            os.replace(tmp, path)
            _lineas_log_cambios[valor] = len(lineas)
    except Exception:
        _log_traceback(f'Error registrando cambio de {valor} en cambios_{valor}.jsonl')


_tickets_eliminadas_broker = None  # set de tickets ya registrados; se carga de los jsonl en el primer chequeo
_ultimo_chequeo_eliminadas = 0.0
_ESTADOS_ELIMINADA = (mt5.ORDER_STATE_CANCELED, mt5.ORDER_STATE_REJECTED, mt5.ORDER_STATE_EXPIRED)


def _hora_servidor(epoch: int) -> str:
    """Epoch de MT5 (reloj del servidor del bróker, que Exness mantiene en UTC) como texto."""
    return datetime.datetime.fromtimestamp(epoch, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S')


def _registrar_eliminadas_broker() -> None:
    """Agrega a resources/x1/logs/eliminadas_broker_{VALOR}.jsonl las OE que el bróker
    eliminó por su cuenta, y resume por consola una línea por activo y motivo.

    X1 coloca el comment 'P0={soporte}' sin corchetes; cuando el bróker elimina una orden
    le agrega el motivo entre corchetes (ej. 'P0=370.51[session closed]'). Caso típico: el
    precio toca un buy limit con la sesión de trading cerrada (pre-market o primeros
    minutos tras la apertura) — no puede abrir la posición, elimina la OE y la entrada
    se pierde sin que X1 lo note: solo queda un vacío de OE bajo el precio. Las
    cancelaciones propias de X1 (reemplazo, poda, liberación) no llevan corchetes.

    Corre como máximo cada X1_ELIMINADAS_BROKER_CADA_S segundos y consulta las últimas
    X1_ELIMINADAS_BROKER_VENTANA_H horas, deduplicando por ticket (también contra lo ya
    escrito en los jsonl, así un reinicio de X1 no repite eventos).

    Un fallo del log no debe cortar el ciclo del loop principal, por eso no propaga."""
    global _tickets_eliminadas_broker, _ultimo_chequeo_eliminadas
    ahora = time.time()
    if ahora - _ultimo_chequeo_eliminadas < X1_ELIMINADAS_BROKER_CADA_S:
        return
    _ultimo_chequeo_eliminadas = ahora

    try:
        if _tickets_eliminadas_broker is None:
            _tickets_eliminadas_broker = set()
            for valor in VALORES:
                path = CARPETA_LOGS_X1 / f'eliminadas_broker_{valor}.jsonl'
                if path.exists():
                    for linea in path.read_text(encoding='utf-8').splitlines():
                        _tickets_eliminadas_broker.add(json.loads(linea)['ticket'])

        # hasta +1 día: la hora del servidor puede ir adelantada respecto a este equipo
        desde = datetime.datetime.now() - datetime.timedelta(hours=X1_ELIMINADAS_BROKER_VENTANA_H)
        hasta = datetime.datetime.now() + datetime.timedelta(days=1)
        historial = mt5.history_orders_get(desde, hasta)
        if not historial:
            return

        nuevos = {}  # {valor: [evento, ...]}
        for o in historial:
            if (o.symbol not in VALORES or o.type != mt5.ORDER_TYPE_BUY_LIMIT
                    or o.state not in _ESTADOS_ELIMINADA or o.ticket in _tickets_eliminadas_broker):
                continue
            motivo = re.search(r'\[(.+?)\]', o.comment or '')
            if motivo is None:
                continue
            soporte = re.match(r'P0=([\d.]+)', o.comment)
            tick = mt5.symbol_info_tick(o.symbol)
            nuevos.setdefault(o.symbol, []).append({
                'ts': datetime.datetime.now().isoformat(timespec='seconds'),
                'valor': o.symbol,
                'ticket': o.ticket,
                'soporte': round(float(soporte.group(1)), 2) if soporte else round(o.price_open, 2),
                'precio_orden': o.price_open,
                'volumen': o.volume_initial,
                'motivo': motivo.group(1),
                'colocada_servidor': _hora_servidor(o.time_setup),
                'eliminada_servidor': _hora_servidor(o.time_done),
                'p0': tick.bid if tick else None,
                'mercado_abierto': mercado_abierto(o.symbol),
            })

        CARPETA_LOGS_X1.mkdir(parents=True, exist_ok=True)
        for valor, eventos in nuevos.items():
            eventos.sort(key=lambda e: e['eliminada_servidor'])
            path = CARPETA_LOGS_X1 / f'eliminadas_broker_{valor}.jsonl'
            with open(path, 'a', encoding='utf-8') as f:
                for e in eventos:
                    f.write(json.dumps(e, separators=(',', ':')) + '\n')
            _tickets_eliminadas_broker.update(e['ticket'] for e in eventos)

            lineas = path.read_text(encoding='utf-8').splitlines()
            if len(lineas) > X1_LOG_CAMBIOS_MAX:
                tmp = path.with_suffix('.jsonl.tmp')
                tmp.write_text('\n'.join(lineas[-X1_LOG_CAMBIOS_MAX:]) + '\n', encoding='utf-8')
                os.replace(tmp, path)

            por_motivo = {}
            for e in eventos:
                por_motivo.setdefault(e['motivo'], []).append(e['soporte'])
            for motivo, soportes in por_motivo.items():
                print(f'\n\n  {_fmt_valor(valor)}: {len(soportes)} OE eliminadas por el bróker [{motivo}] '
                      f'desde {min(soportes):.2f} hasta {max(soportes):.2f}')
    except Exception:
        _log_traceback('Error registrando OE eliminadas por el bróker')


def reemplazar_ordenes_espera(actual_OE: list, lista_OA: list, lista_N: list, valor: str,
                               lotajes: dict, dic_bloqueados: dict,
                               fraccion_inicial: float = X1_REEMPLAZO_FRACCION_INICIAL, libres: int | None = None):
    """Caso (a): reemplazo total — el conjunto de soportes cambió y hay OE cuyo precio
    ya no está en lista_N. El caller (loop principal) solo llama esto con el mercado
    abierto: eliminar OE sin poder reponerlas dejaría el activo desprotegido.

    Versión anterior (3 intentos de fix: 06cad8e, 5efd7e7, 6c7bc97) validaba con
    `mt5.order_check` (dry-run) antes de tocar cualquier OE, y solo si pasaba ese
    gate eliminaba una primera tanda de salientes. El problema nunca fue la
    precisión del dry-run: `order_check` puede aceptar y el `order_send` real
    fallar igual para TODAS las entrantes (condición transitoria del broker entre
    ambas llamadas) — momento en que la tanda ya eliminada quedaba perdida sin
    reemplazo, exactamente el síntoma reportado. La única forma de no perder OE es
    no eliminar nada hasta haber colocado una orden real con éxito.

    Entrantes "colocables": solo se exige estar bajo el umbral = promedio entre el
    precio actual y la saliente de mayor precio (la salida más cercana al precio).
    No se exige distancia mínima (`_distancia_ok`/delta) como en `crear_ordenes_espera`
    — ese gate, en este caso de reemplazo, dejaba sistemáticamente sin reponer la
    entrante más cercana al precio (la que calza con la saliente que gatilló el
    reemplazo), generando una pérdida neta de OE ciclo a ciclo.

    Flujo actual, sin ningún dry-run:
      1. Probe real: intenta colocar UNA orden real entre las entrantes "colocables",
         de menor a mayor precio — la más lejana del precio actual primero, por ser
         la menos propensa a rechazo por distancia mínima/stops level, igual que el
         razonamiento que tenía el dry-run. Si ninguna se acepta, no se toca ninguna
         OE y se reintenta el próximo ciclo.
      2. Confirmado que el mercado acepta: coloca el `fraccion_inicial` (ej. 20%)
         de mayor precio de las colocables (menos la ya colocada en el probe),
         de menor a mayor — asegura cobertura cerca del precio ANTES de borrar
         nada, y deja la entrante más alta para el final para que coexista lo
         mínimo con la saliente más alta, que se elimina de inmediato después.
      3. Elimina todas las OE salientes (soportes que ya no están en lista_N),
         de mayor a menor.
      4. Coloca el resto (80%) de las colocables, de mayor a menor.

    `libres` (cupo − OA, `[X5V5-W5]`; None sin tope): las OE del activo nunca pasan de ese número. Se colocan solo las
    entrantes que caben, contando las que se quedan, y si salientes y entrantes no caben juntas se elimina antes de
    colocar en vez de después.

    Cualquier fallo de colocación en los pasos 2/4 se reporta explícito con
    retcode: para entonces el mercado ya demostró aceptar órdenes (paso 1), así
    que un fallo puntual ahí es una señal real de anomalía, no ruido esperable.
    """
    salientes = sorted(
        (o for o in actual_OE if _soporte_de_orden(o) not in lista_N),
        key=_soporte_de_orden, reverse=True,
    )
    filas = []
    cambio = {
        'oe_antes': sorted(_soporte_de_orden(o) for o in actual_OE),
        'salientes': [_soporte_de_orden(o) for o in salientes],
        'entrantes': [], 'umbral': None, 'colocadas': [], 'eliminadas': [], 'fallas': [],
    }

    canceladas = []   # salientes eliminadas antes de colocar, por el tope

    def _fila_eliminar_salientes():
        pendientes = [o for o in salientes if o not in canceladas]
        eliminadas = [(_soporte_de_orden(o), o.volume_initial) for o in canceladas]
        eliminadas += [(_soporte_de_orden(o), o.volume_initial) for o in pendientes if _cancelar_orden(o, valor)]
        if eliminadas:
            precios = [p for p, _ in eliminadas]
            cambio['eliminadas'] = precios
            lotaje_total = sum(v for _, v in eliminadas)
            filas.append(('eliminadas', len(eliminadas), min(precios), max(precios), lotaje_total))

    def _fila_total_oe_actual():
        precios_oe = sorted(_soporte_de_orden(o) for o in actual_OE)
        if precios_oe:
            lotaje_total = sum(o.volume_initial for o in actual_OE)
            filas.append(('actuales', len(precios_oe), precios_oe[0], precios_oe[-1], lotaje_total))

    lista_OAE_actual = lista_OA + [_soporte_de_orden(o) for o in actual_OE]
    entrantes = sorted(Pi for Pi in set(lista_N) if Pi not in lista_OAE_actual)
    cambio['entrantes'] = entrantes
    if not entrantes:
        _fila_total_oe_actual()
        _fila_eliminar_salientes()
        if filas:
            _imprimir_tabla_reemplazo(valor, filas)
            _registrar_cambio(valor, lista_N, lista_OA, cambio, dic_bloqueados)
        return

    P0 = obtener_precio_actual(valor, modo='B')
    spread = obtener_spread(valor)
    bloqueados_valor = dic_bloqueados.setdefault(valor, {})
    umbral = (P0 + _soporte_de_orden(salientes[0])) / 2
    cambio['umbral'] = round(umbral, 2)
    colocables = sorted(
        Pi for Pi in entrantes
        if Pi < umbral
        and (bloqueados_valor.get(Pi) is None or (time.time() - bloqueados_valor[Pi]) >= X1_RETRY_BLOQUEADOS_S)
    )
    if not colocables:
        # Sin aviso, esta salida deja salientes vivas y, como hay_salientes sigue True, el
        # caso (b) tampoco corre: el activo queda congelado sin rastro en consola ni log.
        sobre_umbral = [Pi for Pi in entrantes if Pi >= umbral]
        _print_throttled(valor, 'reemplazo_sin_colocables',
                          f'\n\n  {_fmt_valor(valor)}: reemplazo pendiente — ninguna de las {len(entrantes)} entrantes '
                          f'({min(entrantes):.2f}–{max(entrantes):.2f}) es colocable: {len(sobre_umbral)} sobre el umbral '
                          f'{umbral:.2f} y {len(entrantes) - len(sobre_umbral)} bloqueadas  '
                          f'(P0={P0:.2f}, saliente más alta={_soporte_de_orden(salientes[0]):.2f}, {len(salientes)} salientes sin eliminar)')
        recortar_oe(actual_OE, valor, libres)
        return  # nada colocable este ciclo (todo bloqueado o sobre el umbral) — no tocar OE

    if libres is not None:
        quedan = [o for o in actual_OE if _soporte_de_orden(o) in lista_N]
        d = limitar_oe(Decision(tuple(sorted(colocables, reverse=True))),
                       [_soporte_de_orden(o) for o in quedan], libres)
        for o in quedan:
            if _soporte_de_orden(o) in d.cancelar:
                _cancelar_orden(o, valor)
        colocables = sorted(d.poner)
        if not colocables:   # las que se quedan llenan el cupo: solo salen las salientes
            _fila_eliminar_salientes()
            if filas:
                _imprimir_tabla_reemplazo(valor, filas)
                _registrar_cambio(valor, lista_N, lista_OA, cambio, dic_bloqueados)
            return
        vivas = len(quedan) - len(d.cancelar) + len(salientes)
        # El probe necesita un puesto: se libera sacando la saliente más lejana.
        for o in reversed(salientes):
            if vivas < libres:
                break
            if _cancelar_orden(o, valor):
                canceladas.append(o)
                vivas -= 1
        if vivas + len(colocables) > libres:
            fraccion_inicial = 0   # no caben juntas: primero salen las salientes

    # Paso 1: probe real, de menor a mayor precio.
    probada = None
    for Pi in colocables:
        ok, retcode, comment = _colocar_orden_real(Pi, spread, valor, lotajes, dic_bloqueados)
        if ok:
            probada = Pi
            break
        cambio['fallas'].append({'accion': 'colocar', 'precio': Pi, 'retcode': retcode, 'comment': comment})

    if probada is None:
        if not _mercado_cerrado_notificado.get(valor):
            _print_throttled(valor, 'reemplazo_abortado',
                              f'\n\n  {_fmt_valor(valor)}: reemplazo abortado — ninguna de las {len(colocables)} OE candidatas pudo '
                              f'colocarse (mercado no operable pese a trade_mode/tick); no se toca ninguna OE')
        return

    _fila_total_oe_actual()
    orden_colocacion = [1]

    def _colocar_y_notificar(Pi):
        ok, retcode, comment = _colocar_orden_real(Pi, spread, valor, lotajes, dic_bloqueados)
        orden_colocacion[0] += 1
        if not ok:
            cambio['fallas'].append({'accion': 'colocar', 'precio': Pi, 'retcode': retcode, 'comment': comment})
            print(f'\n\n  {_fmt_valor(valor)}: falla al colocar orden #{orden_colocacion[0]} en {Pi:.2f}  '
                  f'lotaje={lotajes[valor]}  retcode={retcode}  comment={comment}  '
                  f'(inesperado: el mercado ya aceptó una orden este ciclo)')
        return ok

    colocables_desc = sorted(colocables, reverse=True)
    corte = math.ceil(len(colocables_desc) * fraccion_inicial)
    tanda_20 = [Pi for Pi in colocables_desc[:corte] if Pi != probada]
    tanda_80 = [Pi for Pi in colocables_desc[corte:] if Pi != probada]

    # De menor a mayor: la entrante más alta del 20% se coloca al final, así convive el
    # mínimo rato con la saliente más alta (que se cancela justo después) y se reduce
    # el riesgo de que ambas se ejecuten juntas.
    ejecutadas = [probada] + [Pi for Pi in reversed(tanda_20) if _colocar_y_notificar(Pi)]
    _fila_eliminar_salientes()
    ejecutadas += [Pi for Pi in tanda_80 if _colocar_y_notificar(Pi)]

    if ejecutadas:
        filas.append(('colocadas', len(ejecutadas), min(ejecutadas), max(ejecutadas), len(ejecutadas) * lotajes[valor]))
    if filas:
        _imprimir_tabla_reemplazo(valor, filas)
        cambio['colocadas'] = ejecutadas
        _registrar_cambio(valor, lista_N, lista_OA, cambio, dic_bloqueados)


def podar_ordenes_saturacion(actual_OE: list, valor: str, max_ordenes: int) -> list:
    """Caso (c): sin reemplazo (caso a) en curso, si hay más OE activas que
    `max_ordenes` elimina las de precio más bajo (las más lejanas del precio
    actual) hasta volver al máximo — evita que el sistema de OE crezca sin límite. Retorna las eliminadas."""
    exceso = len(actual_OE) - max_ordenes
    if exceso <= 0:
        return []
    a_podar = sorted(actual_OE, key=lambda o: o.price_open)[:exceso]
    eliminadas = [o for o in a_podar if _cancelar_orden(o, valor)]
    if eliminadas:
        precios = [round(o.price_open, 2) for o in eliminadas]
        lotaje_total = sum(o.volume_initial for o in eliminadas)
        print(f'\n\n  {_fmt_valor(valor)}: poda por saturación — {len(eliminadas)} OE eliminadas desde {min(precios)} hasta {max(precios)}  lotaje_total={lotaje_total}')
    return eliminadas


def eliminar_oe_fuera_de_valores():
    """OE > O0 para los activos que no están en VALORES: elimina sus buy limits (OE) de la cuenta
    para que todo lo que ocurra en el sistema tenga que ver solo con los activos de config.py.
    No toca las OA de esos activos ni órdenes que no sean buy limit."""
    por_valor = {}
    for o in mt5.orders_get() or ():
        if o.symbol not in VALORES and o.type == mt5.ORDER_TYPE_BUY_LIMIT and mercado_abierto(o.symbol):
            por_valor.setdefault(o.symbol, []).append(o)
    for valor, ordenes in por_valor.items():
        eliminadas = [o for o in ordenes if _cancelar_orden(o, valor)]
        if eliminadas:
            precios = [round(o.price_open, 2) for o in eliminadas]
            lotaje_total = sum(o.volume_initial for o in eliminadas)
            print(f'\n\n  [OE > O0] {_fmt_valor(valor)}: {len(eliminadas)} OE eliminadas por no estar en VALORES '
                  f'desde {min(precios)} hasta {max(precios)}  lotaje_total={lotaje_total}')


def recortar_oe(actual_OE: list, valor: str, libres: int | None) -> list:
    """Deja a lo más `libres` OE (cupo − OA, `[X5V5-W5]`), las más cercanas al precio. Retorna las que quedan."""
    if libres is None or len(actual_OE) <= libres:
        return actual_OE
    orden = sorted(actual_OE, key=_soporte_de_orden)
    sobran, quedan = orden[:len(orden) - libres], orden[len(orden) - libres:]
    _cancelar_por_cupo(sobran, valor, libres)
    return quedan


def _cancelar_por_cupo(sobran: list, valor: str, libres: int):
    canceladas = [o for o in sobran if _cancelar_orden(o, valor)]
    if canceladas:
        _print_throttled(valor, 'tope_oe', f'\n\n  {_fmt_valor(valor)}: tope de OA (caben {libres} más) — '
                                           f'{len(canceladas)} OE eliminadas')


def promover_o0(actual_OE: list, lista_OA: list, lista_N: list, valor: str, a: float, lotajes: dict,
                dic_bloqueados: dict, libres: int | None, podadas: list = ()):
    """Caso (b): O0 → OE sin que las OE pasen de `libres` (`[X5V5-W5]`): quedan las más cercanas al precio, así que una
    nueva desplaza a una puesta más lejana. Las `podadas` en este ciclo no cuentan para el cupo ni se reponen."""
    ocupados = [_soporte_de_orden(o) for o in actual_OE]
    if libres is None:
        crear_ordenes_espera(lista_OA, ocupados, lista_N, valor, a, lotajes, dic_bloqueados)
        return
    vivas = [o for o in actual_OE if o not in podadas]
    lista_OE = [_soporte_de_orden(o) for o in vivas]
    P0 = obtener_precio_actual(valor, modo='B')
    bloqueados = dic_bloqueados.get(valor, {})
    candidatas = tuple(sorted(
        (Pi for Pi in set(lista_N) - set(lista_OA) - set(ocupados)
         if _distancia_ok(Pi, P0, valor, a)
         and (bloqueados.get(Pi) is None or time.time() - bloqueados[Pi] >= X1_RETRY_BLOQUEADOS_S)),
        reverse=True))
    d = limitar_oe(Decision(candidatas), lista_OE, libres)
    if d.cancelar:
        _cancelar_por_cupo([o for o in vivas if _soporte_de_orden(o) in d.cancelar], valor, libres)
    if d.poner:
        crear_ordenes_espera(lista_OA, ocupados, list(d.poner), valor, a, lotajes, dic_bloqueados)


def cupo_de_valor(valor: str) -> int | None:
    """Tope de OA del activo con el valor actual de la cuenta (`equity`); None si el tope está apagado."""
    return cupo_de_fraccion(valor, tope_oa_fraccion(valor), PERDIDA_MAX[valor])


def cupo_de_fraccion(valor: str, fraccion: float | None, perdida_max: float) -> int | None:
    if fraccion is None:
        return None
    cuenta = mt5.account_info()
    if cuenta is None:
        raise RuntimeError(f'account_info retornó None: {mt5.last_error()}')
    # Equity 0.00 aparece al arrancar, antes de que MT5 sincronice la cuenta (demo 2026-12-05): daría cupo 0 y
    # cancelaría todas las OE. Es lectura mala, no cuenta en cero; el activo se salta este ciclo.
    if cuenta.equity <= 0:
        raise RuntimeError(f'MT5 retornó equity {cuenta.equity}: cuenta sin sincronizar')
    return cupo_oa(fraccion, cuenta.equity, perdida_max, LOTAJES[valor], MIN_LOTAJES[valor])


def imprimir_estado_tope(valores: list):
    """OA contra cupo por activo y valor de la cuenta, para seguir el tope en demo."""
    if TOPE_OA_FRACCION is None:
        return
    partes = [f'{_fmt_valor(v)} {len(mt5.positions_get(symbol=v))}/{cupo_de_valor(v)} ({tope_oa_fraccion(v):.2f})' for v in valores]
    print(f'  Tope de OA (OA/cupo (tope); equity {mt5.account_info().equity:,.2f}): {" | ".join(partes)}')


def cancelar_ordenes_por_tope(actual_OE: list, valor: str, n_oa: int, cupo: int):
    """Con las OA en el cupo se cancelan todas las OE y ningún O0 pasa a OE; no cierra OA."""
    canceladas = [o for o in actual_OE if _cancelar_orden(o, valor)]
    if canceladas:
        lotaje_total = sum(o.volume_initial for o in canceladas)
        print(f'\n\n  {_fmt_valor(valor)}: tope de OA ({n_oa} OA, cupo {cupo}) — {len(canceladas)} OE eliminadas  lotaje_total={lotaje_total}')


def cambiar_SL(orden, valor: str, sl: float, silent: bool = False) -> bool:
    """Modifica el SL. Retorna True solo si MT5 confirma el cambio Y la posición sigue abierta.

    silent=True omite el print individual de éxito (usado por trailing_stop, que ya
    imprime un resumen agregado por activo al final del ciclo)."""
    request = {
        'action': mt5.TRADE_ACTION_SLTP,
        'symbol': valor,
        'position': orden.ticket,
        'sl': float(round(sl, 2)),
        'deviation': 10,
        'comment': 'SL0',
    }
    result = mt5.order_send(request)
    if result is None:
        _print_throttled(valor, 'cambiar_sl_none', f'\n\n  {_fmt_valor(valor)}: cambiar_SL failed: {mt5.last_error()}')
        return False
    elif result.retcode != mt5.TRADE_RETCODE_DONE:
        _print_throttled(valor, result.retcode,
                          f'\n\n  {_fmt_valor(valor)}: Error modificando SL orden {orden.ticket}: retcode={result.retcode}')
        return False
    posiciones = mt5.positions_get(ticket=orden.ticket)
    if not posiciones:
        print(f'  SL enviado pero posición {orden.ticket} ya fue cerrada durante la modificación')
        return False
    if not silent:
        print(f'\n\n  {_fmt_valor(valor)}: SL actualizado: orden {orden.ticket} → {posiciones[0].sl:.2f}')
    return True


def trailing_stop(actual_OA: list, valor: str, a: float, b: float,
                   dic_seguimiento: dict):
    """
    Para cada posición abierta:
    - Si no tiene SL y la ganancia >= a USD → pone el primer SL ganador
    - Si ya tiene SL y el nuevo SL calculado sube → mueve el SL al alza (trailing)

    b: distancia en USD que debe mantener el SL bajo el precio actual (normalizada por L).
    a y b se escalan por el multiplicador de lotaje real de cada posición
    (orden.volume / MIN_LOTAJES[valor], no el LOTAJES_M actual de config) — así la
    distancia en precio para activar/mover el trailing queda invariante al lotaje
    y solo el monto en USD que representa escala con el tamaño de esa orden específica.

    No repone una OE en el mismo soporte mientras la OA siga abierta: una OE nunca
    debe poder convertirse en OA si ya existe una OA en ese precio. `crear_ordenes_espera`
    ya recrea la OE ahí solo (por su chequeo `Pi in lista_OAE`) apenas esta OA cierre.

    Devuelve True si activó o movió el SL de alguna posición en este llamado — en
    ambos casos el precio queda, en ese instante, a distancia completa (OFFSET_TRAILING)
    de su nuevo SL, es decir más cerca de P_MAX que de P_SL. Señal para que el loop
    principal fuerce de inmediato la pausa del reemplazo de O0/OE en este mismo
    ciclo, sin esperar al próximo positions_get().
    """
    if not actual_OA or not mercado_abierto(valor):
        return False

    sl_modificado = False
    P0 = obtener_precio_actual(valor, modo='B')

    for orden in actual_OA:
        lotajes_m_efectivo = orden.volume / MIN_LOTAJES[valor]
        L = orden.volume * UNITS[valor]
        a_efectivo = a * lotajes_m_efectivo
        b_efectivo = b * lotajes_m_efectivo
        sl_nuevo = P0 - b_efectivo / L
        sl = orden.sl
        Pi = orden.price_open
        cambios = False
        ganancia = (P0 - Pi) * L

        if sl == 0:
            if ganancia >= a_efectivo:
                cambios = cambiar_SL(orden, valor, sl_nuevo, silent=True)
        else:
            if sl_nuevo > sl:
                if cambiar_SL(orden, valor, sl_nuevo, silent=True):
                    cambios = True
                elif valor in dic_seguimiento and orden.ticket in dic_seguimiento[valor]:
                    dic_seguimiento[valor].remove(orden.ticket)

        if cambios:
            sl_modificado = True
            if valor not in dic_seguimiento:
                dic_seguimiento[valor] = []
            if orden.ticket not in dic_seguimiento[valor]:
                dic_seguimiento[valor].append(orden.ticket)
            print(f'  Cambio de SL: {_fmt_valor(valor)} orden {orden.ticket} → {sl_nuevo:.2f}')

    return sl_modificado


def cerrar_posicion(orden, valor: str):
    """Cierra una posición abierta a precio de mercado (bid), con su propio volumen."""
    precio = obtener_precio_actual(valor, modo='B')
    request = {
        'action': mt5.TRADE_ACTION_DEAL,
        'symbol': valor,
        'volume': orden.volume,
        'type': mt5.ORDER_TYPE_SELL,
        'position': orden.ticket,
        'price': precio,
        'deviation': 10,
        'magic': 123456,
        'comment': 'Cierre por perdida_max',
        'type_time': mt5.ORDER_TIME_GTC,
        'type_filling': mt5.ORDER_FILLING_FOK,
    }
    result = mt5.order_send(request)
    if result is None or result.retcode != mt5.TRADE_RETCODE_DONE:
        clave = result.retcode if result is not None else 'order_send_none'
        _print_throttled(valor, clave, f'\n\n  {_fmt_valor(valor)}: Error al cerrar posición {orden.ticket}: {mt5.last_error()}')
    else:
        print(f'  Posición cerrada por perdida_max: {_fmt_valor(valor)} ticket={orden.ticket}  lotaje={orden.volume}  @ {precio:.2f}')


def controlar_perdida_max(actual_OA: list, valor: str, perdida_max: float):
    """Cierra cualquier posición abierta cuya pérdida actual supere perdida_max USD.

    perdida_max se escala por el multiplicador de lotaje real de esa posición
    (orden.volume / MIN_LOTAJES[valor]), igual que en trailing_stop.
    """
    P0 = obtener_precio_actual(valor, modo='B')
    for orden in actual_OA:
        lotajes_m_efectivo = orden.volume / MIN_LOTAJES[valor]
        L = orden.volume * UNITS[valor]
        perdida_max_efectivo = perdida_max * lotajes_m_efectivo
        Pi = orden.price_open
        perdida = (Pi - P0) * L
        if perdida > perdida_max_efectivo:
            print(f'  PERDIDA_MAX alcanzada: {_fmt_valor(valor)} lotaje={orden.volume} Pi={Pi:.2f} P0={P0:.2f} pérdida={perdida:.2f} USD')
            cerrar_posicion(orden, valor)


def informacion(valores: list, n_sizes: dict, a: dict, listas: dict = None):
    """
    Por activo, cuánto falta que P0 se mueva para que:
    A) la OE pendiente más cercana se ejecute (pase a OA) — requiere que P0 baje.
    B) el soporte/resistencia de lista_N sin orden aún (ni OE ni OA) — porque está
       muy cerca bajo el precio (distancia < a) o porque está sobre el precio
       actual — pase a tener una OE declarada, lo que requiere que P0 suba hasta
       Precio_activacion_OE_OA = Precio_OE + a/L, con L = MIN_LOTAJES[valor] *
       UNITS[valor] (mismo umbral que distancia_ok en crear_ordenes_espera, a
       lotaje mínimo — no depende de LOTAJES_M). Solo se muestran soportes con
       Precio_activacion_OE_OA > P0 (Falta_sube_USD > 0): un soporte que ya
       cumple distancia_ok pero sigue sin OE por estar bloqueado
       (dic_bloqueados) no aparece acá.
    Usa el estado real de MT5 (positions_get/orders_get), no la clasificación
    teórica por distancia sobre lista_N.
    """
    datos = {}
    for valor in valores:
        try:
            lista_N = listas[valor] if listas is not None else leer_lista_N(valor, n_sizes[valor])
        except FileNotFoundError:
            # Mismo criterio que el loop principal: activo sin JSON de soportes
            # todavía (recién agregado o config.py desincronizado) — se omite de
            # este reporte hasta que X0 lo genere, en vez de abortar la función.
            continue
        P0 = obtener_precio_actual(valor, modo='B')
        L = MIN_LOTAJES[valor] * UNITS[valor]
        a_valor = a[valor]

        actual_OA = mt5.positions_get(symbol=valor)
        if actual_OA is None:
            raise RuntimeError(f'positions_get({valor}) retornó None: {mt5.last_error()}')
        actual_OE = mt5.orders_get(symbol=valor)
        if actual_OE is None:
            raise RuntimeError(f'orders_get({valor}) retornó None: {mt5.last_error()}')

        precios_declarados = {_soporte_de_orden(o) for o in actual_OE} | \
                              {_soporte_de_orden(p) for p in actual_OA}

        df_a = None
        if actual_OE:
            df_a = pd.DataFrame(sorted({_soporte_de_orden(o) for o in actual_OE}, reverse=True),
                                 columns=['Precio_OE'])
            df_a['Falta_baja_USD'] = (P0 - df_a['Precio_OE']).round(2)
            df_a = df_a.sort_values('Falta_baja_USD').head(3).reset_index(drop=True)

        pendientes = [p for p in lista_N if round(p, 2) not in precios_declarados]
        df_b = None
        if pendientes:
            df_b = pd.DataFrame(pendientes, columns=['Precio_OE'])
            df_b['Precio_activacion_OE_OA'] = (df_b['Precio_OE'] + a_valor / L).round(2)
            df_b['Falta_sube_USD'] = (df_b['Precio_activacion_OE_OA'] - P0).round(2)
            df_b = df_b[df_b['Falta_sube_USD'] > 0]
            df_b = df_b.sort_values('Falta_sube_USD').head(3).reset_index(drop=True)
            df_b = df_b[['Precio_activacion_OE_OA', 'Precio_OE', 'Falta_sube_USD']]
            if df_b.empty:
                df_b = None

        datos[valor] = {'P0': P0, 'df_a': df_a, 'df_b': df_b}

    print('\n─── A) OE → OA: cuánto debe BAJAR P0 para ejecutar la OE más cercana ─────────')
    for valor in valores:
        if valor not in datos:
            continue
        d = datos[valor]
        print(f'\n\n{_fmt_valor(valor)} | P0={d["P0"]:.2f}')
        if d['df_a'] is not None:
            print(d['df_a'].to_string(index=False))
        else:
            print('  Sin OE pendientes')

    print('\n─── B) Soporte/Resistencia → OE: cuánto debe SUBIR P0 para declarar el más cercano ─')
    for valor in valores:
        if valor not in datos:
            continue
        d = datos[valor]
        print(f'\n\n{_fmt_valor(valor)} | P0={d["P0"]:.2f}')
        if d['df_b'] is not None:
            print(d['df_b'].to_string(index=False))
        else:
            print('  Todos los soportes de N ya tienen orden')


# ─── Loop principal ───────────────────────────────────────────────────────────

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='X1: trading')
    parser.add_argument('--hipotesis', action='store_true', help='operar la mejor hipótesis de X5 v5 de cada activo')
    parser.add_argument('--activos', nargs='+', choices=VALORES, default=None,
                        help='con --hipotesis: solo estos activos (los demás cancelan sus OE)')
    args = parser.parse_known_args()[0]
    if args.activos and not args.hipotesis:
        parser.error('--activos solo se usa con --hipotesis')

    if not mt5.initialize():
        sys.exit(f'MT5 initialize() falló: {mt5.last_error()}')

    # Validar que todos los activos existen en el broker
    for valor in VALORES:
        info = mt5.symbol_info(valor)
        if info is None:
            print(f'Símbolo no encontrado en broker: {_fmt_valor(valor)}')
        else:
            if not info.visible:
                mt5.symbol_select(valor, True)
            print(f'OK: {info.name} (visible={info.visible})')

    # Validar que existe el JSON de soportes para el N configurado de cada activo.
    # Si falta, X1 igual arranca (leer_lista_N reintenta y salta el activo por
    # ciclo), pero sin este aviso el desfase (config.py desincronizado con lo que
    # X0 ya generó) queda silencioso durante horas.
    modo = None
    if args.hipotesis:
        import X1_hipotesis
        modo = X1_hipotesis.Modo(mt5, args.activos or VALORES)
    listas_vigentes, a_vigentes = {}, {}

    faltantes = [f'{valor}_{n_sizes[valor]}.json' for valor in VALORES
                 if modo is None and not (CARPETA_N_PROD / f'{valor}_{n_sizes[valor]}.json').exists()]
    if faltantes:
        print(f'\n⚠ Faltan JSONs de soportes (config.py desincronizado con X0, '
              f'se saltarán cada ciclo): {", ".join(faltantes)}')

    def _fmt_duracion(s):
        s = int(s)
        if s < 60:
            return f'{s}s'
        h, rem = divmod(s, 3600)
        m, seg = divmod(rem, 60)
        return f'{h:02d}:{m:02d}:{seg:02d}'

    print('\nInicio del loop de trading')
    t0 = time.time()
    dic_seguimiento = {}
    pos_info = {}
    valores_inicializados = set()  # evita falso [OE > OA] con OA ya abiertas antes de arrancar X1
    dic_bloqueados = {}  # {valor: {precio: timestamp}} — buy limits lejanos liberados por retcode 10040
    pausar_reemplazo_global_prev = None
    i = 0

    try:
        while True:
            # Envuelve el ciclo completo (no solo el loop por activo) para que
            # ningún error no anticipado — ej. en la consulta global de posiciones
            # antes del loop por activo — pueda escapar y terminar el proceso.
            # La única forma de detener X1 debe ser manual (KeyboardInterrupt).
            try:
                time_sleep = True

                # Si hay alguna OA con SL activo cuyo precio actual está más cerca de
                # P_MAX que de P_SL (es decir, aún podría mover el SL al alza pronto),
                # este ciclo se saltan A) limpiar OE y B) crear buy limits en TODOS los
                # activos para acelerar la revisión del trailing stop. Si el SL ya lleva
                # rato sin moverse (precio más cerca de P_SL que de su máximo), se
                # reanuda el reemplazo de O0/OE con normalidad.
                posiciones_todas = mt5.positions_get()
                if posiciones_todas is None:
                    _print_throttled('MT5', 'conexion_perdida',
                                      f'  [X1] Conexión con MT5 perdida: {mt5.last_error()} — reintentando inicialización')
                    mt5.initialize()
                    i += 1
                    time.sleep(TS)
                    continue
                pausar_reemplazo_global = modo is None and any(
                    p.sl != 0 and mercado_abierto(p.symbol)
                    and (p.price_current - p.sl) > OFFSET_TRAILING[p.symbol] / 2
                    for p in posiciones_todas
                )
                if pausar_reemplazo_global != pausar_reemplazo_global_prev:
                    if pausar_reemplazo_global:
                        print('  SL activo más cerca de P_MAX que de P_SL → pausando reemplazo y poda de buy limits (foco en trailing stop)')
                    else:
                        print('  Ningún SL cerca de su máximo → reanudando reemplazo y poda de buy limits')
                    pausar_reemplazo_global_prev = pausar_reemplazo_global

                eliminar_oe_fuera_de_valores()

                for valor in VALORES:
                    try:
                        if modo is None:
                            N = n_sizes[valor]
                            lista_N = leer_lista_N(valor, N)

                        lista_OA, lista_OE, actual_OA, actual_OE, dic_seguimiento = obtener_conjuntos_actuales(valor, dic_seguimiento, pos_info, valores_inicializados)

                        if modo is None:
                            a, b, perdida_max = A[valor], B[valor], PERDIDA_MAX[valor]
                            puede_poner, pausado = True, pausar_reemplazo_global
                        else:
                            v = modo.vigente(valor, lista_OA, lista_OE, obtener_precio_actual(valor, modo='B'))
                            lista_N, N = v.niveles, v.n
                            listas_vigentes[valor], a_vigentes[valor] = lista_N, v.a
                            a, b, perdida_max = v.a, v.b, v.perdida_max
                            puede_poner = v.puede_poner
                            # Por activo, como en el backtesting: el SL de otro activo no frena a este.
                            pausado = any(pausa_por_stop(p.price_current, p.sl, b, MIN_LOTAJES[valor], UNITS[valor])
                                          for p in actual_OA)

                        # A y B: solo si el mercado permite nuevas órdenes; si está cerrado,
                        # no eliminar las OE existentes porque no se pueden reponer.
                        # Si hay un SL activo cerca de su máximo (pausado), solo se pausa
                        # el reemplazo total (a) y la poda (c) para priorizar la revisión
                        # del trailing stop. La promoción de O0 a OE por alcance de precio
                        # (b) sigue activa: si el precio ya cruzó el margen, no debe esperar.
                        if mercado_abierto(valor):
                            hay_salientes = any(_soporte_de_orden(o) not in lista_N for o in actual_OE)
                            cupo = (cupo_de_valor(valor) if modo is None
                                    else cupo_de_fraccion(valor, v.fraccion_tope, perdida_max))
                            libres = None if cupo is None else cupo - len(actual_OA)
                            if modo is not None and v.cancelar_oe:
                                for o in actual_OE:
                                    _cancelar_orden(o, valor)
                            elif cupo is not None and len(actual_OA) >= cupo:
                                # Tope de OA: manda sobre el reemplazo y la promoción de O0 a OE, también en pausa.
                                cancelar_ordenes_por_tope(actual_OE, valor, len(actual_OA), cupo)
                            elif not puede_poner or (hay_salientes and pausado):
                                # Sin datos al día, fuera de sesión o en pausa: las OE quedan, salvo las que pasan del cupo
                                recortar_oe(actual_OE, valor, libres)
                            elif hay_salientes:
                                # Caso (a): el conjunto de soportes cambió — reemplazo total
                                reemplazar_ordenes_espera(actual_OE, lista_OA, lista_N, valor, LOTAJES, dic_bloqueados,
                                                          libres=libres)
                            else:
                                # Caso (c): poda por saturación, solo sin reemplazo en curso. Va primero para que
                                # las podadas no ocupen cupo.
                                podadas = [] if pausado else podar_ordenes_saturacion(actual_OE, valor, N)
                                # Caso (b): promoción normal de O0 a OE por margen
                                promover_o0(actual_OE, lista_OA, lista_N, valor, a, LOTAJES, dic_bloqueados, libres,
                                            podadas)

                        # C: Trailing stop en posiciones abiertas
                        # Si activa o mueve el SL de una posición recién ahora, propaga
                        # pausar_reemplazo_global de inmediato dentro de este mismo ciclo:
                        # sin esto, los activos que vienen después en VALORES seguirían
                        # viendo el flag en False (calculado con el positions_get() de
                        # antes de este cambio) y reemplazarían OE de todas formas hasta
                        # el próximo ciclo, aunque este SL recién haya quedado a distancia
                        # completa de su máximo.
                        if trailing_stop(actual_OA, valor, a, b, dic_seguimiento) and modo is None and not pausar_reemplazo_global:
                            print('  SL activo más cerca de P_MAX que de P_SL → pausando reemplazo y poda de buy limits (foco en trailing stop)')
                            pausar_reemplazo_global = True
                            pausar_reemplazo_global_prev = True

                        # D: Cierre por pérdida máxima
                        controlar_perdida_max(actual_OA, valor, perdida_max)

                    except FileNotFoundError as e:
                        # Conjunto_N aún no generado por X0 (activo nuevo o config.py
                        # desincronizado) — ya avisado al arrancar, no es una falla a
                        # diagnosticar: throttled y sin traceback para no inundar
                        # errores.log mientras persista.
                        _print_throttled(valor, 'json_faltante',
                                          f'  [X1] {_fmt_valor(valor)}: {e} — saltando activo hasta que X0 lo genere')
                    except Exception as e:
                        if mt5.positions_get() is None:
                            _print_throttled('MT5', 'conexion_perdida',
                                              f'  [X1] Conexión con MT5 perdida: {mt5.last_error()} — reintentando inicialización')
                            mt5.initialize()
                            break
                        print(f'  [X1] Error en {_fmt_valor(valor)}: {e} — saltando activo este ciclo')
                        _log_traceback(f'Error en {valor} (iteración {i})')

                # Si alguna posición tiene trailing stop activo → no dormir (reaccionar rápido)
                for c in dic_seguimiento:
                    if dic_seguimiento[c]:
                        time_sleep = False

                _registrar_eliminadas_broker()
                _flush_ejecuciones_pendientes()

                if i % int(5000 / TS) == 0:
                    print(f'\nIteración {i} | Tiempo: {round((time.time() - t0) / 60, 1)} min')
                    total_bloqueados = sum(len(p) for p in dic_bloqueados.values())
                    if total_bloqueados:
                        detalle = ', '.join(f'{v}:{len(p)}' for v, p in dic_bloqueados.items() if p)
                        print(f'  Buy limits bloqueados temporalmente: {total_bloqueados} ({detalle})')
                    try:
                        if modo is None:
                            imprimir_estado_tope(VALORES)
                            informacion(VALORES, n_sizes, A)
                        else:
                            informacion(list(listas_vigentes), n_sizes, a_vigentes, listas_vigentes)
                    except Exception as e:
                        print(f'  [X1] Error en informacion: {e}')
                        _log_traceback(f'Error en informacion (iteración {i})')

                i += 1
                if time_sleep:
                    time.sleep(TS)

            except KeyboardInterrupt:
                raise
            except Exception as e:
                print(f'\n[X1] Error no manejado en la iteración {i}: {e} — continuando en la próxima iteración.')
                _log_traceback(f'Error no manejado en la iteración {i}')
                i += 1
                time.sleep(TS)
    except KeyboardInterrupt:
        pass
    finally:
        _flush_ejecuciones_pendientes(forzar=True)
        print(f'\nTiempo total: {_fmt_duracion(time.time() - t0)}')
