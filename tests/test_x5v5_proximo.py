import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))

import X5V5_proximo as p  # noqa: E402


def _activo(tmp_path, nombre, n, mejor, dia):
    """`n` hipótesis; la última analizada es la n-1 (H000 cuenta) el día `dia`; `mejor` es la vigente."""
    h = tmp_path / 'hipotesis' / nombre
    h.mkdir(parents=True)
    for i in range(n):
        (h / f'H{i:03}.py').write_text('')
    (h / 'sellos.json').write_text('{}')
    d = tmp_path / 'datos' / nombre
    d.mkdir(parents=True)
    (d / 'memoria.json').write_text(json.dumps({
        'mejor': {'hipotesis': mejor},
        'hipotesis': {f'H{n - 1:03}': {'analisis': {'fecha': f'2026-12-{dia:02}T10:00:00+00:00'}}}}))


def _elegir(tmp_path):
    return p.elegir(p.leer(tmp_path / 'hipotesis', tmp_path / 'datos'))


def test_gana_el_de_menos_hipotesis(tmp_path):
    _activo(tmp_path, 'AAA', 5, 'H004', 1)
    _activo(tmp_path, 'BBB', 4, 'H000', 20)
    assert _elegir(tmp_path) == 'BBB'


def test_en_empate_gana_el_que_esta_subiendo(tmp_path):
    _activo(tmp_path, 'AAA', 4, 'H000', 1)
    _activo(tmp_path, 'BBB', 4, 'H003', 20)
    assert _elegir(tmp_path) == 'BBB'


def test_si_suben_dos_o_ninguno_gana_el_mas_antiguo(tmp_path):
    _activo(tmp_path, 'AAA', 4, 'H000', 9)
    _activo(tmp_path, 'BBB', 4, 'H000', 3)
    assert _elegir(tmp_path) == 'BBB'
    _activo(tmp_path, 'CCC', 4, 'H003', 20)
    _activo(tmp_path, 'DDD', 4, 'H003', 15)
    assert _elegir(tmp_path) == 'DDD'


def test_empate_total_es_alfabetico_y_repetible(tmp_path):
    _activo(tmp_path, 'BBB', 3, 'H002', 5)
    _activo(tmp_path, 'AAA', 3, 'H002', 5)
    assert [_elegir(tmp_path), _elegir(tmp_path)] == ['AAA', 'AAA']


def test_con_un_ciclo_corriendo_solo_se_predice_si_no_depende_de_el(tmp_path):
    _activo(tmp_path, 'AAA', 5, 'H000', 9)
    _activo(tmp_path, 'BBB', 4, 'H000', 3)
    rutas = (tmp_path / 'hipotesis', tmp_path / 'datos')
    assert p.proximo('AAA', *rutas) == 'BBB'
    assert p.proximo('BBB', *rutas) is None
