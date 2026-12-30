"""
`X0 --solo-datos` (`[X5V5-W1]`) con las descargas reemplazadas: en el Mac no hay MT5.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X0_data_supports as x0  # noqa: E402


@pytest.fixture
def x0_falso(monkeypatch, tmp_path):
    hechos = []
    for nombre in ('descargar_datos', 'descargar_datos_minuto', 'descargar_datos_ticks'):
        monkeypatch.setattr(x0, nombre, lambda valores, *a, _n=nombre, **k: hechos.append((_n, valores[0])))
    monkeypatch.setattr(x0, 'detectar_falta_historico_inicial', lambda *a: False)
    monkeypatch.setattr(x0, 'detectar_gap_bt_eth', lambda *a: None)
    monkeypatch.setattr(x0, '_registrar_horario', lambda v: hechos.append(('horario', v)))
    monkeypatch.setattr(x0, '_correr_x2', lambda: hechos.append(('x2', None)))
    monkeypatch.setattr(x0, 'CARPETA_DATA', tmp_path)

    def optimizador(*a, **k):
        raise AssertionError('el modo solo datos no busca soportes')

    for nombre in ('nuevo_optimizador_2', '_preparar_valor_N', '_bloque_valor_N', '_reset_x0_state'):
        monkeypatch.setattr(x0, nombre, optimizador)
    return hechos


def test_dos_vueltas_separadas_por_la_pausa(x0_falso):
    x0._solo_datos(vueltas=2, pausa_min=60, esperar=lambda s: x0_falso.append(('espera', s)))
    pasos = [p for p, _ in x0_falso]
    assert pasos.count('espera') == 1 and ('espera', 3600) in x0_falso
    corte = pasos.index('espera')
    for vuelta in (x0_falso[:corte], x0_falso[corte + 1:]):
        for paso in ('descargar_datos', 'descargar_datos_minuto', 'descargar_datos_ticks', 'horario'):
            assert [v for p, v in vuelta if p == paso] == x0.VALORES, paso
        assert vuelta[-1] == ('x2', None)


def test_ctrl_c_corta_durante_la_espera(x0_falso):
    def ctrl_c(segundos):
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        x0._solo_datos(pausa_min=60, esperar=ctrl_c)


def test_un_activo_que_falla_no_frena_a_los_demas(x0_falso, monkeypatch, tmp_path):
    monkeypatch.setattr(x0, 'CARPETA_LOGS', tmp_path)
    original = x0._actualizar_datos

    def falla_el_primero(valor, *a):
        if valor == x0.VALORES[0]:
            raise RuntimeError('MT5 caído')
        original(valor, *a)

    monkeypatch.setattr(x0, '_actualizar_datos', falla_el_primero)
    x0._solo_datos(vueltas=1)
    assert [v for p, v in x0_falso if p == 'descargar_datos'] == x0.VALORES[1:]
