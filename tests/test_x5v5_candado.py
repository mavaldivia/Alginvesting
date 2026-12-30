import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))

import X5V5_candado as c  # noqa: E402

PY = '/opt/anaconda3/envs/revenAI/bin/python'


def _tabla(**extra):
    """Dos sesiones de Claude (100 y 200), cada una con un shell y la llamada al candado."""
    t = {1: (0, 'i1', '/sbin/launchd'),
         100: (1, 'a', 'claude'), 101: (100, 'b', '/bin/zsh -c x'), 102: (101, 'c', f'{PY} scripts/X5V5_candado.py tomar'),
         200: (1, 'd', 'claude'), 201: (200, 'e', '/bin/zsh -c x'), 202: (201, 'f', f'{PY} scripts/X5V5_candado.py tomar')}
    t.update({int(k[1:]): v for k, v in extra.items()})
    return t


def test_la_segunda_sesion_se_detiene_con_el_motivo(tmp_path):
    ok, _ = c.tomar('ejecutar_loops', 'ANT', tmp_path, _tabla(), 102)
    assert ok
    ok, motivo = c.tomar('ejecutar_loops', 'TSLA', tmp_path, _tabla(), 202)
    assert not ok and 'ANT' in motivo and 'desde' in motivo


def test_la_misma_sesion_cambia_de_activo_y_conserva_el_inicio(tmp_path):
    c.tomar('ejecutar_loops', 'ANT', tmp_path, _tabla(), 102)
    inicio = c._leer(tmp_path / 'loop_candado.json')['inicio']
    ok, _ = c.tomar('x5v5-loop', 'TSLA', tmp_path, _tabla(), 102)
    d = c._leer(tmp_path / 'loop_candado.json')
    assert ok and (d['activo'], d['inicio'], d['skill']) == ('TSLA', inicio, 'ejecutar_loops')


def test_candado_viejo_de_una_sesion_cortada(tmp_path):
    c.tomar('ejecutar_loops', 'ANT', tmp_path, _tabla(), 102)
    sin_primera = {k: v for k, v in _tabla().items() if k not in (100, 101, 102)}
    ok, _ = c.tomar('ejecutar_loops', 'TSLA', tmp_path, sin_primera, 202)
    assert ok and c._leer(tmp_path / 'loop_candado.json')['pid'] == 200


def test_un_pid_reutilizado_no_frena(tmp_path):
    c.tomar('ejecutar_loops', 'ANT', tmp_path, _tabla(), 102)
    ok, _ = c.tomar('ejecutar_loops', 'TSLA', tmp_path, _tabla(p100=(1, 'otra hora', 'claude')), 202)
    assert ok


def test_backtesting_de_otra_sesion_frena_y_el_propio_no(tmp_path):
    t = _tabla(p103=(101, 'g', f'{PY} scripts/X5V5_iteracion.py --activo ETHUSD'))
    ok, motivo = c.tomar('ejecutar_loops', None, tmp_path, t, 202)
    assert not ok and 'ETHUSD' in motivo
    assert c.tomar('ejecutar_loops', None, tmp_path, t, 102)[0]


def test_el_shell_o_el_editor_que_nombran_el_script_no_cuentan(tmp_path):
    t = _tabla(p300=(1, 'g', 'vim scripts/X5V5_correr.py'), p301=(1, 'h', '/bin/zsh -c python scripts/X5V5_correr.py'))
    assert c.tomar('ejecutar_loops', None, tmp_path, t, 202)[0]


def test_solo_suelta_la_duena(tmp_path):
    c.tomar('ejecutar_loops', 'ANT', tmp_path, _tabla(), 102)
    assert not c.soltar(tmp_path, _tabla(), 202)[0]
    assert c.soltar(tmp_path, _tabla(), 102)[0]
    assert c.tomar('ejecutar_loops', 'TSLA', tmp_path, _tabla(), 202)[0]


def test_con_la_tabla_real_de_procesos():
    import os
    t = c.procesos()
    assert os.getpid() in t and c.sesion_de(t, os.getpid()) in t
