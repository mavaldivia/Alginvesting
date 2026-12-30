"""
X5V5_candado.py

Una sola sesión de loops a la vez (`[X5V5-C14]`).

    python scripts/X5V5_candado.py tomar --skill ejecutar_loops [--activo A]   # sale con 1 si hay otra sesión
    python scripts/X5V5_candado.py soltar
    python scripts/X5V5_candado.py estado

La sesión es el proceso `claude` que está arriba de esta llamada: mientras siga vivo, el candado es suyo, aunque pase horas
formulando sin correr nada. Si la sesión se cortó, el proceso ya no existe y el candado viejo no frena a nadie. Además se
frena si hay un backtesting (`X5V5_iteracion.py` o `X5V5_correr.py`) corriendo fuera de esta sesión.
"""

import argparse
import fcntl
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import config as gc

BACKTESTING = ('X5V5_iteracion.py', 'X5V5_correr.py')


def procesos() -> dict:
    """{pid: (ppid, hora de inicio, comando)} de todo lo que corre."""
    salida = subprocess.run(['ps', '-axww', '-o', 'pid=,ppid=,lstart=,command='], capture_output=True, text=True,
                            check=True, timeout=10, env={**os.environ, 'LC_ALL': 'C'}).stdout
    tabla = {}
    for linea in salida.splitlines():
        p = linea.split(None, 7)                      # pid, ppid, 5 campos de fecha y el comando
        if len(p) == 8:
            tabla[int(p[0])] = (int(p[1]), ' '.join(p[2:7]), p[7])
    return tabla


def ancestros(tabla: dict, pid: int) -> list:
    cadena = []
    while pid in tabla and pid not in cadena:
        cadena.append(pid)
        pid = tabla[pid][0]
    return cadena


def sesion_de(tabla: dict, pid: int) -> int:
    """El `claude` más cercano hacia arriba; a mano, sin Claude, la terminal desde donde se llamó."""
    for p in ancestros(tabla, pid)[1:]:
        if Path(tabla[p][2].split()[0]).name == 'claude':
            return p
    return tabla[pid][0]


def backtesting_ajeno(tabla: dict, sesion: int, propio: int):
    """(pid, comando) de un backtesting que no cuelga de esta sesión, o None."""
    for pid, (_, _, comando) in sorted(tabla.items()):
        partes = comando.split()
        if not partes or not Path(partes[0]).name.lower().startswith('python'):
            continue                                  # el shell o `caffeinate` que lo envuelven no cuentan
        if not any(Path(x).name in BACKTESTING for x in partes[1:]):
            continue
        cadena = ancestros(tabla, pid)
        if sesion not in cadena and pid != propio:
            return pid, comando
    return None


def _leer(ruta: Path):
    try:
        d = json.loads(ruta.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) and isinstance(d.get('pid'), int) else None


def _vivo(tabla: dict, d) -> bool:
    return bool(d) and d['pid'] in tabla and tabla[d['pid']][1] == d.get('pid_inicio')


def _describir(d: dict) -> str:
    return f"{d.get('skill')}, activo {d.get('activo') or 'sin elegir'}, desde {d.get('inicio')} (pid {d['pid']})"


def tomar(skill: str, activo=None, destino=None, tabla=None, propio=None, ahora=None):
    """(True, texto) si el candado queda para esta sesión; (False, motivo) si no. Repetirlo desde la misma sesión actualiza
    el activo y conserva la hora de inicio."""
    destino = Path(destino) if destino else gc.CARPETA_X5_V5
    destino.mkdir(parents=True, exist_ok=True)
    ruta = destino / 'loop_candado.json'
    propio = propio or os.getpid()
    with open(destino / 'loop_candado.lock', 'w') as f:
        fcntl.flock(f, fcntl.LOCK_EX)                 # dos sesiones que parten a la vez no pasan las dos
        tabla = tabla if tabla is not None else procesos()
        sesion = sesion_de(tabla, propio)
        d = _leer(ruta)
        mio = _vivo(tabla, d) and d['pid'] == sesion
        if _vivo(tabla, d) and not mio:
            return False, f'ya hay un loop corriendo: {_describir(d)}'
        ajeno = backtesting_ajeno(tabla, sesion, propio)
        if ajeno:
            return False, f'hay un backtesting corriendo fuera de esta sesión (pid {ajeno[0]}): {ajeno[1]}'
        nuevo = {'pid': sesion, 'pid_inicio': tabla[sesion][1], 'skill': d['skill'] if mio else skill,
                 'activo': activo or (d.get('activo') if mio else None),
                 'inicio': d['inicio'] if mio else (ahora or datetime.now()).strftime('%Y-%m-%d %H:%M')}
        tmp = ruta.with_suffix('.tmp')
        tmp.write_text(json.dumps(nuevo, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        os.replace(tmp, ruta)
        return True, f'candado tomado: {_describir(nuevo)}'


def soltar(destino=None, tabla=None, propio=None):
    """Solo lo suelta la sesión que lo tiene (o cualquiera, si su dueña ya no existe)."""
    destino = Path(destino) if destino else gc.CARPETA_X5_V5
    ruta = destino / 'loop_candado.json'
    d = _leer(ruta)
    if d is None:
        ruta.unlink(missing_ok=True)
        return True, 'no había candado'
    tabla = tabla if tabla is not None else procesos()
    if _vivo(tabla, d) and d['pid'] != sesion_de(tabla, propio or os.getpid()):
        return False, f'el candado es de otra sesión, no lo toco: {_describir(d)}'
    ruta.unlink(missing_ok=True)
    return True, 'candado suelto'


def _main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Una sola sesión de loops a la vez.')
    ap.add_argument('cmd', choices=['tomar', 'soltar', 'estado'])
    ap.add_argument('--skill', default='x5v5-loop')
    ap.add_argument('--activo')
    ap.add_argument('--destino', default=None, help='carpeta de resources/x5/v5 (pruebas)')
    a = ap.parse_args(argv)
    if a.cmd == 'estado':
        d = _leer((Path(a.destino) if a.destino else gc.CARPETA_X5_V5) / 'loop_candado.json')
        print(_describir(d) + ('' if _vivo(procesos(), d) else ' [sesión terminada]') if d else 'sin candado')
        return 0
    ok, texto = tomar(a.skill, a.activo, a.destino) if a.cmd == 'tomar' else soltar(a.destino)
    print(texto)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(_main())
