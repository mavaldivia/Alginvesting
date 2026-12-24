"""
[X5V5-G4] La brecha entre el aprendizaje y el tramo final (scripts/X5V5_brecha.py): `correr` deja en `reservado/` lo que
dio el tramo final de cada semilla y nada de eso entra a lo que lee el loop; la brecha calza con la corrida guardada.

    conda run -n revenAI python -m pytest tests -q
"""

import json
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5V5_activos as activos  # noqa: E402
import X5V5_brecha as b  # noqa: E402
import X5V5_correr as c  # noqa: E402
import X5V5_metricas as met  # noqa: E402
from test_x5v5_correr import HUELLA, POLITICA, declaracion, velas  # noqa: E402
from test_x5v5_hipotesis import escribir  # noqa: E402
from test_x5v5_variantes import POLITICA_P, decl_con  # noqa: E402

AZAR = POLITICA_P.replace('oa=e.niveles_oa', "modo='azar', semilla=p.semilla, oa=e.niveles_oa")


def hacer(tmp_path, nombre, declaracion_, politica):
    carpeta = tmp_path / nombre
    (carpeta / 'BTCUSD').mkdir(parents=True)
    escribir(carpeta, declaracion=declaracion_, politica=politica)
    return carpeta


def correr(carpeta, destino, id_='H000'):
    return c.correr('BTCUSD', id_, destino, carpeta, datos=(velas(), None, None), huella=HUELLA, version='prueba')


@pytest.fixture
def sin_azar(tmp_path):      # 6 combinaciones, una corrida cada una
    return hacer(tmp_path, 'sin_azar', decl_con(a=(3.0, 4.0), perdida_max=(200.0, 250.0, 300.0)), POLITICA_P)


@pytest.fixture
def con_semillas(tmp_path):  # 2 combinaciones, 3 semillas cada una
    d = decl_con(a=(3.0, 4.0))
    d['reglas']['d'].update(azar=True, semilla=5, semillas=3)
    return hacer(tmp_path, 'con_semillas', d, AZAR)


@pytest.fixture
def unica(tmp_path):         # una sola corrida, sin variantes
    return hacer(tmp_path, 'unica', declaracion(), POLITICA)


def tramo_de_la_guardada(final: Path) -> dict:
    """El tramo final calculado de lo que quedó guardado: la curva del aprendizaje y la del reservado."""
    base = float(pd.read_parquet(final / 'curva.parquet')['valor'].iloc[-1])
    return met.tramo_final(base, pd.read_parquet(final / 'reservado' / 'curva.parquet')[['ts', 'valor']])


# ─── tramo_final ─────────────────────────────────────────────────────────────────────────────────

def curva_de(valores):
    return pd.DataFrame({'ts': pd.date_range('2026-06-19', periods=len(valores), freq='h'), 'valor': valores})


def test_tramo_final_parte_en_la_base_y_mide_la_peor_caida_desde_el_maximo():
    t = met.tramo_final(100.0, curva_de([100.0, 120.0, 90.0, 110.0]))
    assert t == {'base': 100.0, 'valor_final': 110.0, 'peor_caida': pytest.approx(0.25), 'quemada': False}


def test_tramo_final_con_el_maximo_partiendo_en_la_base():
    # Baja de entrada: el máximo es la base (100), no el primer valor del tramo.
    assert met.tramo_final(100.0, curva_de([80.0, 90.0]))['peor_caida'] == pytest.approx(0.2)


def test_tramo_final_de_una_cuenta_quemada_antes_del_corte_queda_en_cero_y_caida_total():
    assert met.tramo_final(0.0, curva_de([])) == {'base': 0.0, 'valor_final': 0.0, 'peor_caida': 1.0, 'quemada': True}
    assert met.tramo_final(-50.0, curva_de([0.0]))['base'] == 0.0


def test_tramo_final_marca_la_cuenta_quemada_dentro_del_tramo():
    assert met.tramo_final(100.0, curva_de([100.0, 40.0, 0.0]))['quemada'] is True


# ─── Lo que guarda `correr` ──────────────────────────────────────────────────────────────────────

def test_con_variantes_reservado_trae_una_fila_por_corrida(con_semillas, tmp_path):
    final = correr(con_semillas, tmp_path / 'salida')
    t = pd.read_parquet(final / 'reservado' / 'corridas_reservado.parquet')
    filas = pd.read_parquet(final / 'corridas.parquet')
    assert len(t) == len(filas) == 6
    assert list(t['indice']) == list(filas['indice']) and list(t['combinacion']) == list(filas['combinacion'])
    assert set(t.columns) == {'indice', 'combinacion', 'semilla', 'base', 'valor_final', 'peor_caida', 'quemada'}
    assert (t['base'] > 0).all()


def test_el_tramo_final_no_entra_a_lo_que_lee_el_loop(con_semillas, tmp_path, capsys):
    final = correr(con_semillas, tmp_path / 'salida')
    assert set(pd.read_parquet(final / 'corridas.parquet').columns).isdisjoint({'base', 'reservado'})
    assert 'reservado' not in (final / 'analisis.json').read_text()
    manifiesto = json.loads((final / 'corrida.json').read_text())
    assert 'tramo_final' not in json.dumps(manifiesto['variantes']) and 'base' not in manifiesto['variantes']
    assert 'reservado/corridas_reservado.parquet' in manifiesto['archivos']      # sí queda con su huella
    assert '2026-06-30' not in capsys.readouterr().out


def test_la_fila_de_la_corrida_guardada_calza_con_el_tramo_que_quedo_guardado(con_semillas, tmp_path):
    final = correr(con_semillas, tmp_path / 'salida')
    guardada = json.loads((final / 'corrida.json').read_text())['variantes']
    t = pd.read_parquet(final / 'reservado' / 'corridas_reservado.parquet')
    fila = t[(t['combinacion'] == guardada['combinacion_ganadora']) & (t['semilla'] == guardada['semilla_guardada'])].iloc[0]
    esperado = tramo_de_la_guardada(final)
    assert fila['base'] == pytest.approx(esperado['base'])
    assert fila['valor_final'] == pytest.approx(esperado['valor_final'])
    assert fila['peor_caida'] == pytest.approx(esperado['peor_caida'])


def test_sin_variantes_no_hay_corridas_reservado(unica, tmp_path):
    final = correr(unica, tmp_path / 'salida')
    assert not (final / 'reservado' / 'corridas_reservado.parquet').exists()


# ─── La brecha ───────────────────────────────────────────────────────────────────────────────────

def test_con_semillas_el_tramo_final_es_el_de_las_semillas_de_la_combinacion_ganadora(con_semillas, tmp_path):
    final = correr(con_semillas, tmp_path / 'salida')
    f = b.de_hipotesis(final)
    assert f['fuente'] == 'semillas' and f['n_final'] == 3
    ganadora = json.loads((final / 'corrida.json').read_text())['variantes']['combinacion_ganadora']
    t = pd.read_parquet(final / 'reservado' / 'corridas_reservado.parquet')
    t = t[t['combinacion'] == ganadora]
    ficha = activos.ficha_de('BTCUSD')
    esperado = met.objetivos(t['valor_final'] / t['base'], t['peor_caida'], 1.0, ficha.peso_valor, ficha.peso_caida,
                             ficha.peso_error)
    assert f['puntaje_final'] == pytest.approx(esperado['puntaje'])
    assert f['f3_final'] == pytest.approx(esperado['f3']) and f['f3_final'] > 0
    assert f['puntaje_aprendizaje'] == pytest.approx(met.de_corrida(final)['puntaje'])
    assert f['brecha'] == pytest.approx(f['puntaje_aprendizaje'] - f['puntaje_final'])


def test_sin_azar_el_tramo_de_las_semillas_y_el_de_la_guardada_dan_lo_mismo(sin_azar, tmp_path):
    final = correr(sin_azar, tmp_path / 'salida')
    con_semillas = b.de_hipotesis(final)
    (final / 'reservado' / 'corridas_reservado.parquet').unlink()     # como una corrida anterior a G4
    de_la_guardada = b.de_hipotesis(final)
    assert (con_semillas['fuente'], de_la_guardada['fuente']) == ('semillas', 'guardada')
    assert de_la_guardada['n_final'] == 1
    for clave in ('puntaje_aprendizaje', 'puntaje_final', 'f1_final', 'f2_final', 'brecha'):
        assert con_semillas[clave] == pytest.approx(de_la_guardada[clave]), clave


def test_una_hipotesis_sin_variantes_usa_la_corrida_guardada(unica, tmp_path):
    final = correr(unica, tmp_path / 'salida')
    f = b.de_hipotesis(final)
    esperado = tramo_de_la_guardada(final)
    assert f['fuente'] == 'guardada' and f['n_final'] == 1 and f['f3_final'] == 0.0
    assert f['f1_final'] == pytest.approx(esperado['valor_final'] / esperado['base'])
    assert f['f2_final'] == pytest.approx(esperado['peor_caida'])


def test_una_corrida_sin_tramo_final_guardado_se_salta(unica, tmp_path):
    final = correr(unica, tmp_path / 'salida')
    (final / 'reservado' / 'curva.parquet').unlink()
    assert b.de_hipotesis(final) is None


def test_una_cuenta_quemada_antes_del_corte_puntua_como_cuenta_perdida(unica, tmp_path, monkeypatch):
    class Quema(c.Grabador):
        def _anotar_cuenta(self, ts, cierre):
            super()._anotar_cuenta(ts, cierre)
            if len(self.curva) == 100 and self.ts_quemado is None:
                self.ts_quemado = ts
    monkeypatch.setattr(c, 'Grabador', Quema)
    f = b.de_hipotesis(correr(unica, tmp_path / 'salida'))
    ficha = activos.ficha_de('BTCUSD')
    assert f['quemadas_final'] == 1 and f['f2_final'] == 1.0
    assert f['puntaje_final'] == pytest.approx(ficha.peso_valor * met.PISO_VALOR - ficha.peso_caida)


# ─── Resumen, archivo y línea de comandos ────────────────────────────────────────────────────────

def fila(h, aprendizaje, final):
    return {'hipotesis': h, 'puntaje_aprendizaje': aprendizaje, 'puntaje_final': final, 'brecha': aprendizaje - final}


def test_el_resumen_dice_si_el_orden_se_sostiene_y_donde_cae_la_mejor():
    igual = b.resumen([fila('H1', 3.0, 0.3), fila('H2', 2.0, 0.2), fila('H3', 1.0, 0.1)])
    assert igual['spearman'] == pytest.approx(1.0) and igual['puesto_final_de_la_mejor'] == 1
    al_reves = b.resumen([fila('H1', 3.0, 0.1), fila('H2', 2.0, 0.2), fila('H3', 1.0, 0.3)])
    assert al_reves['spearman'] == pytest.approx(-1.0)
    assert (al_reves['mejor_aprendizaje'], al_reves['puesto_final_de_la_mejor'], al_reves['mejor_final']) == ('H1', 3, 'H3')
    assert al_reves['brecha_promedio'] == pytest.approx(((3 - 0.1) + (2 - 0.2) + (1 - 0.3)) / 3)


def test_con_menos_de_tres_hipotesis_no_se_mide_el_orden():
    assert b.resumen([fila('H1', 3.0, 0.3), fila('H2', 2.0, 0.2)])['spearman'] is None


def test_armar_ordena_por_el_aprendizaje_y_filtra_por_hipotesis(sin_azar, tmp_path):
    salida = tmp_path / 'salida'
    correr(sin_azar, salida)
    d = decl_con(a=(3.0, 4.0), perdida_max=(200.0, 250.0, 300.0))
    escribir(sin_azar, id_='H001', declaracion={**d, 'id': 'H001', 'compara_con': 'H000'}, politica=POLITICA_P)
    correr(sin_azar, salida, 'H001')
    todas = b.armar('BTCUSD', salida)
    puntajes = [f['puntaje_aprendizaje'] for f in todas['filas']]
    assert puntajes == sorted(puntajes, reverse=True) and todas['resumen']['hipotesis'] == 2
    assert todas['reservado_desde'] == '2026-06-19'
    assert [f['hipotesis'] for f in b.armar('BTCUSD', salida, ['H001'])['filas']] == ['H001']
    with pytest.raises(FileNotFoundError):
        b.armar('BTCUSD', salida, ['H999'])


def test_la_linea_de_comandos_escribe_la_brecha_fuera_de_la_corrida_y_de_validacion(unica, tmp_path, capsys):
    salida = tmp_path / 'salida'
    correr(unica, salida)
    assert b.main(['--activo', 'BTCUSD', '--origen', str(salida)]) == 0
    ruta = salida / 'BTCUSD' / 'brecha' / 'brecha.json'
    assert json.loads(ruta.read_text())['filas'][0]['hipotesis'] == 'H000'
    assert 'H000' in capsys.readouterr().out
    assert not (salida / 'BTCUSD' / 'validacion').exists()
    assert met.corridas('BTCUSD', salida) == [salida / 'BTCUSD' / 'H000']     # `brecha/` no cuenta como una corrida


def test_la_linea_de_comandos_sin_corridas_sale_con_error(tmp_path, capsys):
    assert b.main(['--activo', 'BTCUSD', '--origen', str(tmp_path)]) == 1
    assert 'no hay corridas' in capsys.readouterr().err
