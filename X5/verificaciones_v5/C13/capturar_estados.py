"""
[X5V5-C13] Una captura por estado de la página del monitor (criterio 7 de docs/plans/x5v5_monitor.md).

    /opt/anaconda3/envs/revenAI/bin/python X5/verificaciones_v5/C13/capturar_estados.py

Arma, con el mismo `estado(ahora, rutas)` del servidor y un reloj inyectado, un `/estado` fijo por estado; sirve la página real
con `X5V5_monitor.py servir` y saca una captura de cada uno con Chrome sin ventana en `X5/verificaciones_v5/C13/estados/`.
"""

import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / 'scripts'))
import X5V5_monitor as mon  # noqa: E402

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
SALIDA = Path(__file__).parent / 'estados'
TZ = timezone(timedelta(hours=-3))
T0 = datetime(2026, 12, 29, 17, 39, 5, tzinfo=TZ)
INICIO = datetime(2026, 12, 29, 17, 31, 20, tzinfo=TZ)
LINEAS = (RAIZ / 'tests' / 'fixtures' / 'progreso_tsla_h045.log').read_text(encoding='utf-8').splitlines()


def estados():
    """(nombre, activo, fase, líneas del log, hora de la última línea, ahora, campos extra de loop_vivo.json)"""
    return [
        ('01_normal', 'TSLA', 'corriendo', [LINEAS[0], LINEAS[45]], T0, T0 + timedelta(seconds=4), {}),
        ('02_formulando', 'BTCUSD', 'formulando', [], None, INICIO + timedelta(minutes=3), {'inicio_fase': (INICIO).isoformat()}),
        ('03_cerrando', 'ETHUSD', 'corriendo', [x.replace('TSLA', 'ETHUSD') for x in (LINEAS[0], LINEAS[-1])], T0, T0 + timedelta(seconds=12), {'activo': 'ETHUSD'}),
        ('04_sin_avance', 'TSLA', 'corriendo', [LINEAS[0], LINEAS[45]], T0, T0 + timedelta(minutes=6), {}),
        ('05_sin_senal', 'AMZN', 'formulando', [], None, INICIO + timedelta(minutes=70), {}),
        ('06_detenido', 'MSFT', 'terminado', [], None, T0 + timedelta(minutes=1),
         {'terminado': T0.isoformat(), 'motivo': 'error sin resolver en MSFT H046'}),
        ('07_sin_datos', None, None, [], None, T0, {}),
        ('08_ciclo_listo', 'GOOGL', 'ciclo_listo', [], None, INICIO + timedelta(minutes=1), {'proximo': 'ANT'}),
    ]


def libre():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def main():
    SALIDA.mkdir(exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix='c13_estados_'))
    pagina = tmp / 'pagina'
    shutil.copytree(RAIZ / 'X5' / 'v5' / 'monitor', pagina)
    pedidos = []
    for nombre, activo, fase, lineas, hora, ahora, extra in estados():
        rutas = mon.Rutas(destino=tmp / nombre, pagina=pagina)
        rutas.destino.mkdir()
        if activo:
            d = {'version': 1, 'ciclo': 3, 'n_ciclos': None, 'activo': activo, 'fase': fase,
                 'inicio_fase': INICIO.isoformat(), 'proximo': None}
            if fase == 'corriendo':
                d.update(hipotesis='H045', estimado_s=800)
            d.update(extra)
            rutas.vivo.write_text(json.dumps(d), encoding='utf-8')
        if lineas:
            rutas.log.write_text('\n'.join(lineas) + '\n', encoding='utf-8')
            os.utime(rutas.log, (hora.timestamp(), hora.timestamp()))
        e = mon.estado(ahora, rutas)
        (pagina / f'estado_{nombre}.json').write_text(json.dumps(e, ensure_ascii=False), encoding='utf-8')
        pedidos.append((nombre, f'/index.html?fuente=/estado_{nombre}.json&ahora={e["ahora"]}'.replace('+', '%2B')))
    pedidos.append(('09_sin_conexion', f'/index.html?fuente=http://127.0.0.1:{libre()}/estado'))

    puerto = libre()
    srv = subprocess.Popen([sys.executable, str(RAIZ / 'scripts' / 'X5V5_monitor.py'), 'servir', '--puerto', str(puerto),
                            '--destino', str(tmp / 'servidor'), '--pagina', str(pagina)])
    try:
        for _ in range(100):
            if mon._salud(puerto):
                break
            import time
            time.sleep(0.1)
        for nombre, ruta in pedidos:
            destino = SALIDA / f'{nombre}.png'
            subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--window-size=1100,860',
                            '--virtual-time-budget=10000', f'--screenshot={destino}', f'http://127.0.0.1:{puerto}{ruta}'],
                           capture_output=True, timeout=120)
            print(destino.name, 'ok' if destino.exists() else 'FALLÓ')
    finally:
        srv.terminate()
        srv.wait(timeout=10)
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
