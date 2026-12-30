"""
X5V5_monitor.py

Monitor visual de los loops (`[X5V5-C13]`; diseño en `docs/plans/x5v5_monitor.md`): una página local que sigue a `/ejecutar_loops`.

    python scripts/X5V5_monitor.py iniciar [--n-ciclos N]     # levanta el servidor en segundo plano y abre la página
    python scripts/X5V5_monitor.py anotar --activo A          # paso 0 de la skill: fase `formulando`
    python scripts/X5V5_monitor.py anotar --hipotesis H --estimado-s S   # paso 2: fase `corriendo`
    python scripts/X5V5_monitor.py anotar --fin-ciclo         # después del paso 3: fase `ciclo_listo`
    python scripts/X5V5_monitor.py parar [--motivo M]         # marca `terminado` y baja el servidor
    python scripts/X5V5_monitor.py estado                     # lo mismo que `/estado`, por consola

Solo biblioteca estándar y `config` (que solo importa `pathlib`): el servidor no arrastra pandas. No modifica ningún otro
`X5V5_*`: el avance sale de `resources/x5/v5/progreso.log` (lo escribe `Progreso`, de `X5V5_correr.py`) y lo que el log no sabe
(activo, fase, estimación) de `resources/x5/v5/loop_vivo.json`, que escribe `anotar`.

`iniciar`, `anotar` y `parar` salen siempre con código 0 y dejan el motivo por stderr si fallan: una falla del monitor no es
un error del ciclo. Las rutas van con el parámetro `destino`, como en los demás `X5V5_*`.
"""

import argparse
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import webbrowser
from datetime import datetime, timedelta
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import NamedTuple, Optional

import config as gc
import X5V5_proximo

PAGINA = gc.BASE_DIR / 'X5' / 'v5' / 'monitor'
PUERTO = 8765                   # provisorio (`docs/plans/x5v5_monitor.md`, decisiones abiertas)
FIRMA = 'x5v5_monitor'          # lo que dice `/salud`: así se distingue de otro programa en el mismo puerto
VERSION_VIVO = 1

UMBRAL_SIN_AVANCE_S = 300       # `corriendo` sin línea nueva en el log (Mauricio, 2026-12-29: 5 minutos)
UMBRAL_SIN_SENAL_S = 3600       # `formulando` y entre ciclos: el hueco entre dos tandas seguidas (formular, cerrar, cargar) tiene mediana
                                # de 13 min y p90 de 65 min en las 60 tandas guardadas (2026-12-29, incluye pausas), sin medida directa
UMBRAL_CIERRE_S = 600           # análisis, panel y resumen tras la última corrida: hasta el commit pasan unos 5 s (19 ciclos), más el rehacer
                                # de la corrida ganadora (41 a 46 s en BTCUSD y ETHUSD)
MARGEN_CIERRE_S = 30            # análisis, panel y resumen tras la última corrida (el margen de la línea del ciclo de la skill)
MIN_TRANSCURRIDO_S = 120        # antes de esto (o de MIN_FRACCION) el restante sale de la estimación previa de la skill
MIN_FRACCION = 0.05
VENTANA_LOG = 64 * 1024         # el log solo se agrega y no se trunca: se lee la cola
APAGADO_S = 3 * 3600            # el servidor se baja solo tras este tiempo sin cambios en el log ni en `loop_vivo.json`
ESPERA_TERMINADO_S = 6          # `parar` deja ver `terminado` tres sondeos de la página antes de bajar el servidor
ESPERA_ARRANQUE_S = 5.0


class Rutas:
    def __init__(self, destino=None, pagina=None):
        self.destino = Path(destino) if destino else gc.CARPETA_X5_V5
        self.hipotesis = self.destino / 'hipotesis' if destino else gc.CARPETA_X5_V5_HIPOTESIS   # las pruebas no leen las reales
        self.pagina = Path(pagina) if pagina else PAGINA
        self.log = self.destino / 'progreso.log'
        self.vivo = self.destino / 'loop_vivo.json'
        self.pid = self.destino / 'monitor.pid'
        self.registro = self.destino / 'monitor.log'


# ---------------------------------------------------------------------------------------------------------------------
# Lector del log
# ---------------------------------------------------------------------------------------------------------------------

# `X5V5_correr.Progreso` agrega líneas de `tqdm.format_meter`: "ACTIVO H###:  67%|barra| n/total [mm:ss<mm:ss,  1.32corrida/s]".
# De la línea solo se usan el activo, la hipótesis, `n`, `total` y el transcurrido: la tasa cambia de `corrida/s` a `s/corrida`
# con menos de 1 corrida por segundo y el restante de tqdm es una media móvil que salta, así que no se leen.
_LINEA = re.compile(r'^(?P<activo>\S+) (?P<hip>H\d+):\s+\d+%\|.*\|\s*(?P<n>\d+)/(?P<total>\d+)\s*'
                    r'\[(?P<el>(?:\d+:)?\d{2}:\d{2})<(?P<rem>(?:\d+:)?\d{2}:\d{2}|\?),')


class Linea(NamedTuple):
    activo: str
    hipotesis: str
    n: int
    total: int
    transcurrido_s: int
    restante_tqdm_s: Optional[int]


def _segundos(texto: str) -> int:
    s = 0
    for parte in texto.split(':'):
        s = s * 60 + int(parte)
    return s


def parsear_linea(texto: str) -> Optional[Linea]:
    m = _LINEA.match(texto)
    if not m:
        return None
    rem = m.group('rem')
    return Linea(m.group('activo'), m.group('hip'), int(m.group('n')), int(m.group('total')), _segundos(m.group('el')),
                 None if rem == '?' else _segundos(rem))


def leer_cola(ruta: Path, ventana: int = VENTANA_LOG) -> list:
    """Las líneas completas de los últimos `ventana` bytes del log. La barra es multibyte: se decodifica con `replace`."""
    try:
        with open(ruta, 'rb') as f:
            f.seek(0, os.SEEK_END)
            tam = f.tell()
            f.seek(max(0, tam - ventana))
            datos = f.read()
            salto = tam > ventana
    except OSError:
        return []
    lineas = datos.decode('utf-8', errors='replace').split('\n')
    if salto:
        lineas = lineas[1:]                      # la primera puede venir cortada
    return [x for x in lineas[:-1] if x.strip()] if lineas else []   # la última sin '\n' está a medio escribir


def buscar_tanda(lineas: list, activo: str, hipotesis: str):
    """(última línea de la hipótesis, `n` de la primera línea de su última tanda o None, si alguna línea del log se reconoció).
    Una hipótesis retomada repite su ID en el log: la tanda vigente parte donde el transcurrido vuelve a 00:00. Si esa primera
    línea no cabe en la ventana leída, `n0` queda en None."""
    parseadas = [parsear_linea(x) for x in lineas]
    reconocida = any(p is not None for p in parseadas)
    mias = [p for p in parseadas if p is not None and p.activo == activo and p.hipotesis == hipotesis]
    if not mias:
        return None, None, reconocida
    i = len(mias) - 1
    while i > 0 and mias[i - 1].transcurrido_s <= mias[i].transcurrido_s:
        i -= 1
    n0 = mias[i].n if mias[i].transcurrido_s == 0 else None
    return mias[-1], n0, reconocida


# ---------------------------------------------------------------------------------------------------------------------
# loop_vivo.json
# ---------------------------------------------------------------------------------------------------------------------

def _escribir(ruta: Path, texto: str) -> None:
    """Archivo temporal propio de cada llamada y reemplazo: un corte no deja un archivo a medias (el patrón de `X5V5_panel`)."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=ruta.parent, prefix=f'.{ruta.name}.', suffix='.tmp')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(texto)
        os.replace(tmp, ruta)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def _ahora() -> datetime:
    return datetime.now().astimezone()


def _iso(dt: datetime) -> str:
    return dt.isoformat(timespec='seconds')


def _fecha(texto) -> Optional[datetime]:
    try:
        dt = datetime.fromisoformat(texto)
    except (TypeError, ValueError):
        return None
    return dt if dt.tzinfo else dt.astimezone()


def _mtime(ruta: Path) -> Optional[datetime]:
    try:
        return datetime.fromtimestamp(ruta.stat().st_mtime).astimezone()
    except OSError:
        return None


def leer_vivo(ruta: Path):
    """El dict de `loop_vivo.json`, `None` si no existe y `False` si existe pero no se puede leer."""
    try:
        texto = ruta.read_text(encoding='utf-8')
    except FileNotFoundError:
        return None
    except OSError:
        return False
    try:
        d = json.loads(texto)
    except ValueError:
        return False
    return d if isinstance(d, dict) else False


def _proximo(rutas: Rutas, d: dict, en_curso=None):
    """El activo fijo de `/ejecutar_loops ACTIVO` o el que dice la regla (`[X5V5-C15]`); None deja "por definir"."""
    if d.get('activo_fijo'):
        return d['activo_fijo']
    try:
        return X5V5_proximo.proximo(en_curso, rutas.hipotesis, rutas.destino)
    except Exception as e:          # sin predicción el monitor sigue igual
        print(f'monitor: no pude ver el próximo activo ({type(e).__name__}: {e})', file=sys.stderr)
        return None


def anotar(rutas: Rutas, ahora: datetime, activo=None, hipotesis=None, estimado_s=None, proximo=None, fin_ciclo=False,
           n_ciclos=None) -> dict:
    """Mezcla lo recibido con lo que ya había en `loop_vivo.json` (conserva las claves que no conoce).
    `--activo` (paso 0) abre un ciclo en `formulando`; `--hipotesis` (paso 2) pasa a `corriendo`; `--fin-ciclo` (después del
    paso 3) a `ciclo_listo`. El número de ciclo lo suma esta función desde el archivo, no la memoria de la sesión."""
    d = leer_vivo(rutas.vivo) or {}
    d['version'] = VERSION_VIVO
    if activo:
        for k in ('hipotesis', 'estimado_s', 'terminado', 'motivo'):
            d.pop(k, None)
        d.update(activo=activo, fase='formulando', ciclo=int(d.get('ciclo') or 0) + 1, inicio_fase=_iso(ahora), proximo=proximo)
    elif hipotesis:
        d.update(hipotesis=hipotesis, fase='corriendo', inicio_fase=_iso(ahora))
        if estimado_s is None:
            d.pop('estimado_s', None)
        else:
            d['estimado_s'] = int(estimado_s)
        d['proximo'] = proximo or _proximo(rutas, d, en_curso=d.get('activo'))
    elif fin_ciclo:
        d.update(fase='ciclo_listo', inicio_fase=_iso(ahora), proximo=_proximo(rutas, d))
    else:
        raise ValueError('anotar necesita --activo, --hipotesis o --fin-ciclo')
    if n_ciclos is not None:
        d['n_ciclos'] = int(n_ciclos)
    _escribir(rutas.vivo, json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    return d


# ---------------------------------------------------------------------------------------------------------------------
# Estado (lo que devuelve `/estado`)
# ---------------------------------------------------------------------------------------------------------------------

def estado(ahora: datetime, rutas: Rutas) -> dict:
    """Junta el log y `loop_vivo.json` en lo que la página pinta. El reloj entra como parámetro: la tabla de estados se prueba
    sin esperar. La página no calcula nada salvo `termino − hora actual`."""
    e = {'ahora': _iso(ahora), 'edad_dato_s': None, 'estado': 'sin_datos', 'ciclo': None, 'n_ciclos': None, 'activo': None,
         'hipotesis': None, 'fase': None, 'hechas': None, 'total': None, 'progreso': None, 'transcurrido_s': None,
         'restante_s': None, 'termino': None, 'proximo': None, 'sin_avance_desde': None, 'terminado': None, 'motivo': None,
         'aviso': ''}
    vivo = leer_vivo(rutas.vivo)
    if vivo is None:
        e['aviso'] = 'esperando que parta /ejecutar_loops'
        return e
    if vivo is False:
        e['aviso'] = 'loop_vivo.json ilegible'
        return e
    fase = vivo.get('fase')
    inicio = _fecha(vivo.get('inicio_fase')) or _mtime(rutas.vivo) or ahora
    e.update(ciclo=vivo.get('ciclo'), n_ciclos=vivo.get('n_ciclos'), activo=vivo.get('activo'),
             hipotesis=vivo.get('hipotesis'), fase=fase, proximo=vivo.get('proximo'))

    if fase == 'terminado':
        e.update(estado='detenido', terminado=vivo.get('terminado'), motivo=vivo.get('motivo'))
        return e

    ultima, umbral, nombre_aviso = inicio, UMBRAL_SIN_SENAL_S, 'sin_senal'
    if fase == 'corriendo' and e['activo'] and e['hipotesis']:
        ultima, umbral, nombre_aviso = _corriendo(e, vivo, ahora, rutas, inicio)
    elif fase == 'iniciando':
        e['aviso'] = 'esperando el primer ciclo'
    elif fase == 'ciclo_listo':
        e['aviso'] = 'ciclo terminado, eligiendo el siguiente'

    e['edad_dato_s'] = max(0, int((ahora - ultima).total_seconds()))
    e['estado'] = 'normal'
    if e['edad_dato_s'] >= umbral:
        e['estado'] = nombre_aviso
        e['sin_avance_desde'] = _iso(ultima)
    termino = _fecha(e['termino'])
    if termino is not None:
        e['restante_s'] = max(0, int((termino - ahora).total_seconds()))
        if ahora > termino and e['fase'] in ('corriendo', 'cerrando') and not e['aviso']:
            e['aviso'] = 'pasada la hora estimada'
    return e


def _cierre_listo(rutas: Rutas, activo: str, hipotesis: str, inicio: datetime) -> Optional[datetime]:
    """Cuándo terminó la tanda, si ya terminó: la carpeta de trabajo (`.H###.corriendo`) se renombró a `H###` y trae un
    `corrida.json` de esta fase."""
    mt = _mtime(rutas.destino / activo / hipotesis / 'corrida.json')
    if mt is not None and mt >= inicio and not (rutas.destino / activo / f'.{hipotesis}.corriendo').exists():
        return mt
    return None


def _corriendo(e: dict, vivo: dict, ahora: datetime, rutas: Rutas, inicio: datetime):
    """Completa `e` para la fase `corriendo` y devuelve (hora de la última señal, umbral, nombre del estado de aviso)."""
    lineas = leer_cola(rutas.log)
    ult, n0, reconocida = buscar_tanda(lineas, e['activo'], e['hipotesis'])
    mt_log = _mtime(rutas.log)
    estimado = vivo.get('estimado_s')
    termino_previo = inicio + timedelta(seconds=estimado) if isinstance(estimado, (int, float)) else None
    cierre = _cierre_listo(rutas, e['activo'], e['hipotesis'], inicio)
    if ult is None or mt_log is None or mt_log < inicio:      # la línea es de una hipótesis anterior o todavía no hay ninguna
        if lineas and not reconocida:
            e['aviso'] = 'formato de progreso no reconocido'
        else:
            e['aviso'] = 'preparando datos'
        if cierre:
            e['fase'], e['aviso'] = 'cerrando', ''
        if termino_previo:
            e['termino'] = _iso(termino_previo)
        if cierre:
            return cierre, UMBRAL_CIERRE_S, 'sin_senal'
        return inicio, UMBRAL_SIN_AVANCE_S, 'sin_avance'

    e.update(hechas=ult.n, total=ult.total, progreso=round(ult.n / ult.total, 3) if ult.total else None,
             transcurrido_s=ult.transcurrido_s)
    hechas_tanda = ult.n - n0 if n0 is not None else None
    temprano = ult.transcurrido_s < MIN_TRANSCURRIDO_S or (
        n0 is not None and ult.total > n0 and hechas_tanda / (ult.total - n0) < MIN_FRACCION)
    if ult.n >= ult.total or cierre:
        e['fase'] = 'cerrando'
    if ult.n >= ult.total:
        termino = mt_log + timedelta(seconds=MARGEN_CIERRE_S)
    elif hechas_tanda and not temprano:
        restante_bt = (ult.total - ult.n) * ult.transcurrido_s / hechas_tanda      # promedio acumulado desde n0
        termino = mt_log + timedelta(seconds=restante_bt + MARGEN_CIERRE_S)
    elif termino_previo:
        termino = termino_previo
    elif ult.restante_tqdm_s is not None:
        termino = mt_log + timedelta(seconds=ult.restante_tqdm_s + MARGEN_CIERRE_S)
    else:
        termino = None
    if termino is not None:
        e['termino'] = _iso(termino)
    if e['fase'] == 'cerrando':
        return max(mt_log, cierre or mt_log), UMBRAL_CIERRE_S, 'sin_senal'
    return mt_log, UMBRAL_SIN_AVANCE_S, 'sin_avance'


# ---------------------------------------------------------------------------------------------------------------------
# Servidor
# ---------------------------------------------------------------------------------------------------------------------

def _crear_handler(rutas: Rutas):
    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(rutas.pagina), **kwargs)

        def log_message(self, *args):    # con un sondeo cada 2 segundos serían unas 1.800 líneas por hora
            pass

        def end_headers(self):
            self.send_header('Cache-Control', 'no-store')
            super().end_headers()

        def _json(self, d: dict):
            cuerpo = json.dumps(d, ensure_ascii=False).encode()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(cuerpo)))
            self.end_headers()
            self.wfile.write(cuerpo)

        def do_GET(self):
            if self.headers.get('Host', '').rsplit(':', 1)[0] not in ('127.0.0.1', 'localhost'):
                self.send_error(403)         # contra el rebinding de DNS: solo se atiende por localhost
                return
            ruta = self.path.split('?', 1)[0]
            if ruta == '/estado':
                self._json(estado(_ahora(), rutas))
            elif ruta == '/salud':
                self._json({'app': FIRMA, 'pid': os.getpid()})
            else:
                super().do_GET()

    return Handler


def _vigilar(srv, rutas: Rutas, apagado_s: float, revisar_cada_s: float) -> None:
    """Baja el servidor solo si nadie lo paró: tras `apagado_s` sin cambios en el log ni en `loop_vivo.json`."""
    arranque = _ahora()
    while True:
        time.sleep(revisar_cada_s)
        ultimo = max([t for t in (_mtime(rutas.log), _mtime(rutas.vivo), arranque) if t is not None])
        if (_ahora() - ultimo).total_seconds() > apagado_s:
            srv.shutdown()
            return


def servir(rutas: Rutas, puerto: int, apagado_s: float = APAGADO_S) -> int:
    try:
        srv = ThreadingHTTPServer(('127.0.0.1', puerto), _crear_handler(rutas))
    except OSError as e:
        print(f'monitor: no pude abrir 127.0.0.1:{puerto} ({e})', file=sys.stderr)
        return 1
    puerto_real = srv.server_address[1]
    _escribir(rutas.pid, json.dumps({'pid': os.getpid(), 'puerto': puerto_real}))
    threading.Thread(target=_vigilar, args=(srv, rutas, apagado_s, min(60.0, max(0.2, apagado_s / 4))), daemon=True).start()
    try:
        signal.signal(signal.SIGTERM, lambda *_: threading.Thread(target=srv.shutdown).start())
    except ValueError:           # fuera del hilo principal (pruebas): se baja con `shutdown`
        pass
    try:
        srv.serve_forever()
    finally:
        srv.server_close()
        info = _leer_pid(rutas)
        if info and info.get('pid') == os.getpid():
            rutas.pid.unlink(missing_ok=True)
    return 0


def _leer_pid(rutas: Rutas):
    try:
        d = json.loads(rutas.pid.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) and isinstance(d.get('pid'), int) and isinstance(d.get('puerto'), int) else None


def _salud(puerto: int, espera_s: float = 1.0):
    try:
        with urllib.request.urlopen(f'http://127.0.0.1:{puerto}/salud', timeout=espera_s) as r:
            d = json.loads(r.read())
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) and d.get('app') == FIRMA else None


def _es_monitor(pid: int) -> bool:
    """El pid sigue vivo y su comando es este script: un pid reutilizado por otro programa no se mata."""
    try:
        comando = subprocess.run(['ps', '-p', str(pid), '-o', 'command='], capture_output=True, text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        return False
    return 'X5V5_monitor.py' in comando


def iniciar(rutas: Rutas, puerto: int = PUERTO, n_ciclos=None, abrir=webbrowser.open, ahora=None,
            espera_s: float = ESPERA_ARRANQUE_S, activo_fijo=None) -> str:
    """Deja `loop_vivo.json` en `iniciando` (el estado de una sesión anterior ya no vale), levanta el servidor si hace falta y
    abre la página. Si ya hay uno que responde con la firma, solo abre la página."""
    ahora = ahora or _ahora()
    d = {'version': VERSION_VIVO, 'fase': 'iniciando', 'inicio_fase': _iso(ahora)}
    if n_ciclos is not None:
        d['n_ciclos'] = int(n_ciclos)
    if activo_fijo:
        d['activo_fijo'] = activo_fijo
    _escribir(rutas.vivo, json.dumps(d, ensure_ascii=False, indent=2) + '\n')

    info = _leer_pid(rutas)
    if info and _salud(info['puerto']) and _es_monitor(info['pid']):
        url = f"http://127.0.0.1:{info['puerto']}/"
        abrir(url)
        return f'monitor ya corriendo en {url}'
    if info:
        rutas.pid.unlink(missing_ok=True)       # quedó de una sesión cortada o de un pid reutilizado

    rutas.destino.mkdir(parents=True, exist_ok=True)
    with open(rutas.registro, 'ab') as registro:
        p = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), 'servir', '--puerto', str(puerto),
                              '--destino', str(rutas.destino), '--pagina', str(rutas.pagina)],
                             stdin=subprocess.DEVNULL, stdout=registro, stderr=registro, start_new_session=True, close_fds=True)
    t0 = time.time()
    while time.time() - t0 < espera_s:
        s = _salud(puerto, espera_s=0.5)
        if s and s.get('pid') == p.pid:
            url = f'http://127.0.0.1:{puerto}/'
            abrir(url)
            return f'monitor listo en {url}'
        if p.poll() is not None:
            break
        time.sleep(0.05)
    return f'monitor: no pude levantarlo en 127.0.0.1:{puerto}, el puerto puede estar ocupado (ver {rutas.registro})'


def parar(rutas: Rutas, ahora=None, motivo=None, espera_s: float = ESPERA_TERMINADO_S, dormir=time.sleep) -> str:
    """Escribe `terminado`, deja unos segundos para que la página lo muestre y baja el servidor del `monitor.pid`, solo si ese
    pid es de este script. La pestaña queda abierta con el último cuadro (el servidor no puede cerrarla)."""
    ahora = ahora or _ahora()
    d = leer_vivo(rutas.vivo) or {}
    d.update(version=VERSION_VIVO, fase='terminado', terminado=_iso(ahora), motivo=motivo)
    _escribir(rutas.vivo, json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    info = _leer_pid(rutas)
    if not info:
        rutas.pid.unlink(missing_ok=True)
        return 'no había un monitor corriendo'
    if not _es_monitor(info['pid']):
        rutas.pid.unlink(missing_ok=True)
        return f"monitor.pid apuntaba a un proceso que no es el monitor (pid {info['pid']}): no lo toqué"
    dormir(espera_s)
    os.kill(info['pid'], signal.SIGTERM)
    t0 = time.time()
    while time.time() - t0 < 5 and _es_monitor(info['pid']):
        time.sleep(0.05)
    if _es_monitor(info['pid']):
        return f"monitor (pid {info['pid']}) no se bajó con SIGTERM"
    rutas.pid.unlink(missing_ok=True)
    return 'monitor detenido'


def _main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[1])
    sub = ap.add_subparsers(dest='cmd', required=True)

    def comun(p, pagina=False):
        p.add_argument('--destino', default=None, help='carpeta de resources/x5/v5 (pruebas)')
        if pagina:
            p.add_argument('--pagina', default=None, help='carpeta de la página (pruebas)')

    p = sub.add_parser('iniciar')
    comun(p, True)
    p.add_argument('--n-ciclos', type=int, default=None)
    p.add_argument('--activo-fijo', default=None)
    p.add_argument('--puerto', type=int, default=PUERTO)
    p.add_argument('--sin-navegador', action='store_true')
    p = sub.add_parser('anotar')
    comun(p)
    p.add_argument('--activo')
    p.add_argument('--hipotesis')
    p.add_argument('--estimado-s', type=int, default=None)
    p.add_argument('--proximo', default=None)
    p.add_argument('--fin-ciclo', action='store_true')
    p = sub.add_parser('parar')
    comun(p)
    p.add_argument('--motivo', default=None)
    p.add_argument('--espera-s', type=float, default=ESPERA_TERMINADO_S)
    p = sub.add_parser('estado')
    comun(p)
    p = sub.add_parser('servir', help='(interno) el servidor en primer plano')
    comun(p, True)
    p.add_argument('--puerto', type=int, default=PUERTO)
    p.add_argument('--apagado-s', type=float, default=APAGADO_S)
    a = ap.parse_args(argv)
    rutas = Rutas(a.destino, getattr(a, 'pagina', None))

    if a.cmd == 'estado':
        print(json.dumps(estado(_ahora(), rutas), ensure_ascii=False, indent=2))
        return 0
    if a.cmd == 'servir':
        return servir(rutas, a.puerto, a.apagado_s)
    try:
        if a.cmd == 'iniciar':
            print(iniciar(rutas, a.puerto, a.n_ciclos, abrir=(lambda url: None) if a.sin_navegador else webbrowser.open,
                          activo_fijo=a.activo_fijo))
        elif a.cmd == 'anotar':
            d = anotar(rutas, _ahora(), a.activo, a.hipotesis, a.estimado_s, a.proximo, a.fin_ciclo)
            print(f"loop_vivo: ciclo {d.get('ciclo')} {d.get('activo')} {d.get('fase')}")
        else:
            print(parar(rutas, motivo=a.motivo, espera_s=a.espera_s))
    except Exception as e:      # una falla del monitor no es un error del ciclo
        print(f'monitor: {a.cmd} falló ({type(e).__name__}: {e})', file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(_main())
