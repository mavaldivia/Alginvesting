"""
[X5V4-P2w] [X5V4-P5] Registro y entrega de la demo de X1 en Windows.

    python scripts/X1_demo.py correr       # corre X1, guarda lo que imprime y registra la cuenta (ver abajo)
    python scripts/X1_demo.py empaquetar   # junta todo en resources/x1/entrega/demo_p2_*.zip

X1 solo deja en disco los errores y los cambios de OE; el cupo, las aperturas y los cierres de OA solo se imprimen.
`correr` lo guarda en resources/x1/logs/consola_*.log y, mientras X1 corre, un hilo anota el equity y las OA contra el
cupo cada minuto (`equity_demo.csv`) y arma solo el zip de la semana (`entrega/demo_p5_*.zip`, cada 7 días).
`empaquetar` agrega el estado del bróker (MT5), el chequeo de `docs/plans/x5v4_p2_windows.md` y el resumen de
`docs/plans/x5v4_p5_demo.md` (veredicto de subir, quedarse o bajar el `NIVEL_RIESGO`). El zip se le entrega entero a
Claude. Para partir `[P5]` de cero se borra `resources/x1/logs/p5_estado.json`.
"""

import argparse
import csv
import io
import json
import os
import re
import subprocess
import sys
import threading
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import config as cfg  # noqa: E402
from config import BASE_DIR, CARPETA_LOGS_X1, VALORES  # noqa: E402
from reglas_ordenes import cupo_oa  # noqa: E402

CARPETA_ENTREGA = CARPETA_LOGS_X1.parent / 'entrega'
PREFIJO_CONSOLA = 'consola_'
FORMATO_HORA = '%Y%m%d_%H%M%S'

RE_ENTRADA_ERRORES = re.compile(r'(?m)^(?=\[\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\])')
RE_TOPE = re.compile(r'(?P<valor>\w+): tope de OA \((?P<oa>\d+) OA, cupo (?P<cupo>\d+)\) — (?P<oe>\d+) OE eliminadas')
RE_EQUITY = re.compile(r'equity ([\d,.]+)\)')
RE_OA_CUPO = re.compile(r'\w+ (\d+)/(\d+)')
SIN_SINCRONIZAR = 'cuenta sin sincronizar'
MT5_NO_RESPONDE = 'Terminal: Not found'  # corte breve de MT5 (demo 2026-12-06, 93 errores en 1 s); X1 salta el activo y se recupera solo
NO_CUENTAN = (SIN_SINCRONIZAR, MT5_NO_RESPONDE)
HORAS_CUPO = (48, 96)  # la guía dice de 2 a 4 días de corrida para que BTCUSD llene el cupo
HORAS_SIN_ERRORES = 6  # los errores de arranque salen en las primeras horas

# [X5V4-P5] Umbrales de docs/plans/x5v4_p5_demo.md (propuesta de Claude, pendiente de aprobación).
INTERVALO_MUESTRA_S = 60
DIAS_ENTREGA_AUTO = 7
PASOS_NIVEL = (10, 14, 18, 21)  # techo de demo: 21, fin de la zona amarilla con N de 160 a 180 (`[X5V4-P7]`)
FRACCION_SUBIR = 0.60  # para subir, el equity no puede bajar de este % del capital de referencia
FRACCION_BAJAR = 0.50  # el colchón: la mitad del capital
DIAS_PASO = 28
COLUMNAS_EQUITY = ['hora', 'balance', 'equity', 'oa', 'cupo', 'por_activo']  # por_activo: 'BTCUSD:10/10;TSLA:5/13' (OA/cupo)
TODOS = 'todos'  # filas de antes de `por_activo`: solo se sabe la suma de los activos


def correr():
    CARPETA_LOGS_X1.mkdir(parents=True, exist_ok=True)
    ruta = CARPETA_LOGS_X1 / f'{PREFIJO_CONSOLA}{datetime.now().strftime(FORMATO_HORA)}.log'
    # Con la salida en un pipe Python usa cp1252 en Windows y el ícono de BTC (₿) lo haría caer.
    env = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}
    sys.stdout.reconfigure(errors='replace')
    proc = subprocess.Popen([sys.executable, '-u', str(Path(__file__).parent / 'X1_trading.py')],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, cwd=BASE_DIR)
    print(f'X1 corriendo; la consola se guarda en {ruta}')
    lector = io.TextIOWrapper(proc.stdout, encoding='utf-8', errors='replace')
    interrupciones = 0
    parar = threading.Event()
    hilo = threading.Thread(target=_vigilar, args=(VALORES, parar), daemon=True)
    hilo.start()
    with open(ruta, 'w', encoding='utf-8') as f:
        while True:
            try:
                for linea in lector:
                    sys.stdout.write(linea)
                    sys.stdout.flush()
                    f.write(linea)
                    f.flush()
                break
            except KeyboardInterrupt:
                # X1 recibe el mismo Ctrl+C y cierra solo; se sigue leyendo hasta su último mensaje.
                interrupciones += 1
                if interrupciones > 1:
                    proc.terminate()
    proc.wait()
    parar.set()
    hilo.join(timeout=5)


def _ruta_equity() -> Path:
    return CARPETA_LOGS_X1 / 'equity_demo.csv'


def _ruta_p5() -> Path:
    return CARPETA_LOGS_X1 / 'p5_estado.json'


def _leer_p5() -> dict:
    ruta = _ruta_p5()
    return json.loads(ruta.read_text(encoding='utf-8')) if ruta.exists() else {}


def _guardar_p5(estado: dict):
    _ruta_p5().write_text(json.dumps(estado, indent=2), encoding='utf-8')


def _registrar_nivel(estado: dict, ahora: datetime) -> dict:
    """Anota cada cambio de `NIVEL_RIESGO` con su fecha: X1 lo lee al arrancar, así que se ve al partir `correr`."""
    marca = ahora.isoformat(timespec='seconds')
    pasos = estado.setdefault('pasos', [])
    if not pasos or pasos[-1]['nivel'] != cfg.NIVEL_RIESGO:
        pasos.append({'nivel': cfg.NIVEL_RIESGO, 'desde': marca})
    estado.setdefault('ultima_entrega', marca)
    return estado


def _muestra_cuenta(valores: list):
    """Una fila de la serie de equity; None si MT5 no está disponible o la cuenta no está sincronizada (equity 0)."""
    try:
        import MetaTrader5 as mt5
    except ImportError:
        return None
    if not mt5.initialize():
        return None
    try:
        cuenta = mt5.account_info()
        if cuenta is None or cuenta.equity <= 0:
            return None
        oa = {v: len(mt5.positions_get(symbol=v) or []) for v in valores}
    finally:
        mt5.shutdown()
    cupo = {v: 0 if cfg.tope_oa_fraccion(v) is None
            else cupo_oa(cfg.tope_oa_fraccion(v), cuenta.equity, cfg.PERDIDA_MAX[v], cfg.LOTAJES[v], cfg.MIN_LOTAJES[v])
            for v in valores}
    return {'hora': datetime.now().isoformat(timespec='seconds'), 'balance': round(cuenta.balance, 2),
            'equity': round(cuenta.equity, 2), 'oa': sum(oa.values()), 'cupo': sum(cupo.values()),
            'por_activo': ';'.join(f'{v}:{oa[v]}/{cupo[v]}' for v in valores)}


def _migrar_equity(ruta: Path):
    """Agrega las columnas nuevas a un `equity_demo.csv` anterior (sus filas quedan con `por_activo` vacío)."""
    with open(ruta, newline='', encoding='utf-8') as f:
        filas = list(csv.DictReader(f))
    temporal = ruta.with_suffix('.csv.tmp')
    with open(temporal, 'w', newline='', encoding='utf-8') as f:
        escritor = csv.DictWriter(f, fieldnames=COLUMNAS_EQUITY, restval='')
        escritor.writeheader()
        escritor.writerows(filas)
    os.replace(temporal, ruta)


def _agregar_fila(fila: dict):
    ruta = _ruta_equity()
    if ruta.exists() and ruta.read_text(encoding='utf-8').split('\n', 1)[0].strip().split(',') != COLUMNAS_EQUITY:
        _migrar_equity(ruta)
    nuevo = not ruta.exists()
    with open(ruta, 'a', newline='', encoding='utf-8') as f:
        escritor = csv.DictWriter(f, fieldnames=COLUMNAS_EQUITY)
        if nuevo:
            escritor.writeheader()
        escritor.writerow(fila)


def _leer_equity() -> list:
    ruta = _ruta_equity()
    if not ruta.exists():
        return []
    with open(ruta, newline='', encoding='utf-8') as f:
        return [{'hora': datetime.fromisoformat(r['hora']), 'balance': float(r['balance']), 'equity': float(r['equity']),
                 'oa': int(r['oa']), 'cupo': int(r['cupo']), 'por_activo': _leer_por_activo(r.get('por_activo'))}
                for r in csv.DictReader(f)]


def _leer_por_activo(texto) -> dict:
    """'BTCUSD:10/10;TSLA:5/13' → {'BTCUSD': (10, 10), 'TSLA': (5, 13)}; {} en las filas de antes de esta columna."""
    if not texto:
        return {}
    pares = (parte.split(':') for parte in texto.split(';'))
    return {valor: tuple(int(n) for n in oa_cupo.split('/')) for valor, oa_cupo in pares}


def _oa_cupo_por_activo(fila: dict) -> dict:
    return fila.get('por_activo') or {TODOS: (fila['oa'], fila['cupo'])}


def _cupo_lleno_y_liberado(serie: list) -> bool:
    """serie de (OA, cupo) de un activo: el cupo se llenó y después alguna OA cerró."""
    llenos = [i for i, (oa, cupo) in enumerate(serie) if cupo > 0 and oa >= cupo]
    return bool(llenos) and any(oa < cupo for oa, cupo in serie[llenos[0]:])


def _series_por_activo(filas: list) -> dict:
    """{activo: [(OA, cupo), ...]}; las filas sin detalle (`TODOS`) solo cuentan si no hay ninguna con detalle."""
    series = {}
    for f in filas:
        for activo, oa_cupo in _oa_cupo_por_activo(f).items():
            series.setdefault(activo, []).append(oa_cupo)
    return {a: s for a, s in series.items() if a != TODOS} or series


def _vigilar(valores: list, parar: threading.Event):
    """Hilo de `correr`: anota la cuenta cada minuto y arma el zip de la semana. Si MT5 falla, sigue en la próxima vuelta."""
    estado = _registrar_nivel(_leer_p5(), datetime.now())
    _guardar_p5(estado)
    while not parar.is_set():
        try:
            fila = _muestra_cuenta(valores)
            if fila:
                _agregar_fila(fila)
                if 'capital_referencia' not in estado:
                    estado['capital_referencia'] = fila['equity']
                    _guardar_p5(estado)
            ahora = datetime.now()
            if ahora - datetime.fromisoformat(estado['ultima_entrega']) >= timedelta(days=DIAS_ENTREGA_AUTO):
                ruta = empaquetar(prefijo='demo_p5', imprimir=False)
                estado['ultima_entrega'] = ahora.isoformat(timespec='seconds')
                _guardar_p5(estado)
                lineas, _ = _resumen_p5(ahora)
                print(f'\n[X1_demo] zip semanal listo: {ruta}\n[X1_demo] {lineas[-1].strip()}', flush=True)
        except Exception as e:
            print(f'\n[X1_demo] Error en el registro (X1 sigue): {e}', flush=True)
        parar.wait(INTERVALO_MUESTRA_S)


def _caida_maxima(equities: list) -> float:
    pico = caida = 0.0
    for e in equities:
        pico = max(pico, e)
        caida = max(caida, pico - e)
    return caida


def _resumen_p5(ahora: datetime) -> tuple:
    ruta = CARPETA_LOGS_X1 / 'errores.log'
    errores = ruta.read_text(encoding='utf-8', errors='replace') if ruta.exists() else ''
    return evaluar_paso(_leer_equity(), _leer_p5(), errores, ahora)


def evaluar_paso(filas: list, estado: dict, texto_errores: str, ahora: datetime) -> tuple:
    """Resumen y veredicto de `docs/plans/x5v4_p5_demo.md` sobre el paso vigente; retorna (líneas, veredicto)."""
    capital = estado.get('capital_referencia')
    if not capital or not estado.get('pasos'):
        return ['P5: sin capital de referencia todavía (falta la primera muestra de equity).'], 'ESPERAR'
    paso = estado['pasos'][-1]
    nivel = paso['nivel']
    desde = datetime.fromisoformat(paso['desde'])
    del_paso = [f for f in filas if f['hora'] >= desde]
    cabecera = f'P5 — nivel {nivel} (tope {0.5 + 3.5 * nivel / 100:.2f}) desde {desde:%Y-%m-%d}; capital de referencia {capital:,.2f}'
    if not del_paso:
        return [cabecera, '  Sin muestras de equity en este paso todavía.'], 'ESPERAR'

    minimo = min(f['equity'] for f in del_paso)
    bajo = [f['hora'] for f in del_paso if f['equity'] < FRACCION_SUBIR * capital]
    limpio_desde = max(bajo) if bajo else desde
    ventana = [f for f in del_paso if f['hora'] >= limpio_desde]
    probado = {a: _cupo_lleno_y_liberado(s) for a, s in _series_por_activo(ventana).items()}
    cupo_probado = any(probado.values())
    errores = [e for e in _errores_desde(texto_errores, limpio_desde) if SIN_SINCRONIZAR not in e]
    dias_limpios = (ahora - limpio_desde).days
    semana = [f for f in del_paso if f['hora'] >= ahora - timedelta(days=7)] or del_paso[-1:]
    ultimo = del_paso[-1]

    lineas = [cabecera,
              f'  Equity ahora {ultimo["equity"]:,.2f} ({ultimo["equity"] / capital:.0%}); mínimo del paso {minimo:,.2f} ({minimo / capital:.0%})',
              f'  Última semana: {semana[-1]["equity"] - semana[0]["equity"]:+,.2f}; caída máxima {_caida_maxima([f["equity"] for f in semana]):,.2f}']
    for activo, serie in _series_por_activo(semana).items():
        lineas.append(f'  {activo}: OA promedio {sum(oa for oa, _ in serie) / len(serie):.1f}, máximo {max(oa for oa, _ in serie)}, '
                      f'cupo promedio {sum(c for _, c in serie) / len(serie):.1f}; cupo lleno y liberado: '
                      f'{"sí" if probado[activo] else "no"}')
    lineas.append(f'  Desde {limpio_desde:%Y-%m-%d} ({dias_limpios} días sin bajar de {FRACCION_SUBIR:.0%}): '
                  f'cupo lleno y liberado en algún activo: {"sí" if cupo_probado else "no"}; errores nuevos: {len(errores)}')

    siguiente = next((n for n in PASOS_NIVEL if n > nivel), None)
    if minimo < FRACCION_BAJAR * capital:
        veredicto = f'BAJAR: el equity cayó bajo {FRACCION_BAJAR:.0%} del capital. Vuelve a NIVEL_RIESGO = {PASOS_NIVEL[0]} y avisa a Claude.'
    else:
        faltan = []
        if dias_limpios < DIAS_PASO:
            faltan.append(f'{DIAS_PASO - dias_limpios} días más sin bajar de {FRACCION_SUBIR:.0%}')
        if not cupo_probado:
            faltan.append('que el cupo de algún activo se llene y después se libere')
        if errores:
            faltan.append('revisar los errores nuevos con Claude')
        if faltan:
            veredicto = 'ESPERAR (no subas): falta ' + '; '.join(faltan) + '.'
        elif siguiente is None:
            veredicto = f'TECHO DE DEMO ({PASOS_NIVEL[-1]}): no subir más.'
        else:
            veredicto = f'SUBIR: pasa a NIVEL_RIESGO = {siguiente}, reinicia X1 y anota la fecha.'
    return lineas + [f'  Veredicto: {veredicto}'], veredicto.split(':')[0].split(' ')[0]


def _inicio_de(consola: Path) -> datetime:
    return datetime.strptime(consola.stem.removeprefix(PREFIJO_CONSOLA), FORMATO_HORA)


def _errores_desde(errores: str, inicio: datetime) -> list:
    """Entradas de errores.log (que acumula todas las corridas) escritas desde `inicio`."""
    entradas = [e for e in RE_ENTRADA_ERRORES.split(errores) if e.strip()]
    return [e for e in entradas if datetime.strptime(e[1:20], '%Y-%m-%d %H:%M:%S') >= inicio]


def _estimado(minimo: float, maximo: float) -> str:
    return f'{minimo:.1f} h' if round(minimo, 1) == round(maximo, 1) else f'{minimo:.1f} a {maximo:.1f} h'


def _contar(consola: str, marca: str, valor: str) -> int:
    """Líneas de la consola con la transición `marca` ('[OA > OC]', '[OE > OA]') de ese activo."""
    return sum(marca in linea and valor in linea for linea in consola.splitlines())


def chequear(consola: str, errores: list, valores: list, horas: float = 0.0) -> tuple:
    """Evalúa en lo impreso por X1 cada prueba de `docs/plans/x5v4_p2_windows.md`; retorna (líneas, todo_ok).
    Solo informa lo visto; que el tope funcione bien lo juzga Claude con el zip (reposición de OE en
    `cambios_*.jsonl` y `mt5/`). `horas`: tiempo de corrida con X1 prendido, para estimar lo que falta."""
    lineas_estado = [l for l in consola.splitlines() if 'Tope de OA' in l and 'OA/cupo' in l]
    # Equity 0.00 o cupo 0 es la cuenta sin sincronizar (demo 2026-12-05), no un tope: no prueban nada.
    validas = [l for l in lineas_estado
               if float(RE_EQUITY.search(l).group(1).replace(',', '')) > 0 and all(int(c) > 0 for _, c in RE_OA_CUPO.findall(l))]
    eventos = [e for e in RE_TOPE.finditer(consola) if int(e.group('cupo')) > 0]
    primer_tope = {e.group('valor'): e for e in reversed(eventos)}
    cierres_tras_tope = sum(_contar(consola[e.end():], '[OA > OC]', v) for v, e in primer_tope.items())
    sin_sincronizar = consola.count(SIN_SINCRONIZAR)
    mt5_no_responde = consola.count(MT5_NO_RESPONDE)
    errores_x1 = sum('[X1] Error' in l and not any(m in l for m in NO_CUENTAN) for l in consola.splitlines())
    errores_log = [e for e in errores if not any(m in e for m in NO_CUENTAN)]
    falla_cuenta = consola.count('account_info')

    pruebas = [
        ('Prueba 1 (línea periódica del tope con equity y cupo válidos)', bool(validas),
         'sale una línea cada 5000 s, o sea 1.4 h como máximo'),
        ('Prueba 2 (cupo lleno: X1 elimina las OE)', bool(eventos),
         f'tiempo estimado: {_estimado(max(HORAS_CUPO[0] - horas, 0), max(HORAS_CUPO[1] - horas, 0))}, depende de que '
         f'BTCUSD baje hasta llenar el cupo' + (f'; ya pasaron {HORAS_CUPO[1]} h: baja el cupo en config.py sin commitear '
                                                  f'o avisa a Claude' if horas > HORAS_CUPO[1] else '')),
        ('Prueba 3 (cupo liberado: cierra una OA después del tope)', cierres_tras_tope > 0,
         'depende de la prueba 2' if not eventos else 'tiempo estimado: unas horas, cuando una OA cierre'),
        ('Prueba 4 (sin errores)', not errores_log and not errores_x1 and not falla_cuenta and horas >= HORAS_SIN_ERRORES,
         f'hay {len(errores_log)} en errores.log, {errores_x1} avisos "[X1] Error", {falla_cuenta} menciones de '
         f'account_info: avisa a Claude' if errores_log or errores_x1 or falla_cuenta
         else f'tiempo estimado: {_estimado(max(HORAS_SIN_ERRORES - horas, 0), max(HORAS_SIN_ERRORES - horas, 0))}'),
    ]
    salida = []
    for nombre, ok, falta in pruebas:
        salida.append(f'{nombre}: OK' if ok else f'{nombre}: No OK aún ({falta})')
    for v in valores:
        pares = [(int(a), int(c)) for l in validas for a, c in re.findall(rf'{v} (\d+)/(\d+)', l)]
        if pares:
            salida.append(f'   {v}: máximo {max(a for a, _ in pares)} OA; cupo entre {min(c for _, c in pares)} y '
                          f'{max(c for _, c in pares)}; cierres de OA {_contar(consola, "[OA > OC]", v)}, '
                         f'aperturas {_contar(consola, "[OE > OA]", v)}')
    if sin_sincronizar:
        salida.append(f'   Ciclos saltados por cuenta sin sincronizar: {sin_sincronizar} (normal solo al arrancar X1)')
    if mt5_no_responde:
        salida.append(f'   Avisos de MT5 sin responder: {mt5_no_responde} (corte del terminal; si se repite, abre MT5 y avisa a Claude)')

    ok = sum(p[1] for p in pruebas)
    if ok == len(pruebas):
        salida.append(f'\nResultado: {ok} de {len(pruebas)} pruebas OK. Ya puedes entregarle el zip a Claude.')
    else:
        faltan = [i + 1 for i, p in enumerate(pruebas) if not p[1]]
        tope_h = max([5000 / 3600 if 1 in faltan else 0,
                      max(HORAS_CUPO[1] - horas, 0) if 2 in faltan or 3 in faltan else 0,
                      max(HORAS_SIN_ERRORES - horas, 0) if 4 in faltan else 0])
        plazo = (f'ya pasó el plazo de la guía, avisa a Claude' if horas > HORAS_CUPO[1] and {2, 3} & set(faltan)
                 else f'hasta {tope_h:.1f} h más como máximo')
        salida.append(f'\nResultado: {ok} de {len(pruebas)} pruebas OK. Aún no entregues el zip: faltan las pruebas '
                      f'{", ".join(map(str, faltan))} ({plazo}). Deja X1 corriendo y vuelve a correr `empaquetar` más tarde.')
    return salida, ok == len(pruebas)


def _csv(filas: list) -> str:
    if not filas:
        return ''
    buffer = io.StringIO()
    escritor = csv.DictWriter(buffer, fieldnames=list(filas[0]))
    escritor.writeheader()
    escritor.writerows(filas)
    return buffer.getvalue()


def _foto_mt5(valores: list, desde: datetime, hasta: datetime):
    """Estado de la cuenta, posiciones, órdenes pendientes y deals del bróker; None si MT5 no está disponible."""
    try:
        import MetaTrader5 as mt5
    except ImportError:
        return None
    if not mt5.initialize():
        return None
    try:
        cuenta = mt5.account_info()
        campos = ('balance', 'equity', 'profit', 'margin', 'margin_free', 'margin_level', 'leverage', 'currency')
        estado = {c: getattr(cuenta, c) for c in campos} if cuenta else None
        posiciones = [p._asdict() for v in valores for p in mt5.positions_get(symbol=v) or []]
        ordenes = [o._asdict() for v in valores for o in mt5.orders_get(symbol=v) or []]
        deals = []
        for d in mt5.history_deals_get(desde, hasta) or []:
            if d.symbol in valores:
                deals.append({**d._asdict(), 'hora_utc': datetime.fromtimestamp(d.time, timezone.utc).isoformat()})
    finally:
        mt5.shutdown()
    return {'estado': estado, 'posiciones': posiciones, 'ordenes': ordenes, 'deals': deals}


def _git(*args) -> str:
    try:
        return subprocess.run(['git', *args], cwd=BASE_DIR, capture_output=True, text=True).stdout.strip()
    except FileNotFoundError:
        return ''


def _config_vigente(valores: list) -> dict:
    nombres = ('NIVEL_RIESGO', 'NIVEL_RIESGO_ACTIVO', 'TOPE_OA_FRACCION', 'TOPE_OA_FRACCION_ACTIVO', 'TS', 'PERDIDA_MAX', 'LOTAJES', 'MIN_LOTAJES', 'A', 'B', 'n_sizes_ejecucion')
    vigente = {}
    for n in nombres:
        valor = getattr(cfg, n)
        vigente[n] = {v: valor[v] for v in valores if v in valor} if isinstance(valor, dict) else valor
    return {'VALORES': valores, 'rama': _git('branch', '--show-current'), 'commit': _git('rev-parse', 'HEAD'), **vigente}


def empaquetar(prefijo: str = 'demo_p2', imprimir: bool = True) -> Path:
    ahora = datetime.now()
    consolas = sorted(CARPETA_LOGS_X1.glob(f'{PREFIJO_CONSOLA}*.log'))
    inicio = _inicio_de(consolas[0]) if consolas else ahora - timedelta(days=7)
    texto_consola = ''.join(c.read_text(encoding='utf-8', errors='replace') for c in consolas)
    ruta_errores = CARPETA_LOGS_X1 / 'errores.log'
    texto_errores = ruta_errores.read_text(encoding='utf-8', errors='replace') if ruta_errores.exists() else ''
    horas = sum((datetime.fromtimestamp(c.stat().st_mtime) - _inicio_de(c)).total_seconds() for c in consolas) / 3600

    chequeo = [f'Demo de X1 — zip generado {ahora:%Y-%m-%d %H:%M}; valores {", ".join(VALORES)}; '
               f'consola de {len(consolas)} corridas, {horas:.1f} h en total']
    completo = False
    if consolas:
        lineas, completo = chequear(texto_consola, _errores_desde(texto_errores, inicio), VALORES, horas)
        chequeo += lineas
    else:
        chequeo.append(f'No hay {PREFIJO_CONSOLA}*.log: X1 se corrió sin "correr", así que no se pueden chequear las pruebas.')

    resumen_p5, _ = _resumen_p5(ahora)
    chequeo += ['', *resumen_p5]

    foto = _foto_mt5(VALORES, inicio - timedelta(days=1), ahora + timedelta(days=1))
    if foto is None:
        chequeo.append('MT5 no estuvo disponible: el zip no trae estado del bróker ni deals.')

    CARPETA_ENTREGA.mkdir(parents=True, exist_ok=True)
    ruta = CARPETA_ENTREGA / f'{prefijo}_{ahora:%Y%m%d_%H%M}.zip'
    with zipfile.ZipFile(ruta, 'w', zipfile.ZIP_DEFLATED) as z:
        for c in consolas:
            z.write(c, f'consola/{c.name}')
        logs = ['errores.log'] + [f'{p}_{v}.jsonl' for v in VALORES for p in ('cambios', 'eliminadas_broker')]
        for nombre in logs:
            if (CARPETA_LOGS_X1 / nombre).exists():
                z.write(CARPETA_LOGS_X1 / nombre, f'logs/{nombre}')
        z.writestr('config.json', json.dumps(_config_vigente(VALORES), indent=2, default=str))
        z.writestr('config.diff', _git('diff', 'scripts/config.py'))
        for r in (_ruta_equity(), _ruta_p5()):
            if r.exists():
                z.write(r, f'p5/{r.name}')
        if foto:
            z.writestr('mt5/estado.json', json.dumps(foto['estado'], indent=2, default=str))
            for nombre in ('posiciones', 'ordenes', 'deals'):
                z.writestr(f'mt5/{nombre}.csv', _csv(foto[nombre]))
        z.writestr('chequeo.txt', '\n'.join(chequeo))

    if imprimir:
        print('\n'.join(chequeo))
        print(f'\nZip para entregar a Claude: {ruta}' if completo else f'\nZip de avance (todavía no lo entregues): {ruta}')
    return ruta


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('comando', choices=['correr', 'empaquetar'])
    {'correr': correr, 'empaquetar': empaquetar}[parser.parse_args().comando]()
