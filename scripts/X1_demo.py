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


def chequear(consola: str, errores: list, valores: list) -> list:
    """Cuenta en lo impreso por X1 cada criterio de `docs/plans/x5v4_p2_windows.md`. Solo informa lo visto;
    que el tope funcione bien lo juzga Claude con el zip (reposición de OE en `cambios_*.jsonl` y `mt5/`)."""
    lineas_estado = [l for l in consola.splitlines() if 'Tope de OA' in l and 'OA/cupo' in l]
    eventos = list(RE_TOPE.finditer(consola))
    cierres_tras_tope = consola[eventos[0].end():].count('[OA > OC]') if eventos else 0
    errores_x1 = consola.count('[X1] Error')
    falla_cuenta = consola.count('account_info')

    salida = [f'1. Línea periódica del tope: {len(lineas_estado)} veces']
    if lineas_estado:
        equity = [RE_EQUITY.search(l).group(1) for l in lineas_estado]
        salida.append(f'   equity de {equity[0]} a {equity[-1]}')
    for v in valores:
        pares = [(int(a), int(c)) for l in lineas_estado for a, c in re.findall(rf'{v} (\d+)/(\d+)', l)]
        if pares:
            oa, cupos = [p[0] for p in pares], [p[1] for p in pares]
            salida.append(f'   {v}: máximo {max(oa)} OA; cupo entre {min(cupos)} y {max(cupos)}; '
                          f'veces con OA sobre el cupo: {sum(a > c for a, c in pares)}')
    salida.append(f'2. Cupo lleno con OE eliminadas: {len(eventos)} veces')
    salida.append(f'3. Cierres de OA después del primer tope: {cierres_tras_tope} '
                  f'(cierres totales {consola.count("[OA > OC]")}, aperturas {consola.count("[OE > OA]")})')
    salida.append(f'4. Errores: {len(errores)} en errores.log, {errores_x1} avisos "[X1] Error", '
                  f'{falla_cuenta} menciones de account_info')

    vistos = [bool(lineas_estado), bool(eventos), cierres_tras_tope > 0, not errores and not errores_x1 and not falla_cuenta]
    faltan = [str(i + 1) for i, ok in enumerate(vistos) if not ok]
    salida.append(f'Criterios vistos: {sum(vistos)} de 4' + (f' (faltan: {", ".join(faltan)})' if faltan else ''))
    return salida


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
    if consolas:
        chequeo += chequear(texto_consola, _errores_desde(texto_errores, inicio), VALORES)
    else:
        chequeo.append(f'No hay {PREFIJO_CONSOLA}*.log: X1 se corrió sin "correr", así que no se pueden chequear los criterios 1 a 3.')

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
    print(f'\nZip para entregar a Claude: {ruta}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('comando', choices=['correr', 'empaquetar'])
    {'correr': correr, 'empaquetar': empaquetar}[parser.parse_args().comando]()
