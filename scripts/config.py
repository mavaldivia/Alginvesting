"""
config.py

Parámetros centralizados del proyecto, agrupados por tema (rutas, activos,
datos históricos, calidad del algoritmo, velocidad, visualizaciones, trading)
en vez de por script (X0/X1) — varios temas son usados por ambos.
"""

# PRUEBA DE CAMBIO 261016

import sys
from pathlib import Path

# ─── Consola UTF-8 (Windows) ──────────────────────────────────────────────────
# La consola/pipe de Windows usa cp1252 y no puede imprimir glifos como → ═ ✔
# presentes en los prints de X0–X5 (UnicodeEncodeError →). Todos los scripts
# importan config, así que forzar UTF-8 en stdout/stderr aquí lo cubre en un punto.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding='utf-8')
    except (AttributeError, ValueError):
        pass

# ─── Rutas ────────────────────────────────────────────────────────────────────

BASE_DIR = Path(__file__).parent.parent
CARPETA_DATA = BASE_DIR / 'Data'
CARPETA_DATA_MINUTO = BASE_DIR / 'Data_minuto'
CARPETA_DATA_TICKS = BASE_DIR / 'Data_ticks'    # {valor}.parquet: DateTime, Bid, Ask
CARPETA_N_PROD = BASE_DIR / 'resources' / 'conjuntos_N'
CARPETA_PLOTS = BASE_DIR / 'resources' / 'x0' / 'plots'
CARPETA_LOGS = BASE_DIR / 'resources' / 'x0' / 'logs'
CARPETA_HORARIOS = BASE_DIR / 'resources' / 'x0' / 'horarios'    # {VALOR}.jsonl (una foto por ciclo de X0) y linea_base.json: horarios_mercado.py
CARPETA_LOGS_X1 = BASE_DIR / 'resources' / 'x1' / 'logs'
CARPETA_FUNDAMENTALS = BASE_DIR / 'resources' / 'x2'
CARPETA_X5_V4 = BASE_DIR / 'resources' / 'x5' / 'v4'    # una subcarpeta por (activo, semilla): X5V4_recolectar.py
CARPETA_X5_V5_HIPOTESIS = BASE_DIR / 'X5' / 'v5' / 'hipotesis'    # {ACTIVO}/H000.py y sellos.json; en git: X5V5_hipotesis.py
CARPETA_X5_V5_FICHAS = BASE_DIR / 'X5' / 'v5' / 'fichas'    # {ACTIVO}.json: ficha de un activo dado de alta con `X5V5_activos.py alta` (BTCUSD va en el código); en git (`[X5V5-F1]`)
CARPETA_X5_V5_MEJORES = BASE_DIR / 'X5' / 'v5' / 'mejores'   # {VALOR}.json: la mejor hipótesis, versionada, para X1 (X5V5_exportar.py)
CARPETA_ESTADO_X1_HIP = BASE_DIR / 'resources' / 'x1' / 'hipotesis'   # estado de `X1 --hipotesis` para reiniciar
CARPETA_X5_V5 = BASE_DIR / 'resources' / 'x5' / 'v5'    # {ACTIVO}/{H}/ una carpeta por corrida y {ACTIVO}/errores/: X5V5_correr.py (fuera de git)
CARPETA_X5_V5_VALIDACION = BASE_DIR / 'X5' / 'v5' / 'validacion'    # {ACTIVO}/{H}_c{n}_protocolo.json: reglas congeladas antes de abrir el tramo reservado; en git: X5V5_validar.py (`[X5V5-D6]`)
X5V4_FECHA_INTOCABLE = '2026-04-01'   # `[X5V4-B4]`: iteraciones con `t` desde aquí son el examen final (se usa una sola vez); no se mueve al actualizar la historia
X5V4_BLOQUES_VALIDACION = 3           # `[X5V4-B4]`: bloques de tiempo (por `t`) del entrenamiento para la validación cruzada

# ─── Activos y universo de soportes ───────────────────────────────────────────

VALORES = ['BTCUSD', 'ETHUSD', 'TSLA', 'GOOGL', 'NVDA', 'AMZN', 'MSFT', 'ANT']

# Cantidad de soportes evaluados por activo en el grid search de X0
"""
n_sizes = {
    'BTCUSD': [50, 60, 70, 80, 90, 100, 110, 120],
    'ETHUSD': [50, 60, 70, 80, 90, 100, 110, 120],
    'TSLA':   [50, 60, 70, 80, 90, 100, 110, 120],
    'GOOGL':  [50, 60, 70, 80, 90, 100, 110, 120],
    'NVDA':   [50, 60, 70, 80, 90, 100, 110, 120],
    'AMZN':   [50, 60, 70, 80, 90, 100, 110, 120],
}


n_sizes = {
    'BTCUSD': [70, 100],
    'ETHUSD': [70, 100],
}
"""

n_sizes = {
    'BTCUSD': [180],
    'ETHUSD': [180],
    'TSLA':   [180],
    'GOOGL':  [180],
    'NVDA':   [180],
    'AMZN':   [180],
    'MSFT': [180],
    'ANT': [180],
}

# Cantidad de soportes activos en producción, usada por X1
n_sizes_ejecucion = {
    'BTCUSD': 180,
    'ETHUSD': 180,
    'TSLA': 180,
    'GOOGL': 180,
    'NVDA': 180,
    'AMZN': 180,
    'MSFT': 180,
    'ANT': 180,
}

# ─── Datos históricos ─────────────────────────────────────────────────────────

FECHA_INICIAL = '2022-01-01'    # inicio del período considerado para calcular soportes

# Ticks (cada cambio de Bid/Ask): pesan mucho más que los minutos. Lista vacía = no descargar.
VALORES_TICKS = VALORES[:]
FECHA_INICIAL_TICKS = '2026-06-01'

# ─── Calidad del algoritmo de búsqueda de soportes ────────────────────────────
# Ver CLAUDE.md "Parámetros del algoritmo — efecto de cada uno" para el detalle
# de cómo cada uno afecta el resultado de la optimización.

K = 1       # peso de las distancias futuras vs. pasadas: y = dist_izq + K * dist_der
N_EXP = 1.3 # exponente de ponderación temporal: w = t^N_EXP  (t=0 más antiguo, t=1 más reciente)

# Factores activos en el producto z = y * w * h_dist * v * f (calcular_FO).
# Permite activar/desactivar cada uno para experimentar con el scoring sin tocar el código.
parametros_soportes = {
    'y': True,       # aislamiento: y = Low_left + High_left + K * (Low_right + High_right)
    'w': True,       # recencia: w = t^N_EXP
    'h_dist': True,  # proximidad al soporte asignado: h_dist = 1 - dist²/dist_max
    'v': True,       # volumen normalizado: v = Tick_Volume / Tick_Volume.max()  (proxy de actividad en ese nivel)
    'f': True,       # fuerza del rechazo: f = 1 - |Close - Open| / (High - Low)  (proporción del rango que fue "mecha")
}

LAMBDA = 1 / 5    # penaliza dispersión desigual entre soportes: FO = mean(z) - LAMBDA * cv(H_n)
M = 30              # candidatos evaluados por soporte en fase fine (linspace entre vecinos)
M_COARSE = 5        # candidatos en fase coarse (exploración barata antes del refinamiento fino)
M_AFINADO = (100, 300)  # solo en vivo: barridos más finos tras converger con M, hasta agotar T_UPDATE_O0 (memoria ~ M × n_velas)
M_SALTO = 60        # candidatos de salto por soporte libre, repartidos en todo [p_min, p_max] (sin respetar vecinos); 0 = solo búsqueda local entre vecinos

# ─── X0 producción en vivo: cadencia de ciclos (reloj real) ───────────────────
# Solo aplica a X0 en producción (--opcion 1/2, _ciclo_activo). El backtesting (X4)
# tiene su propia cadencia de recálculo en tiempo simulado (delta_recalculo_soportes
# en resources/x4/version{V}/config_{V}.py), independiente.
T_UPDATE_O0 = 15         # minutos entre flushes del conjunto_N vigente a resources/conjuntos_N/
T_UPDATE_CICLO_X0 = 60   # minutos entre refrescos de data H1/M1 + X2 + X3 + recálculo de distancias
X0_PAUSA_SOLO_DATOS_MIN = 60   # `X0 --solo-datos`: espera entre el final de una vuelta y la siguiente

# X4: tope de tiempo de cada búsqueda de soportes (cold start y recálculos cada delta_recalculo_soportes).
# Al agotarse corta y conserva la mejor solución hallada; no hay barridos M_AFINADO (solo en vivo).
# La fase gruesa (M_COARSE) tiene su propio tope; la fina (M) usa lo que quede hasta el total.
X4_TIEMPO_MAX_BUSQUEDA_SOPORTES_MIN = 6
X4_TIEMPO_MAX_FASE_GRUESA_MIN = 3.6   # 60 % del total, como antes (9 de 15): con 9 > 6 la fase fina no correría

# ─── Velocidad / cómputo ──────────────────────────────────────────────────────

# calcular_distancias: tamaño de bloque para vectorizar sin construir la matriz (n x n) completa
BLOQUE_DISTANCIAS = 2000

MAX_ITERS = 10000  # tope de iteraciones del optimizador (cota del tiempo de ejecución)
MAX_CAMBIOS = 50000  # tope de cambios aceptados por corrida; al llegarse, corta y usa la mejor solución hallada

# Tope de combos (valor, N) corriendo a la vez en el pool de procesos compartido por los
# ciclos independientes de cada activo (X0_data_supports.py). None/0 = sin tope (todos a la
# vez, uno por CPU disponible).
N_MAX_MODELS = len(VALORES)

# ─── Visualizaciones ──────────────────────────────────────────────────────────
# Desactivadas por defecto para ejecución sin cabeza en Windows.

GRAFICAR_EXTREMOS = False
GRAFICAR_FO = True
GRAFICAR_SOPORTES = True
GRAFICAR_ZOOM = False

# ─── Control de estado X0 ─────────────────────────────────────────────────────
# Si True, al inicio de la Etapa 2 elimina logs, soportes y plots generados por X0,
# y luego se resetea a False automáticamente en este archivo.

reiniciar_x0 = False

# ─── X2: score fundamental ────────────────────────────────────────────────────

X2_HORA_EJECUCION = '21:00'   # re-ejecución forzada diaria desde el loop de X0
W_TENDENCIA   = 0.20  # peso del score_tendencia en el score final (0 = solo cross-sectional)
DIAS_TENDENCIA = 30   # ventana de días hacia atrás para comparar el activo consigo mismo

# Pesos iniciales del score fundamental — X6 puede sobreescribir vía config/active_parameters.json
PESOS_STOCK = {
    'roe': 0.20, 'margins': 0.15, 'fcf_yield': 0.10,
    'rev_growth': 0.15, 'earn_growth': 0.10,
    'forward_pe': 0.10, 'ev_ebitda': 0.05,
    'debt_eq': 0.05, 'short_pct': 0.05, 'analyst': 0.05,
}

PESOS_CRYPTO = {
    'hash': 0.20, 'vol_mcap': 0.15, 'supply': 0.10,
    'mcap': 0.10, 'momentum_7d': 0.15, 'momentum_30d': 0.10,
    'fear_greed': 0.20,
}

# ─── X3: features técnicas ────────────────────────────────────────────────────

CARPETA_FEATURES = BASE_DIR / 'resources' / 'x3'

X3_VENTANAS = {
    'sma': [20, 50, 200],
    'ema': [12, 26],
    'rsi': 14,
    'macd': (12, 26, 9),        # fast, slow, signal
    'atr': 14,
    'bb': (20, 2),               # window, k
    'roc': [10, 20],
    'vol': [24, 168],            # horas: 1d, 7d
    'drawdown': [20, 50],
    'trend_slope': [20, 50],
    'density_delta': 0.02,       # banda ±2% para densidad de soportes
}

# ─── Trading: ejecución y gestión de riesgo (X1) ──────────────────────────────

# Parámetros por activo. X1 los indexa por activo.
# A: umbral en USD con dos usos distintos según el punto de referencia Pi:
#    - crear_ordenes_espera (O0→OE): Pi = precio del soporte, L = MIN_LOTAJES*UNITS
#      (lotaje mínimo del activo, no depende de LOTAJES_M/lotaje configurado)
#    - trailing_stop: ganancia mínima para activar el primer SL ganador, Pi = precio
#      de apertura de la posición, L = orden.volume*UNITS (lotaje real de esa OA)
# B: distancia en USD (normalizada por el lotaje real de cada OA) que mantiene el
#    SL bajo el precio actual — solo se usa en trailing_stop
A = {
    'BTCUSD': 3,
    'ETHUSD': 3,
    'TSLA':   3,
    'GOOGL':  3,
    'NVDA':   3,
    'AMZN':   3,
    'MSFT': 3.0,
    'ANT': 3.0,
}

B = {
    'BTCUSD': 1.5,
    'ETHUSD': 1.5,
    'TSLA':   1.5,
    'GOOGL':  1.5,
    'NVDA':   1.5,
    'AMZN':   1.5,
    'MSFT': 1.5,
    'ANT': 1.5,
}

TS = 0.01  # segundos de espera entre ciclos cuando no hay posiciones activas en seguimiento

# Cooldown antes de reintentar un buy limit bloqueado temporalmente por retcode 10040
# (límite de posiciones/órdenes pendientes de la cuenta alcanzado)
X1_RETRY_BLOQUEADOS_S = 300

# Reintentos ante retcodes transitorios de mt5.order_send (rechazo del bróker no
# atribuible a la orden en sí — ver lista en ejecutar_orden, X1_trading.py)
X1_RETRY_RETCODE_MAX = 10       # intentos máximos antes de darse por vencido
X1_RETRY_RETCODE_SLEEP_S = 6    # segundos de espera entre reintentos

# Fracción de las OE salientes que se elimina ANTES de colocar las entrantes en un
# reemplazo total (caso a); el resto se elimina después — así nunca se vacía la
# cobertura cercana al precio mientras se espera a que las nuevas OE queden colocadas.
X1_REEMPLAZO_FRACCION_INICIAL = 0.2

# Ventana de inactividad (segundos) antes de imprimir el resumen de "órdenes
# ejecutadas" acumuladas por activo en crear_ordenes_espera — mientras sigan
# llegando ejecuciones nuevas para el mismo activo dentro de esta ventana, se
# siguen acumulando en una sola línea en vez de imprimir una por cada ciclo
# del loop (TS) en que se ejecuta de a una.
X1_COMPACTAR_LOG_S = 2

# Cantidad de reemplazos O0/OE (los que imprimen la tabla resumen en X1) que se
# conservan por activo en resources/x1/logs/cambios_{VALOR}.jsonl — al superarla se
# descartan los más antiguos. También es el tope de eliminadas_broker_{VALOR}.jsonl.
X1_LOG_CAMBIOS_MAX = 1000

# OE que el bróker elimina por su cuenta (ej. '[session closed]': el precio toca un
# buy limit con la sesión de trading cerrada y no puede abrir la posición): X1 consulta
# el historial de MT5 cada X1_ELIMINADAS_BROKER_CADA_S segundos, sobre las últimas
# X1_ELIMINADAS_BROKER_VENTANA_H horas — la ventana permite recuperar lo ocurrido
# mientras X1 estaba apagado. Salida: resources/x1/logs/eliminadas_broker_{VALOR}.jsonl.
X1_ELIMINADAS_BROKER_CADA_S = 60
X1_ELIMINADAS_BROKER_VENTANA_H = 24

# USD por cada 1x MIN_LOTAJES — el umbral real de cada posición abierta es
# PERDIDA_MAX * (orden.volume / MIN_LOTAJES). Ej: 200 con 0.02 lot de BTC → corta a 400 USD.
PERDIDA_MAX = {
    'BTCUSD': 250,
    'ETHUSD': 200,
    'TSLA':   200,
    'GOOGL':  200,
    'NVDA':   200,
    'AMZN':   200,
    'MSFT': 200.0,
    'ANT': 200.0,
}

# Tope de Órdenes Abiertas (OA) de X1: fracción de la cuenta que se perdería si todas las OA llegaran a su
# PERDIDA_MAX a la vez (`cupo_oa` en reglas_ordenes.py). X1 lo aplica por activo contra el valor de la cuenta
# (`equity`); `None` apaga el tope.
# Se elige con un solo número, NIVEL_RIESGO (0 a 100), mapeado lineal a esa fracción: 0 -> 0,5 y 100 -> 4,0.
# Zonas (BTCUSD; 60.385 simulaciones a 365 días con N de 160 a 180 soportes —el robot usa 180—, tope de 0,5 a 4,0,
# capital 3.000, spread 0; detalle por tramo en X5/verificaciones_v4/P7_resultados.md, `[X5V4-P7]`). Cada celda: promedio
# de la zona (rango entre sus tramos). Verde = quema ≤ 0,5 %; amarilla = hasta 10 %; roja = sobre 10 %.
#   Quema = % de cuentas quemadas en el año. Casi quema = % de cuentas cuyo valor bajó de la mitad del capital en algún
#   momento (bajo 1.500). Ganancia = cambio medio del valor de la cuenta a 365 días, en USD.
#
#   Zona       NIVEL_RIESGO   Tope           Quema          Casi quema       Ganancia media
#   VERDE      0 a 14         0,50 a 1,00    0 %            23 % (13 a 31)   +968
#   AMARILLA   15 a 21        1,00 a 1,25    4 % (1 a 7)    33 % (32 a 35)   +1.340
#   ROJA       22 a 100       1,25 a 4,00    25 % (12 a 30) 44 % (37 a 47)   +1.720
#
# Las quemas salen solo de los futuros de 2022 y 2025 (dos mercados malos): el 0 % del verde no es prueba de seguridad.
# Con N de 40 a 180 (`[X5V4-P3]`) la amarilla llegaba al nivel 28; con 160 a 180 el nivel 26 ya es roja.
# Máximo de OE (órdenes en espera) a la vez por activo en las simulaciones de X5 v5, y por lo mismo máximo de `N` de una hipótesis
# (`TOPE_N` en X5V5_hipotesis.py). Mauricio, 2026-12-24: "máximo máximo N = 250 en cada activo". X1 no lo usa: el límite del
# bróker (1.024 entre OA y OE de toda la cuenta en la demo, `[X5V4-F5]`) lo maneja `liberar_orden_lejana`.
LIMITE_OE_ACTIVO = 250
NIVEL_RIESGO = 10  # tope 0,85 (verde)
assert 0 <= NIVEL_RIESGO <= 100, 'NIVEL_RIESGO va de 0 a 100'
TOPE_OA_FRACCION = 0.5 + 3.5 * NIVEL_RIESGO / 100

# Nivel propio de un activo; los que no están aquí usan NIVEL_RIESGO. ETHUSD y TSLA parten en 0 (tope 0,50) (`[X5V4-F4]`,
# X5/verificaciones_v4/F4_resultados.md): con el 0,85 de BTCUSD su casi quema ronda 22 a 27 % y con 0,50 baja a 5 %.
NIVEL_RIESGO_ACTIVO = {'ETHUSD': 0, 'TSLA': 0}
assert all(0 <= n <= 100 for n in NIVEL_RIESGO_ACTIVO.values()), 'NIVEL_RIESGO_ACTIVO va de 0 a 100'
TOPE_OA_FRACCION_ACTIVO = {v: 0.5 + 3.5 * n / 100 for v, n in NIVEL_RIESGO_ACTIVO.items()}


def tope_oa_fraccion(valor: str) -> float | None:
    """Fracción de tope de OA del activo; `None` si el tope está apagado (`TOPE_OA_FRACCION = None`)."""
    if TOPE_OA_FRACCION is None:
        return None
    return TOPE_OA_FRACCION_ACTIVO.get(valor, TOPE_OA_FRACCION)

# Tamaño mínimo de lote por activo (granularidad del broker)
MIN_LOTAJES = {
    'BTCUSD': 0.01,
    'ETHUSD': 0.1,
    'TSLA':   0.01,
    'GOOGL':  0.01,
    'NVDA':   0.01,
    'AMZN':   0.01,
    'MSFT': 0.01,
    'ANT': 0.01,
}

# Multiplicador de lote por activo
LOTAJES_M = {
    'BTCUSD': 1,
    'ETHUSD': 1,
    'TSLA':   1,
    'GOOGL':  1,
    'NVDA':   1,
    'AMZN':   1,
    'MSFT':   1,
    'ANT': 1.0,
}

# Lote efectivo: LOTAJES[v] = LOTAJES_M[v] * MIN_LOTAJES[v]
LOTAJES = {v: LOTAJES_M[v] * MIN_LOTAJES[v] for v in LOTAJES_M}

# Unidades del activo por lote (multiplica la exposición en USD)
UNITS = {
    'BTCUSD': 1,
    'ETHUSD': 1,
    'TSLA':   100,
    'GOOGL':  100,
    'NVDA':   100,
    'AMZN':   100,
    'MSFT': 100.0,
    'ANT': 100.0,
}

# Distancia de precio entre el máximo de una OA desde que su trailing stop está
# activo (P_MAX) y su stop loss actual (P_SL): P_MAX = P_SL + OFFSET_TRAILING[valor].
# Se deriva de trailing_stop (X1_trading.py): el lotaje de la orden se cancela
# algebraicamente en b_efectivo/L, dejando un valor constante por activo,
# independiente del volumen de cada orden específica.
OFFSET_TRAILING = {v: B[v] / (MIN_LOTAJES[v] * UNITS[v]) for v in VALORES}

# Apalancamiento por activo según configuración del broker
APALANCAMIENTO = {
    'BTCUSD': 400,
    'ETHUSD': 400,
    'TSLA':   20,
    'GOOGL':  5,
    'NVDA':   5,
    'AMZN':   5,
    'MSFT': 5.0,
    'ANT': 20.0,
}

# Ícono/emoji por activo para el monitor de X1 (cosmético, display en todos los prints
# como "ícono valor", ej. "₿ BTCUSD" — ver _fmt_valor en X1_trading.py).
ICONOS_VALOR = {
    'BTCUSD': '₿',
    'ETHUSD': 'Ξ',
    'TSLA': '⚡',
    'AMZN': '\U0001F4E6',
    'NVDA': '\U0001F3AE',
    'GOOGL': '\U0001F50D',
    'MSFT': '\U0001F4BB',
    'ANT': '\U00002733',
}

# ─── Modo de ejecución ────────────────────────────────────────────────────────
# "est" → X1/X0/X4 usan los parámetros definidos en este archivo (estático).
# "din" → reservado para parámetros dinámicos (X5); hoy X0 y X1 solo implementan "est".

TIPO_EJECUCION = "est"

# ─── Identidad de órdenes (compartido X0/X1) ─────────────────────────────────

def soporte_de_orden(orden) -> float:
    """Soporte puro (sin spread) de una OE/OA, leído del comment ('P0={valor}', ver
    generate_request_buy_limit en X1) — así la identidad contra lista_N no depende de que
    el spread no haya cambiado desde que se colocó la orden. Si el comment no tiene
    ese formato (orden previa a este cambio, o el bróker no lo propagó de la OE a la
    posición resultante), cae a price_open — igual que el comportamiento antes de
    ajustar por spread. X0 y X1 deben usar esta misma función: price_open es
    soporte + spread, y mezclar ambos niveles duplica órdenes sobre un mismo soporte."""
    comment = getattr(orden, 'comment', '') or ''
    if comment.startswith('P0='):
        try:
            return round(float(comment[3:]), 2)
        except ValueError:
            pass
    return round(orden.price_open, 2)


# ─── X4 — Backtester ─────────────────────────────────────────────────────────
X4_VERSION_ACTIVA = 'V1'
X4_VERSIONES = {
    'V1': {'fecha_inicio': '2026-01-10', 'fecha_fin': 'F'},
    'V0': {'fecha_inicio': '2026-01-10', 'fecha_fin': 'F'},
    'V2': {'fecha_inicio': '2026-01-10', 'fecha_fin': 'F'},
    'V3': {'fecha_inicio': '2026-01-10', 'fecha_fin': 'F'},
}
