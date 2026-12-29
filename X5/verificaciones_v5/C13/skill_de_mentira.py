"""
[X5V5-C13] Etapa 8: una "skill de mentira" (criterio 9 de docs/plans/x5v5_monitor.md).

    /opt/anaconda3/envs/revenAI/bin/python X5/verificaciones_v5/C13/skill_de_mentira.py

Hace lo que hará `ejecutar_loops` (`iniciar`, `anotar` en los pasos 0, 2 y 3, `parar`) por la línea de comandos real del monitor,
con dos activos, un log de tqdm inventado y una carpeta temporal: no gasta ninguna corrida. El paso del tiempo se simula
moviendo la hora de modificación del log y la hora de inicio de la fase. Saca una captura de cada momento en `skill_de_mentira/`.
"""

import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
MONITOR = str(RAIZ / 'scripts' / 'X5V5_monitor.py')
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
SALIDA = Path(__file__).parent / 'skill_de_mentira'
LINEAS = (RAIZ / 'tests' / 'fixtures' / 'progreso_tsla_h045.log').read_text(encoding='utf-8').splitlines()
fallas = []


def libre():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def monitor(destino, *args):
    r = subprocess.run([sys.executable, MONITOR, *args, '--destino', str(destino)], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def estado(puerto):
    with urllib.request.urlopen(f'http://127.0.0.1:{puerto}/estado', timeout=5) as r:
        return json.loads(r.read())


def comprobar(cond, texto):
    print(('ok    ' if cond else 'FALLA ') + texto)
    if not cond:
        fallas.append(texto)


def captura(puerto, nombre):
    SALIDA.mkdir(exist_ok=True)
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--window-size=1100,860',
                    '--virtual-time-budget=6000', f'--screenshot={SALIDA / nombre}', f'http://127.0.0.1:{puerto}/'],
                   capture_output=True, timeout=120)


def escribir_log(destino, activo, hora, lineas):
    ruta = destino / 'progreso.log'
    ruta.write_text('\n'.join(x.replace('TSLA', activo) for x in lineas) + '\n', encoding='utf-8')
    os.utime(ruta, (hora.timestamp(), hora.timestamp()))


def main():
    destino = Path(tempfile.mkdtemp(prefix='c13_mentira_'))
    puerto = libre()
    print(monitor(destino, 'iniciar', '--n-ciclos', '2', '--puerto', str(puerto), '--sin-navegador', '--pagina', str(RAIZ / 'X5/v5/monitor')))
    try:
        comprobar(estado(puerto)['fase'] == 'iniciando' and estado(puerto)['n_ciclos'] == 2, 'iniciar: fase iniciando y N = 2')

        # Ciclo 1: TSLA. Paso 0 (elegir y formular) y paso 2 (la línea del ciclo)
        monitor(destino, 'anotar', '--activo', 'TSLA')
        e = estado(puerto)
        comprobar((e['ciclo'], e['activo'], e['fase']) == (1, 'TSLA', 'formulando'), 'paso 0: ciclo 1, TSLA, formulando')
        captura(puerto, '1_formulando_tsla.png')
        monitor(destino, 'anotar', '--hipotesis', 'H045', '--estimado-s', '800')
        escribir_log(destino, 'TSLA', datetime.now().astimezone(), [LINEAS[0], LINEAS[45]])
        e = estado(puerto)
        comprobar(e['fase'] == 'corriendo' and e['hechas'] == 1355 and e['estado'] == 'normal', 'paso 2: corriendo, 1.355 de 2.013, normal')
        captura(puerto, '2_corriendo_tsla.png')

        # Pasa el tiempo: la fase partió hace 10 minutos y la última línea del log tiene 6
        vivo = json.loads((destino / 'loop_vivo.json').read_text())
        vivo['inicio_fase'] = (datetime.now().astimezone() - timedelta(minutes=10)).isoformat(timespec='seconds')
        (destino / 'loop_vivo.json').write_text(json.dumps(vivo))
        escribir_log(destino, 'TSLA', datetime.now().astimezone() - timedelta(minutes=6), [LINEAS[0], LINEAS[45]])
        e = estado(puerto)
        comprobar(e['estado'] == 'sin_avance' and e['sin_avance_desde'], 'minuto 6 sin líneas nuevas: sin_avance (ámbar)')
        captura(puerto, '3_sin_avance_tsla.png')

        # Paso 3 termina y empieza el ciclo 2 con otro activo: el cilindro tiene que pasar a ETHUSD
        monitor(destino, 'anotar', '--fin-ciclo')
        comprobar(estado(puerto)['fase'] == 'ciclo_listo', 'después del paso 3: ciclo_listo')
        monitor(destino, 'anotar', '--activo', 'ETHUSD')
        e = estado(puerto)
        comprobar((e['ciclo'], e['activo'], e['fase']) == (2, 'ETHUSD', 'formulando'), 'ciclo 2: ETHUSD, formulando')
        captura(puerto, '4_formulando_ethusd.png')

        print(monitor(destino, 'parar', '--motivo', 'fin de la prueba', '--espera-s', '0'))
        comprobar(json.loads((destino / 'loop_vivo.json').read_text())['fase'] == 'terminado', 'parar: terminado')
        time.sleep(0.3)
        try:
            estado(puerto)
            comprobar(False, 'parar: el servidor sigue respondiendo')
        except OSError:
            comprobar(not (destino / 'monitor.pid').exists(), 'parar: el servidor se bajó y no queda monitor.pid')
    finally:
        info = destino / 'monitor.pid'
        if info.exists():
            monitor(destino, 'parar', '--espera-s', '0')
    print('\nTODO OK' if not fallas else f'\n{len(fallas)} FALLAS')
    return 1 if fallas else 0


if __name__ == '__main__':
    sys.exit(main())
