"""
[X5V5-D3] Cierre de una iteración sin gastar tokens (scripts/X5V5_iteracion.py).

Con el entorno de la memoria (corridas inventadas): se reemplaza `correr` por una que deja una corrida lista y el panel por
uno que solo dice qué falta. Se mira que cada estado abierto se cierre con lo que le toca y nada más, que el análisis traiga
los números y no abra nada reservado, que un error técnico no deje un análisis anotado y que un corte se retome.

    conda run -n revenAI python -m pytest tests -q
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5V5_iteracion as it  # noqa: E402
import X5V5_hipotesis as hip  # noqa: E402
import X5V5_memoria as mem  # noqa: E402
import X5V5_panel as panel  # noqa: E402
from test_x5v5_memoria import entorno  # noqa: E402,F401


@pytest.fixture
def ciclo(entorno, monkeypatch):
    """`entorno` con `correr` y panel de mentira. `ciclo.metricas[id]` es lo que da la corrida de cada hipótesis."""
    class Ciclo:
        corridas = []
        pendiente = []
        metricas = {}

        def cerrar(self):
            return it.cerrar('BTCUSD', entorno.destino, entorno.hipotesis, procesos=1)

    c = Ciclo()
    c.corridas, c.pendiente, c.metricas, c.entorno = [], [], {}, entorno

    def correr(activo, id_, destino, carpeta, procesos):
        c.corridas.append(id_)
        entorno.correr(id_, **c.metricas.get(id_, {'puntaje': -2.0}))
        return destino

    monkeypatch.setattr(it.corr, 'correr', correr)
    monkeypatch.setattr(panel, 'armar', lambda origen, *a, **k: [])
    monkeypatch.setattr(panel, 'activos_conservados', lambda *a, **k: [])
    monkeypatch.setattr(panel, 'pendientes', lambda archivos, estado: list(c.pendiente))
    return c


def test_sin_nada_abierto_no_corre_nada_y_dice_que_toca_formular(ciclo):
    inf = ciclo.cerrar()
    assert inf.codigo == 0 and ciclo.corridas == []
    assert 'BTCUSD: nada abierto.' in inf.lineas and 'Sigue: formular H000' in inf.lineas


def test_una_hipotesis_formulada_se_corre_se_analiza_y_deja_resumen(ciclo):
    ciclo.metricas['H000'] = {'puntaje': -1.9, 'valor_final': 1090.95, 'peor_caida': 0.889}
    ciclo.entorno.escribir_hipotesis('H000')
    inf = ciclo.cerrar()
    assert inf.codigo == 0 and ciclo.corridas == ['H000']
    e = ciclo.entorno.memoria()['hipotesis']['H000']
    assert e['paso'] == 'analizada'
    assert 'Valor final 1.091 USD, peor caída 88,9 %' in e['analisis']['que_paso']
    assert 'Pasa a ser la mejor' in e['analisis']['aprendizaje']
    assert (ciclo.entorno.destino / 'BTCUSD' / 'resumen.md').exists()
    assert 'Sigue: formular H001' in inf.lineas and 'Avisos: ninguno.' in inf.lineas


def test_el_analisis_compara_con_h000_con_la_hipotesis_base_y_con_la_mejor_de_antes(ciclo):
    ciclo.entorno.iteracion_completa('H000', -1.9, valor_final=1000.0, peor_caida=0.9)
    ciclo.entorno.iteracion_completa('H001', -1.0, valor_final=2000.0, peor_caida=0.8)
    ciclo.metricas['H002'] = {'puntaje': -0.5, 'valor_final': 3000.0, 'peor_caida': 0.7}
    ciclo.entorno.escribir_hipotesis('H002')
    ciclo.cerrar()
    a = ciclo.entorno.memoria()['hipotesis']['H002']['analisis']
    assert 'Contra H000 (1.000 USD y caída de 90,0 %): +2.000 USD de valor final y 20,0 puntos menos de caída' in a['que_paso']
    assert 'Contra H001' in a['que_paso']   # la hipótesis con la que se compara en estas pruebas es H000; H001 entra como la mejor de antes
    assert 'Resultado por año (USD): 2022 -100, 2023 +250' in a['que_paso']
    assert 'Pasa a ser la mejor (puntaje -0,500, antes H001 con -1,000)' in a['aprendizaje']
    assert 'pendiente, va en el mecanismo de la hipótesis siguiente' in a['aprendizaje']


def test_una_hipotesis_peor_dice_que_no_supera_a_la_mejor(ciclo):
    ciclo.entorno.iteracion_completa('H000', -1.0, valor_final=2000.0, peor_caida=0.8)
    ciclo.metricas['H001'] = {'puntaje': -3.0, 'valor_final': 500.0, 'peor_caida': 0.95}
    ciclo.entorno.escribir_hipotesis('H001')
    ciclo.cerrar()
    a = ciclo.entorno.memoria()['hipotesis']['H001']['analisis']
    assert 'No supera a la mejor (H000, puntaje -1,000) ni entra a la frontera.' in a['aprendizaje']


def test_un_error_tecnico_no_anota_analisis_y_termina_con_codigo_1(ciclo, monkeypatch):
    def falla(*a, **k):
        raise RuntimeError('se cayó el disco')
    monkeypatch.setattr(it.corr, 'correr', falla)
    ciclo.entorno.escribir_hipotesis('H000')
    inf = ciclo.cerrar()
    assert inf.codigo == 1 and any('error técnico (RuntimeError: se cayó el disco)' in l for l in inf.lineas)
    assert ciclo.entorno.memoria()['hipotesis']['H000']['paso'] == 'formulada'


def test_una_hipotesis_que_no_pasa_la_revision_termina_con_codigo_1_y_dice_los_problemas(ciclo, monkeypatch):
    def invalida(*a, **k):
        raise hip.HipotesisInvalida(['falta el mecanismo'])
    monkeypatch.setattr(it.corr, 'correr', invalida)
    ciclo.entorno.escribir_hipotesis('H000')
    inf = ciclo.cerrar()
    assert inf.codigo == 1 and '  - falta el mecanismo' in inf.lineas


def test_una_corrida_sin_analizar_solo_se_analiza_sin_repetirla(ciclo):
    ciclo.entorno.escribir_hipotesis('H000')
    mem.registrar_formulada('BTCUSD', 'H000', ciclo.entorno.destino, ciclo.entorno.hipotesis)
    ciclo.entorno.correr('H000', -2.0)   # la corrida terminó y el proceso murió antes de analizarla
    mem.registrar_corrida('BTCUSD', 'H000', ciclo.entorno.destino)
    inf = ciclo.cerrar()
    assert inf.codigo == 0 and ciclo.corridas == []
    assert ciclo.entorno.memoria()['hipotesis']['H000']['paso'] == 'analizada'


def test_el_panel_pendiente_va_con_los_archivos_y_un_panel_roto_no_frena_el_cierre(ciclo, monkeypatch):
    ciclo.pendiente = ['datos/meta.json']
    ciclo.entorno.escribir_hipotesis('H000')
    inf = ciclo.cerrar()
    assert any('falta publicar 1 archivo(s)' in l for l in inf.lineas)
    assert any('"as": "datos/meta.json"' in l for l in inf.lineas)

    def roto(*a, **k):
        raise OSError('sin espacio')
    monkeypatch.setattr(panel, 'armar', roto)
    inf = ciclo.cerrar()
    assert inf.codigo == 0 and any('no se pudo armar (OSError: sin espacio)' in l for l in inf.lineas)


def test_un_salto_sale_en_los_avisos_del_informe(ciclo):
    ciclo.entorno.iteracion_completa('H000', -2.0, valor_final=1000.0, peor_caida=0.9)
    it.rs.armar('BTCUSD', ciclo.entorno.destino, 'formular H001')   # el primer uso del resumen: parte de aquí
    ciclo.metricas['H001'] = {'puntaje': -0.5, 'valor_final': 2000.0, 'peor_caida': 0.7}
    ciclo.entorno.escribir_hipotesis('H001')
    inf = ciclo.cerrar()
    assert any(l.startswith('AVISO [salto]: Salto en BTCUSD: H001') for l in inf.lineas)


def test_la_memoria_corrupta_termina_con_error_sin_tocarla(entorno, capsys):
    mem.ruta_de('BTCUSD', entorno.destino).write_text('{no es json', encoding='utf-8')
    assert it.main(['--activo', 'BTCUSD', '--destino', str(entorno.destino), '--hipotesis', str(entorno.hipotesis)]) == 1
    assert mem.ruta_de('BTCUSD', entorno.destino).read_text(encoding='utf-8') == '{no es json'


# ─── Commit local al mandar un aviso ─────────────────────────────────────────────────────────────

def _git(repo, *args):
    import subprocess
    return subprocess.run(['git', '-C', str(repo), *args], capture_output=True, text=True, check=True).stdout


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / 'repo'
    carpeta = r / 'X5' / 'v5' / 'hipotesis' / 'BTCUSD'
    carpeta.mkdir(parents=True)
    _git(r, 'init', '-q')
    for k, v in (('user.email', 'prueba@example.com'), ('user.name', 'Prueba'), ('commit.gpgsign', 'false')):
        _git(r, 'config', k, v)
    (r / 'otro.txt').write_text('base', encoding='utf-8')
    _git(r, 'add', 'otro.txt')
    _git(r, 'commit', '-q', '-m', 'base')
    return r, carpeta


def test_guardar_en_git_hace_un_commit_local_solo_con_las_hipotesis(repo):
    r, carpeta = repo
    (carpeta / 'H003.py').write_text('HIPOTESIS = {}\n', encoding='utf-8')
    (carpeta / 'sellos.json').write_text('{}\n', encoding='utf-8')
    (r / 'otro.txt').write_text('cambió y ya estaba en el índice', encoding='utf-8')
    _git(r, 'add', 'otro.txt')   # algo ajeno en el índice: no debe entrar al commit del loop
    msg = it.guardar_en_git('BTCUSD', carpeta.parent, r)
    assert msg == 'Git: commit local con H003 (sin push).'
    assert sorted(_git(r, 'show', '--name-only', '--format=', 'HEAD').split()) == ['X5/v5/hipotesis/BTCUSD/H003.py', 'X5/v5/hipotesis/BTCUSD/sellos.json']
    cuerpo = _git(r, 'log', '-1', '--format=%B')
    assert cuerpo.startswith('feat(x5-v5): hipótesis H003 de BTCUSD') and it.TRAILER in cuerpo
    assert 'otro.txt' in _git(r, 'diff', '--cached', '--name-only')   # lo ajeno sigue en el índice, sin commitear
    assert _git(r, 'remote').strip() == ''   # no hay a dónde hacer push y el código nunca lo intenta


def test_guardar_en_git_no_repite_el_commit_si_no_hay_nada_nuevo(repo):
    r, carpeta = repo
    (carpeta / 'H003.py').write_text('HIPOTESIS = {}\n', encoding='utf-8')
    it.guardar_en_git('BTCUSD', carpeta.parent, r)
    antes = _git(r, 'rev-parse', 'HEAD')
    assert it.guardar_en_git('BTCUSD', carpeta.parent, r) == 'Git: no hay hipótesis nuevas que guardar.'
    assert _git(r, 'rev-parse', 'HEAD') == antes


def test_guardar_en_git_cuenta_varias_hipotesis_en_un_solo_commit(repo):
    r, carpeta = repo
    for h in ('H003', 'H004', 'H005'):
        (carpeta / f'{h}.py').write_text('HIPOTESIS = {}\n', encoding='utf-8')
    assert it.guardar_en_git('BTCUSD', carpeta.parent, r) == 'Git: commit local con H003, H004, H005 (sin push).'
    assert _git(r, 'rev-list', '--count', 'HEAD').strip() == '2'


def test_guardar_en_git_fuera_de_un_repositorio_informa_y_no_falla(tmp_path):
    carpeta = tmp_path / 'sin_repo' / 'BTCUSD'
    carpeta.mkdir(parents=True)
    (carpeta / 'H000.py').write_text('x', encoding='utf-8')
    assert it.guardar_en_git('BTCUSD', carpeta.parent, tmp_path / 'sin_repo').startswith('No se pudo mirar git')


def test_main_guarda_en_git_solo_si_hay_aviso_y_no_con_sin_commit(ciclo, monkeypatch):
    llamadas = []
    monkeypatch.setattr(it, 'guardar_en_git', lambda activo, carpeta: llamadas.append(activo) or 'Git: listo.')
    monkeypatch.setattr(it.gc, 'CARPETA_X5_V5', ciclo.entorno.destino)
    args = ['--activo', 'BTCUSD', '--destino', str(ciclo.entorno.destino), '--hipotesis', str(ciclo.entorno.hipotesis)]
    ciclo.entorno.iteracion_completa('H000', -2.0, valor_final=1000.0, peor_caida=0.9)
    it.rs.armar('BTCUSD', ciclo.entorno.destino, 'formular H001')
    assert it.main(args) == 0 and llamadas == []   # sin aviso no se toca git
    ciclo.metricas['H001'] = {'puntaje': -0.5, 'valor_final': 2000.0, 'peor_caida': 0.7}
    ciclo.entorno.escribir_hipotesis('H001')
    assert it.main(args + ['--sin-commit']) == 0 and llamadas == []
    ciclo.entorno.iteracion_completa('H002', -0.1, valor_final=3000.0, peor_caida=0.6)
    assert it.main(args) == 0 and llamadas == ['BTCUSD']


def test_si_un_activo_muestra_lo_de_la_vuelta_anterior_el_cierre_no_dice_que_el_panel_esta_al_dia(ciclo, monkeypatch):
    ciclo.entorno.escribir_hipotesis('H000')
    monkeypatch.setattr(panel, 'activos_conservados', lambda *a, **k: ['ETHUSD'])
    inf = ciclo.cerrar()
    assert any('ETHUSD muestra lo de la vuelta anterior' in l and 'no está al día' in l for l in inf.lineas)
    assert any('(no se pudo armar su panel)' in l for l in inf.lineas)
    assert 'Panel: al día.' not in inf.lineas
    ciclo.pendiente = ['datos/meta.json']
    ciclo.entorno.iteracion_completa('H001', -2.0)
    inf = ciclo.cerrar()
    assert any('ETHUSD muestra lo de la vuelta anterior' in l for l in inf.lineas) and any('falta publicar' in l for l in inf.lineas)
