"""
[X5V4-P2w] Registro y entrega de la demo de X1 en Windows.

    python scripts/X1_demo.py correr       # corre X1 y guarda lo que imprime en resources/x1/logs/consola_*.log
    python scripts/X1_demo.py empaquetar   # junta todo en resources/x1/entrega/demo_p2_*.zip

X1 solo deja en disco los errores y los cambios de OE; el cupo, las aperturas y los cierres de OA solo se imprimen.
`correr` lo guarda; `empaquetar` agrega el estado del bróker (MT5) y un chequeo de los criterios de
`docs/plans/x5v4_p2_windows.md`. El zip se le entrega entero a Claude.
"""

import argparse
import csv
import io
import json
import os
import re
import subprocess
import sys
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import config as cfg  # noqa: E402
from config import BASE_DIR, CARPETA_LOGS_X1, VALORES  # noqa: E402

CARPETA_ENTREGA = CARPETA_LOGS_X1.parent / 'entrega'
PREFIJO_CONSOLA = 'consola_'
FORMATO_HORA = '%Y%m%d_%H%M%S'

RE_ENTRADA_ERRORES = re.compile(r'(?m)^(?=\[\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\])')
RE_TOPE = re.compile(r'tope de OA \((\d+) OA, cupo (\d+)\) — (\d+) OE eliminadas')
RE_EQUITY = re.compile(r'equity ([\d,.]+)\)')
RE_OA_CUPO = re.compile(r'\w+ (\d+)/(\d+)')
SIN_SINCRONIZAR = 'cuenta sin sincronizar'
MT5_NO_RESPONDE = 'Terminal: Not found'  # corte breve de MT5 (demo 2026-12-06, 93 errores en 1 s); X1 salta el activo y se recupera solo
NO_CUENTAN = (SIN_SINCRONIZAR, MT5_NO_RESPONDE)
HORAS_CUPO = (48, 96)  # la guía dice de 2 a 4 días de corrida para que BTCUSD llene el cupo
HORAS_SIN_ERRORES = 6  # los errores de arranque salen en las primeras horas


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


def _inicio_de(consola: Path) -> datetime:
    return datetime.strptime(consola.stem.removeprefix(PREFIJO_CONSOLA), FORMATO_HORA)


def _errores_desde(errores: str, inicio: datetime) -> list:
    """Entradas de errores.log (que acumula todas las corridas) escritas desde `inicio`."""
    entradas = [e for e in RE_ENTRADA_ERRORES.split(errores) if e.strip()]
    return [e for e in entradas if datetime.strptime(e[1:20], '%Y-%m-%d %H:%M:%S') >= inicio]


def _estimado(minimo: float, maximo: float) -> str:
    return f'{minimo:.1f} h' if round(minimo, 1) == round(maximo, 1) else f'{minimo:.1f} a {maximo:.1f} h'


def chequear(consola: str, errores: list, valores: list, horas: float = 0.0) -> tuple:
    """Evalúa en lo impreso por X1 cada prueba de `docs/plans/x5v4_p2_windows.md`; retorna (líneas, todo_ok).
    Solo informa lo visto; que el tope funcione bien lo juzga Claude con el zip (reposición de OE en
    `cambios_*.jsonl` y `mt5/`). `horas`: tiempo de corrida con X1 prendido, para estimar lo que falta."""
    lineas_estado = [l for l in consola.splitlines() if 'Tope de OA' in l and 'OA/cupo' in l]
    # Equity 0.00 o cupo 0 es la cuenta sin sincronizar (demo 2026-12-05), no un tope: no prueban nada.
    validas = [l for l in lineas_estado
               if float(RE_EQUITY.search(l).group(1).replace(',', '')) > 0 and all(int(c) > 0 for _, c in RE_OA_CUPO.findall(l))]
    eventos = [e for e in RE_TOPE.finditer(consola) if int(e.group(2)) > 0]
    cierres_tras_tope = consola[eventos[0].end():].count('[OA > OC]') if eventos else 0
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
                          f'{max(c for _, c in pares)}; cierres de OA {consola.count("[OA > OC]")}, aperturas {consola.count("[OE > OA]")}')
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
    nombres = ('NIVEL_RIESGO', 'TOPE_OA_FRACCION', 'TS', 'PERDIDA_MAX', 'LOTAJES', 'MIN_LOTAJES', 'A', 'B', 'n_sizes_ejecucion')
    vigente = {}
    for n in nombres:
        valor = getattr(cfg, n)
        vigente[n] = {v: valor[v] for v in valores if v in valor} if isinstance(valor, dict) else valor
    return {'VALORES': valores, 'rama': _git('branch', '--show-current'), 'commit': _git('rev-parse', 'HEAD'), **vigente}


def empaquetar():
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

    foto = _foto_mt5(VALORES, inicio - timedelta(days=1), ahora + timedelta(days=1))
    if foto is None:
        chequeo.append('MT5 no estuvo disponible: el zip no trae estado del bróker ni deals.')

    CARPETA_ENTREGA.mkdir(parents=True, exist_ok=True)
    ruta = CARPETA_ENTREGA / f'demo_p2_{ahora:%Y%m%d_%H%M}.zip'
    with zipfile.ZipFile(ruta, 'w', zipfile.ZIP_DEFLATED) as z:
        for c in consolas:
            z.write(c, f'consola/{c.name}')
        logs = ['errores.log'] + [f'{p}_{v}.jsonl' for v in VALORES for p in ('cambios', 'eliminadas_broker')]
        for nombre in logs:
            if (CARPETA_LOGS_X1 / nombre).exists():
                z.write(CARPETA_LOGS_X1 / nombre, f'logs/{nombre}')
        z.writestr('config.json', json.dumps(_config_vigente(VALORES), indent=2, default=str))
        z.writestr('config.diff', _git('diff', 'scripts/config.py'))
        if foto:
            z.writestr('mt5/estado.json', json.dumps(foto['estado'], indent=2, default=str))
            for nombre in ('posiciones', 'ordenes', 'deals'):
                z.writestr(f'mt5/{nombre}.csv', _csv(foto[nombre]))
        z.writestr('chequeo.txt', '\n'.join(chequeo))

    print('\n'.join(chequeo))
    print(f'\nZip para entregar a Claude: {ruta}' if completo else f'\nZip de avance (todavía no lo entregues): {ruta}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('comando', choices=['correr', 'empaquetar'])
    {'correr': correr, 'empaquetar': empaquetar}[parser.parse_args().comando]()
