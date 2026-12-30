"""
[X5V5-C13] Monitor visual de los loops (scripts/X5V5_monitor.py; criterios en docs/plans/x5v5_monitor.md).

El caso fijo es el ejemplo del documento: TSLA H045, 1.355 de 2.013 corridas a los 7 m 42 s (la línea 46 del log real de esa
tanda, en `tests/fixtures/progreso_tsla_h045.log`), escrita a las 17:39:05; a las 17:39:09 la página debe decir 67 %, quedan
250 s y termina a las 17:43:19.

    conda run -n revenAI python -m pytest tests/test_x5v5_monitor.py -q
"""

import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import config as gc  # noqa: E402
import X5V5_correr as c  # noqa: E402
import X5V5_monitor as mon  # noqa: E402

TZ = timezone(timedelta(hours=-3))
T0 = datetime(2026, 12, 29, 17, 39, 5, tzinfo=TZ)           # cuándo se escribió la línea del ejemplo
INICIO = datetime(2026, 12, 29, 17, 31, 20, tzinfo=TZ)      # cuándo la skill anotó el paso 2
FIXTURE = Path(__file__).parent / 'fixtures' / 'progreso_tsla_h045.log'
LINEAS = FIXTURE.read_text(encoding='utf-8').splitlines()
PRIMERA, LINEA_46 = LINEAS[0], LINEAS[45]


@pytest.fixture
def rutas(tmp_path):
    return mon.Rutas(destino=tmp_path / 'x5v5', pagina=tmp_path / 'pagina')


def _log(rutas, lineas, cuando=T0):
    rutas.destino.mkdir(parents=True, exist_ok=True)
    rutas.log.write_text('\n'.join(lineas) + '\n', encoding='utf-8')
    ts = cuando.timestamp()
    os.utime(rutas.log, (ts, ts))


def _vivo(rutas, **campos):
    d = {'version': 1, 'ciclo': 3, 'n_ciclos': None, 'activo': 'TSLA', 'hipotesis': 'H045', 'fase': 'corriendo',
         'inicio_fase': INICIO.isoformat(), 'estimado_s': 800, 'proximo': None}
    d.update(campos)
    d = {k: v for k, v in d.items() if v is not None or k in ('n_ciclos', 'proximo')}
    rutas.destino.mkdir(parents=True, exist_ok=True)
    rutas.vivo.write_text(json.dumps(d), encoding='utf-8')


def _puerto_libre():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


# ---------------------------------------------------------------------------------------------------------------------
# 1. Lector del log
# ---------------------------------------------------------------------------------------------------------------------

def test_las_71_lineas_reales_se_leen():
    assert len(LINEAS) == 71
    leidas = [mon.parsear_linea(x) for x in LINEAS]
    assert all(p is not None for p in leidas)
    assert {(p.activo, p.hipotesis, p.total) for p in leidas} == {('TSLA', 'H045', 2013)}
    assert [p.n for p in leidas] == sorted(p.n for p in leidas)
    assert [p.transcurrido_s for p in leidas] == sorted(p.transcurrido_s for p in leidas)
    assert leidas[0] == mon.Linea('TSLA', 'H045', 0, 2013, 0, None)         # `[00:00<?, ?corrida/s]`
    assert leidas[45] == mon.Linea('TSLA', 'H045', 1355, 2013, 462, 496)    # 07:42 transcurridos, tqdm dice 08:16
    assert leidas[-1] == mon.Linea('TSLA', 'H045', 2013, 2013, 712, 0)


def test_lineas_inventadas_con_tqdm_format_meter():
    def meter(n, total, elapsed, rate, prefix='BTCUSD H061'):
        return tqdm.format_meter(n=n, total=total, elapsed=elapsed, unit='corrida', prefix=prefix, ncols=100, rate=rate,
                                 ascii=False)
    lenta = meter(100, 1392, 513, 1 / 5.13)
    assert 's/corrida' in lenta                                            # con menos de 1 corrida por segundo
    assert mon.parsear_linea(lenta).n == 100 and mon.parsear_linea(lenta).transcurrido_s == 513
    horas = meter(900, 1392, 3725, 0.24)
    assert 'h' not in horas and '1:02:05' in horas
    assert mon.parsear_linea(horas) == mon.Linea('BTCUSD', 'H061', 900, 1392, 3725, mon.parsear_linea(horas).restante_tqdm_s)
    primera = meter(0, 1392, 0, None)
    assert '?' in primera and mon.parsear_linea(primera) == mon.Linea('BTCUSD', 'H061', 0, 1392, 0, None)
    assert mon.parsear_linea(LINEA_46[:30]) is None                         # línea cortada
    assert mon.parsear_linea('') is None and mon.parsear_linea('algo que no es una barra') is None


def test_cola_descarta_la_linea_cortada_y_la_incompleta(tmp_path):
    ruta = tmp_path / 'p.log'
    ruta.write_text(PRIMERA + '\n' + LINEA_46 + '\n' + LINEA_46[:40], encoding='utf-8')    # la última sin '\n'
    assert mon.leer_cola(ruta) == [PRIMERA, LINEA_46]
    ruta.write_text('\n'.join(LINEAS) + '\n', encoding='utf-8')
    cola = mon.leer_cola(ruta, ventana=1000)                                # seek: la primera línea puede venir cortada
    assert 3 <= len(cola) < 10 and cola[-1] == LINEAS[-1]
    assert all(mon.parsear_linea(x) is not None for x in cola)
    assert mon.leer_cola(tmp_path / 'no_existe.log') == []


def test_tanda_retomada_busca_su_primera_linea():
    antes = [PRIMERA.replace('0/2013', '0/2013'), LINEA_46]                  # una tanda vieja de la misma hipótesis
    retomada = [LINEA_46.replace('1355/2013 [07:42<08:16', '300/2013 [00:00<?').replace('67%', '15%'),
                LINEA_46.replace('1355/2013 [07:42<08:16', '500/2013 [05:00<10:00')]
    ult, n0, rec = mon.buscar_tanda(antes + retomada, 'TSLA', 'H045')
    assert rec and ult.n == 500 and n0 == 300
    ult, n0, _ = mon.buscar_tanda(antes + retomada, 'TSLA', 'H046')
    assert ult is None and n0 is None
    ult, n0, _ = mon.buscar_tanda([LINEA_46], 'TSLA', 'H045')                # su primera línea no cabe en la ventana
    assert ult.n == 1355 and n0 is None


# ---------------------------------------------------------------------------------------------------------------------
# 2. Contrato con `Progreso` y rutas
# ---------------------------------------------------------------------------------------------------------------------

def test_progreso_real_escribe_lineas_que_el_lector_entiende(tmp_path, monkeypatch):
    reloj = iter(range(0, 10_000, 11))      # cada llamada pasan 11 s: `avanzar` escribe una línea por corrida
    monkeypatch.setattr(c, '_reloj', lambda: next(reloj))
    registro = tmp_path / 'progreso.log'
    p = c.Progreso('BTCUSD H061', 1392, 300, registro)                      # tanda retomada: `initial` > 0, total sobre 1.000
    for _ in range(5):
        p.avanzar()
    p.cerrar()
    leidas = [mon.parsear_linea(x) for x in registro.read_text(encoding='utf-8').splitlines()]
    assert len(leidas) >= 5 and all(x is not None for x in leidas)
    assert all((x.activo, x.hipotesis, x.total) == ('BTCUSD', 'H061', 1392) for x in leidas)
    assert leidas[0].n == 300 and leidas[-1].n == 305


def test_la_ruta_del_log_es_la_de_progreso():
    assert mon.Rutas().log == gc.CARPETA_X5_V5 / 'progreso.log'
    fuente = (Path(__file__).parent.parent / 'scripts' / 'X5V5_correr.py').read_text(encoding='utf-8')
    assert "tmp.parent.parent / 'progreso.log'" in fuente          # {CARPETA_X5_V5}/{ACTIVO}/.H###.corriendo -> CARPETA_X5_V5


# ---------------------------------------------------------------------------------------------------------------------
# 3. estado(ahora, rutas) con el reloj inyectado
# ---------------------------------------------------------------------------------------------------------------------

def test_el_ejemplo_del_documento(rutas):
    _vivo(rutas)
    _log(rutas, [PRIMERA, LINEA_46])
    e = mon.estado(T0 + timedelta(seconds=4), rutas)
    assert (e['estado'], e['fase'], e['activo'], e['hipotesis'], e['ciclo']) == ('normal', 'corriendo', 'TSLA', 'H045', 3)
    assert (e['hechas'], e['total'], e['progreso'], e['transcurrido_s']) == (1355, 2013, 0.673, 462)
    assert datetime.fromisoformat(e['termino']) == datetime(2026, 12, 29, 17, 43, 19, tzinfo=TZ)
    assert e['restante_s'] == 250 and e['edad_dato_s'] == 4
    assert e['proximo'] is None and e['sin_avance_desde'] is None and e['aviso'] == ''


def test_el_amber_sale_a_los_cinco_minutos(rutas):
    _vivo(rutas)
    _log(rutas, [PRIMERA, LINEA_46])
    assert mon.estado(T0 + timedelta(seconds=299), rutas)['estado'] == 'normal'      # 4 m 59 s
    e = mon.estado(T0 + timedelta(seconds=301), rutas)                               # 5 m 01 s
    assert e['estado'] == 'sin_avance' and datetime.fromisoformat(e['sin_avance_desde']) == T0


def test_formulando_y_entre_ciclos_tienen_umbral_propio(rutas):
    _vivo(rutas, fase='formulando', hipotesis=None, estimado_s=None)
    e = mon.estado(INICIO + timedelta(minutes=59), rutas)
    assert (e['estado'], e['fase'], e['hechas']) == ('normal', 'formulando', None)
    assert mon.estado(INICIO + timedelta(minutes=61), rutas)['estado'] == 'sin_senal'
    _vivo(rutas, fase='ciclo_listo')
    assert mon.estado(INICIO + timedelta(minutes=1), rutas)['aviso'].startswith('ciclo terminado')


def test_log_de_otra_hipotesis_o_anterior_al_inicio_dice_preparando(rutas):
    _vivo(rutas)
    _log(rutas, [x.replace('H045', 'H044') for x in (PRIMERA, LINEA_46)])
    e = mon.estado(INICIO + timedelta(seconds=30), rutas)
    assert (e['fase'], e['aviso'], e['hechas']) == ('corriendo', 'preparando datos', None)
    assert datetime.fromisoformat(e['termino']) == INICIO + timedelta(seconds=800)   # la estimación previa de la skill
    _log(rutas, [PRIMERA, LINEA_46], cuando=INICIO - timedelta(minutes=5))           # misma hipótesis, pero de antes de la fase
    assert mon.estado(INICIO + timedelta(seconds=30), rutas)['aviso'] == 'preparando datos'
    assert mon.estado(INICIO + timedelta(seconds=30), rutas)['estado'] == 'normal'


def test_al_comenzar_se_usa_la_estimacion_previa(rutas):
    _vivo(rutas)
    primera_hora = LINEA_46.replace('1355/2013 [07:42<08:16', '40/2013 [01:00<50:00')    # menos de 2 minutos y menos del 5 %
    _log(rutas, [PRIMERA, primera_hora], cuando=INICIO + timedelta(seconds=60))
    e = mon.estado(INICIO + timedelta(seconds=61), rutas)
    assert datetime.fromisoformat(e['termino']) == INICIO + timedelta(seconds=800)
    assert e['hechas'] == 40


def test_tanda_retomada_usa_n0(rutas):
    _vivo(rutas, estimado_s=None)
    l0 = PRIMERA.replace('0/2013', '300/2013')
    l1 = LINEA_46.replace('1355/2013 [07:42<08:16', '500/2013 [05:00<10:00')
    _log(rutas, [l0, l1])
    e = mon.estado(T0, rutas)
    esperado = T0 + timedelta(seconds=(2013 - 500) * 300 / (500 - 300) + mon.MARGEN_CIERRE_S)
    assert abs((datetime.fromisoformat(e['termino']) - esperado).total_seconds()) < 1


def test_sin_la_primera_linea_se_usa_el_restante_de_tqdm(rutas):
    _vivo(rutas, estimado_s=None)
    relleno = [PRIMERA.replace('TSLA', 'NVDA').replace('H045', 'H009')] * 1000              # sobre 64 KB de otro activo
    _log(rutas, [PRIMERA] + relleno + [LINEA_46])
    assert rutas.log.stat().st_size > mon.VENTANA_LOG
    e = mon.estado(T0, rutas)
    assert e['hechas'] == 1355
    assert datetime.fromisoformat(e['termino']) == T0 + timedelta(seconds=496 + mon.MARGEN_CIERRE_S)


def test_al_cien_por_ciento_esta_cerrando(rutas):
    _vivo(rutas)
    _log(rutas, [PRIMERA, LINEAS[-1]])
    e = mon.estado(T0 + timedelta(seconds=10), rutas)
    assert (e['fase'], e['progreso'], e['restante_s']) == ('cerrando', 1.0, 20)
    e = mon.estado(T0 + timedelta(minutes=9), rutas)
    assert e['estado'] == 'normal' and e['aviso'] == 'pasada la hora estimada' and e['restante_s'] == 0   # sin ámbar con el umbral de 5 minutos
    assert mon.estado(T0 + timedelta(minutes=11), rutas)['estado'] == 'sin_senal'                       # el umbral del cierre es de 10


def test_la_carpeta_renombrada_con_corrida_json_tambien_es_cierre(rutas):
    _vivo(rutas)
    _log(rutas, [PRIMERA, LINEA_46])
    carpeta = rutas.destino / 'TSLA' / 'H045'
    carpeta.mkdir(parents=True)
    corrida = carpeta / 'corrida.json'
    corrida.write_text('{}')
    ts = (T0 + timedelta(seconds=2)).timestamp()
    os.utime(corrida, (ts, ts))
    assert mon.estado(T0 + timedelta(seconds=4), rutas)['fase'] == 'cerrando'


def test_terminado_sin_datos_y_archivos_rotos(rutas):
    assert mon.estado(T0, rutas)['estado'] == 'sin_datos'
    rutas.destino.mkdir(parents=True)
    rutas.vivo.write_text('{no es json')
    e = mon.estado(T0, rutas)
    assert e['estado'] == 'sin_datos' and e['aviso'] == 'loop_vivo.json ilegible'
    _vivo(rutas, fase='terminado', terminado=T0.isoformat(), motivo='error sin resolver en TSLA H046')
    e = mon.estado(T0 + timedelta(hours=5), rutas)
    assert (e['estado'], e['fase'], e['motivo']) == ('detenido', 'terminado', 'error sin resolver en TSLA H046')
    _vivo(rutas)
    assert mon.estado(T0, rutas)['aviso'] == 'preparando datos'                         # sin log
    _log(rutas, [])
    assert mon.estado(T0, rutas)['aviso'] == 'preparando datos'                         # log vacío
    _log(rutas, ['algo que no es una barra de tqdm', 'otra línea rara'])
    assert mon.estado(T0, rutas)['aviso'] == 'formato de progreso no reconocido'


# ---------------------------------------------------------------------------------------------------------------------
# 4. anotar
# ---------------------------------------------------------------------------------------------------------------------

def test_anotar_cuenta_los_ciclos_y_conserva_lo_que_no_conoce(rutas):
    d = mon.anotar(rutas, T0, activo='TSLA', n_ciclos=2)
    assert (d['ciclo'], d['fase'], d['activo'], d['n_ciclos']) == (1, 'formulando', 'TSLA', 2)
    d = mon.anotar(rutas, T0 + timedelta(minutes=4), hipotesis='H045', estimado_s=800)
    assert (d['ciclo'], d['fase'], d['hipotesis'], d['estimado_s']) == (1, 'corriendo', 'H045', 800)
    assert d['inicio_fase'] == mon._iso(T0 + timedelta(minutes=4))
    texto = json.loads(rutas.vivo.read_text())
    texto['campo_futuro'] = {'a': 1}
    rutas.vivo.write_text(json.dumps(texto))
    d = mon.anotar(rutas, T0 + timedelta(minutes=15), fin_ciclo=True)
    assert d['fase'] == 'ciclo_listo' and d['campo_futuro'] == {'a': 1}
    d = mon.anotar(rutas, T0 + timedelta(minutes=16), activo='ETHUSD', proximo='GOOGL')
    assert (d['ciclo'], d['fase'], d['activo'], d['proximo']) == (2, 'formulando', 'ETHUSD', 'GOOGL')
    assert 'hipotesis' not in d and 'estimado_s' not in d
    assert not list(rutas.destino.glob('.*.tmp'))                                       # escritura atómica: sin temporales


def test_anotar_con_el_archivo_corrupto_parte_de_cero(rutas):
    rutas.destino.mkdir(parents=True)
    rutas.vivo.write_text('{roto')
    assert mon.anotar(rutas, T0, activo='NVDA')['ciclo'] == 1


def test_las_fallas_del_monitor_salen_con_codigo_cero(tmp_path, capsys):
    destino_roto = tmp_path / 'es_un_archivo'
    destino_roto.write_text('x')                                       # `destino` no puede ser una carpeta
    for orden in (['anotar', '--activo', 'TSLA'], ['anotar'], ['parar', '--espera-s', '0']):
        assert mon._main([*orden, '--destino', str(destino_roto)]) == 0
    assert 'falló' in capsys.readouterr().err


# ---------------------------------------------------------------------------------------------------------------------
# 5. Servidor
# ---------------------------------------------------------------------------------------------------------------------

def _get(puerto, ruta, host=None, espera=3):
    req = urllib.request.Request(f'http://127.0.0.1:{puerto}{ruta}')
    if host:
        req.add_header('Host', host)
    with urllib.request.urlopen(req, timeout=espera) as r:
        return r.status, r.headers, r.read()


@pytest.fixture
def servidor(rutas):
    rutas.pagina.mkdir(parents=True)
    (rutas.pagina / 'index.html').write_text('<h1>monitor</h1>')
    puerto = _puerto_libre()
    abiertas = []
    msg = mon.iniciar(rutas, puerto, n_ciclos=3, abrir=abiertas.append, espera_s=15)
    assert msg.startswith('monitor listo'), msg
    yield puerto, abiertas
    info = mon._leer_pid(rutas)
    if info and mon._es_monitor(info['pid']):
        os.kill(info['pid'], 15)


def test_el_servidor_responde_y_refleja_una_linea_nueva(rutas, servidor):
    puerto, abiertas = servidor
    assert abiertas == [f'http://127.0.0.1:{puerto}/']
    assert json.loads(_get(puerto, '/salud')[2])['app'] == 'x5v5_monitor'
    assert _get(puerto, '/')[2] == b'<h1>monitor</h1>'
    assert _get(puerto, '/')[1]['Cache-Control'] == 'no-store'
    e = json.loads(_get(puerto, '/estado')[2])
    assert (e['fase'], e['n_ciclos'], e['estado']) == ('iniciando', 3, 'normal')
    mon.anotar(rutas, mon._ahora(), activo='TSLA')
    t0 = time.time()
    e = json.loads(_get(puerto, '/estado')[2])
    assert e['fase'] == 'formulando' and e['activo'] == 'TSLA' and time.time() - t0 < 4
    with pytest.raises(urllib.error.HTTPError) as err:
        _get(puerto, '/estado', host='malo.example.com')
    assert err.value.code == 403


PAGINA_REAL = Path(__file__).parent.parent / 'X5' / 'v5' / 'monitor'


def test_cada_activo_del_anillo_tiene_su_logo():
    """El anillo de monitor.js y VALORES de config.py son el mismo conjunto, y cada activo tiene su `logos/{id}.svg` válido."""
    import re
    import xml.etree.ElementTree as ET
    js = (PAGINA_REAL / 'monitor.js').read_text(encoding='utf-8')
    bloque = js[js.index('const ANILLO = ['):js.index('];', js.index('const ANILLO = ['))]
    ids = re.findall(r"id: '(\w+)'", bloque)
    assert sorted(ids) == sorted(gc.VALORES), 'un activo nuevo entra en ANILLO y con su logo en logos/'
    for activo in ids:
        raiz = ET.fromstring((PAGINA_REAL / 'logos' / f'{activo}.svg').read_text(encoding='utf-8'))
        assert raiz.tag.endswith('svg') and raiz.get('viewBox'), activo


def test_el_servidor_entrega_el_logo_como_imagen(rutas, servidor):
    puerto, _ = servidor
    (rutas.pagina / 'logos').mkdir()
    (rutas.pagina / 'logos' / 'TSLA.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1"/>')
    estado, cabeceras, cuerpo = _get(puerto, '/logos/TSLA.svg')
    assert estado == 200 and cabeceras['Content-Type'].startswith('image/svg+xml') and b'<svg' in cuerpo


def test_iniciar_dos_veces_reutiliza_el_servidor(rutas, servidor):
    puerto, abiertas = servidor
    pid = mon._leer_pid(rutas)['pid']
    msg = mon.iniciar(rutas, puerto, abrir=abiertas.append)
    assert msg.startswith('monitor ya corriendo') and mon._leer_pid(rutas)['pid'] == pid
    assert len(abiertas) == 2


def test_parar_marca_terminado_y_deja_el_puerto_libre(rutas, servidor):
    puerto, _ = servidor
    pid = mon._leer_pid(rutas)['pid']
    msg = mon.parar(rutas, motivo='prueba', espera_s=0)
    assert msg == 'monitor detenido'
    assert not rutas.pid.exists() and not mon._es_monitor(pid) and mon._salud(puerto) is None
    vivo = json.loads(rutas.vivo.read_text())
    assert (vivo['fase'], vivo['motivo']) == ('terminado', 'prueba')
    assert 'no había' in mon.parar(rutas, espera_s=0)                                    # sin servidor no falla


def test_puerto_ocupado_avisa_y_no_deja_pid(rutas):
    rutas.pagina.mkdir(parents=True)
    with socket.socket() as ocupado:
        ocupado.bind(('127.0.0.1', 0))
        ocupado.listen()
        puerto = ocupado.getsockname()[1]
        abiertas = []
        msg = mon.iniciar(rutas, puerto, abrir=abiertas.append, espera_s=5)
    assert 'no pude levantarlo' in msg and abiertas == [] and not rutas.pid.exists()


def test_un_pid_ajeno_no_se_mata(rutas):
    ajeno = subprocess.Popen(['sleep', '30'])
    try:
        rutas.destino.mkdir(parents=True)
        rutas.pid.write_text(json.dumps({'pid': ajeno.pid, 'puerto': 1}))
        assert 'no lo toqué' in mon.parar(rutas, espera_s=0)
        assert ajeno.poll() is None and not rutas.pid.exists()
        rutas.pid.write_text(json.dumps({'pid': ajeno.pid, 'puerto': 1}))
        msg = mon.iniciar(rutas, _puerto_libre(), abrir=lambda u: None, espera_s=15)    # pid reutilizado: se descarta y se levanta uno nuevo
        assert msg.startswith('monitor listo') and ajeno.poll() is None
        assert mon.parar(rutas, espera_s=0) == 'monitor detenido'
    finally:
        ajeno.kill()
        ajeno.wait()


def test_el_servidor_se_apaga_solo_sin_cambios(rutas):
    rutas.pagina.mkdir(parents=True)
    puerto = _puerto_libre()
    p = subprocess.Popen([sys.executable, str(Path(mon.__file__)), 'servir', '--puerto', str(puerto), '--destino',
                          str(rutas.destino), '--pagina', str(rutas.pagina), '--apagado-s', '1'])
    try:
        assert p.wait(timeout=10) == 0
        assert not rutas.pid.exists() and mon._salud(puerto) is None
    finally:
        if p.poll() is None:
            p.kill()
            p.wait()


def test_proximo_con_activo_fijo_es_ese(rutas):
    mon._escribir(rutas.vivo, '{"fase": "iniciando", "activo_fijo": "TSLA"}')
    mon.anotar(rutas, T0, activo='TSLA')
    assert mon.anotar(rutas, T0, hipotesis='H001')['proximo'] == 'TSLA'
    assert mon.anotar(rutas, T0, fin_ciclo=True)['proximo'] == 'TSLA'
