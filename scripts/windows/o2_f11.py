"""
o2_f11.py (skill mac-to-windows)

Junta en `windows_o2_f11.zip` lo que el Mac necesita desde Windows (`[X5V5-O2]` y `[X5V5-F11]`): velas H1 y M1, X2, las
fotos de horarios, el `errores.log` de X0 e `info.txt` (commit, `git status` y fecha de cada archivo). Los ticks no van.

Uso:
    python scripts/windows/o2_f11.py              # en Windows, con o sin X0 corriendo
    python scripts/windows/o2_f11.py instalar     # en el Mac, con el zip en la carpeta del repo
Funciona desde cualquier carpeta: las rutas salen de la ubicación del script.

`instalar` reemplaza solo los archivos que vienen en el zip: nada más se borra (la historia de X2 solo está en el Mac).
"""

import argparse
import json
import subprocess
import sys
import time
import zipfile
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config as gc  # noqa: E402

NOMBRE_ZIP = 'windows_o2_f11.zip'
ARCHIVOS_X2 = ['x2_history.json', 'scores.json', 'x2_last_run.json']
INTENTOS = 5
ESPERA_S = 3


def _fuentes() -> list:
    """(carpeta, archivos) de todo lo que viaja."""
    return [
        (gc.CARPETA_DATA, [f'{v}.parquet' for v in gc.VALORES]),
        (gc.CARPETA_DATA_MINUTO, [f'{v}.parquet' for v in gc.VALORES]),
        (gc.CARPETA_FUNDAMENTALS, ARCHIVOS_X2),
        (gc.CARPETA_HORARIOS, [f'{v}.jsonl' for v in gc.VALORES]),
        (gc.CARPETA_LOGS, ['errores.log']),
    ]


def _completo(nombre: str, datos: bytes) -> bool:
    """Falso si X0 estaba a medio escribir el archivo."""
    if nombre.endswith('.parquet'):
        return datos[:4] == b'PAR1' and datos[-4:] == b'PAR1'
    if nombre.endswith('.json'):
        try:
            json.loads(datos.decode('utf-8', errors='replace'))
        except ValueError:
            return False
    return True


def _leer(ruta: Path) -> bytes | None:
    for intento in range(INTENTOS):
        try:
            datos = ruta.read_bytes()
            if _completo(ruta.name, datos):
                return datos
        except PermissionError:
            pass
        if intento < INTENTOS - 1:
            time.sleep(ESPERA_S)
    return None


def _git(*args) -> str:
    try:
        r = subprocess.run(['git', *args], cwd=gc.BASE_DIR, capture_output=True, text=True, timeout=30)
        return (r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return f'no se pudo correr git: {e}'


def empaquetar(destino: Path) -> list:
    """Escribe el zip y devuelve lo que faltó."""
    faltan = []
    lineas = [f'armado: {datetime.now():%Y-%m-%d %H:%M}', f'commit: {_git("log", "-1", "--format=%h %ad %s")}',
              'git status:', _git('status', '--short') or '(sin cambios)', '', 'archivos (última modificación):']
    temporal = destino.with_suffix('.tmp')
    with zipfile.ZipFile(temporal, 'w', zipfile.ZIP_DEFLATED) as z:
        for carpeta, archivos in _fuentes():
            for archivo in archivos:
                ruta = carpeta / archivo
                nombre = ruta.relative_to(gc.BASE_DIR).as_posix()
                datos = _leer(ruta) if ruta.exists() else None
                if datos is None:
                    # errores.log solo existe si hubo algún error.
                    if archivo != 'errores.log':
                        faltan.append(f'{nombre} ({"incompleto" if ruta.exists() else "no existe"})')
                    continue
                z.writestr(nombre, datos)
                lineas.append(f'  {nombre}  {datetime.fromtimestamp(ruta.stat().st_mtime):%Y-%m-%d %H:%M}')
        lineas += ['', 'faltan:'] + [f'  {f}' for f in faltan]
        z.writestr('info.txt', '\n'.join(lineas) + '\n')
    temporal.replace(destino)
    return faltan


def instalar(origen: Path) -> int:
    """Deja cada archivo del zip en su carpeta; devuelve cuántos instaló."""
    permitidos = {(c / a).relative_to(gc.BASE_DIR).as_posix(): c / a for c, archivos in _fuentes() for a in archivos}
    # El errores.log es de Windows: queda dentro del zip para leerlo, sin mezclarlo con los del Mac.
    permitidos.pop((gc.CARPETA_LOGS / 'errores.log').relative_to(gc.BASE_DIR).as_posix())
    n = 0
    with zipfile.ZipFile(origen) as z:
        for nombre in z.namelist():
            ruta = permitidos.get(nombre)
            if ruta is None:
                continue
            ruta.parent.mkdir(parents=True, exist_ok=True)
            temporal = ruta.with_name(ruta.name + '.tmp')
            temporal.write_bytes(z.read(nombre))
            temporal.replace(ruta)
            n += 1
        print(z.read('info.txt').decode('utf-8'))
    return n


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('comando', nargs='?', choices=['empaquetar', 'instalar'], default='empaquetar')
    args = ap.parse_args(argv)
    zip_ = gc.BASE_DIR / NOMBRE_ZIP
    if args.comando == 'instalar':
        if not zip_.exists():
            print(f'No está {zip_}')
            return 1
        print(f'{instalar(zip_)} archivos instalados.')
        return 0
    faltan = empaquetar(zip_)
    print(f'Listo: {zip_} ({zip_.stat().st_size / 1e6:.0f} MB)')
    if faltan:
        print('Faltó:\n  ' + '\n  '.join(faltan))
    return 0


if __name__ == '__main__':
    sys.exit(main())
