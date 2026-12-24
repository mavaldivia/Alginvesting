"""
[X5V5-B5] Hipótesis con variantes (scripts/X5V5_correr.py): se corren todas las combinaciones, la hipótesis queda con la de
mayor puntaje, el paralelo da lo mismo que el serie, una corrida cortada retoma y todo se mide de principio a fin.

    conda run -n revenAI python -m pytest tests -q
"""

import json
import multiprocessing
import sys
from dataclasses import replace
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5V5_activos as activos  # noqa: E402
import X5V5_correr as c  # noqa: E402
import X5V5_metricas as met  # noqa: E402
from test_x5v5_correr import HUELLA, declaracion, velas  # noqa: E402
from test_x5v5_hipotesis import escribir  # noqa: E402

POLITICA_P = '''
import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles)
'''


def decl_con(**opciones) -> dict:
    d = declaracion()
    for k, ops in opciones.items():
        d['reglas'][k].update(opciones=list(ops), inicial=ops[0], rango=(min(ops), max(ops)))
    return d


@pytest.fixture
def hipotesis(tmp_path):
    carpeta = tmp_path / 'hipotesis'
    (carpeta / 'BTCUSD').mkdir(parents=True)
    escribir(carpeta, declaracion=decl_con(a=(3.0, 4.0), perdida_max=(200.0, 250.0, 300.0)), politica=POLITICA_P)
    return carpeta


def correr(hipotesis, destino, datos=None, procesos=1, version='prueba'):
    datos = (velas(), None, None) if datos is None else datos
    return c.correr('BTCUSD', 'H000', destino, hipotesis, datos=datos, huella=HUELLA, version=version, procesos=procesos)


def test_corre_las_6_combinaciones_y_queda_con_la_de_mayor_puntaje(hipotesis, tmp_path):
    final = correr(hipotesis, tmp_path / 'salida')
    filas = pd.read_parquet(final / 'corridas.parquet')
    assert len(filas) == 6 and filas['combinacion'].nunique() == 6
    analisis = json.loads((final / 'analisis.json').read_text())
    mejor = filas.loc[filas['puntaje'].idxmax()]
    assert analisis['ganadora']['puntaje_promedio'] == pytest.approx(mejor['puntaje'])
    assert analisis['ganadora']['opciones']['a'] == mejor['a']
    # La corrida guardada es la de la ganadora y su puntaje es el de la hipótesis.
    assert met.de_corrida(final)['puntaje'] == pytest.approx(mejor['puntaje'])
    assert {p.name for p in final.iterdir()} >= {'corridas.parquet', 'analisis.json', 'corrida.json', 'curva.parquet'}
    assert not (final / 'runs').exists() and not (final / 'plan.json').exists()
    efecto = {f['opcion']: f['puntaje_promedio'] for f in analisis['efecto_por_decision']['a']}
    assert efecto[3.0] == pytest.approx(filas.loc[filas['a'] == 3.0, 'puntaje'].mean())
    assert analisis['confiabilidad'] is None, 'sin azar cada combinación corre una vez: no hay desvío'


@pytest.mark.skipif('fork' not in multiprocessing.get_all_start_methods(), reason='la pool usa fork')
def test_en_paralelo_da_lo_mismo_que_en_serie(hipotesis, tmp_path):
    uno = pd.read_parquet(correr(hipotesis, tmp_path / 'uno', procesos=1) / 'corridas.parquet')
    dos = pd.read_parquet(correr(hipotesis, tmp_path / 'dos', procesos=2) / 'corridas.parquet')
    pd.testing.assert_frame_equal(uno, dos)


def test_con_azar_cada_combinacion_corre_todas_las_semillas_y_se_promedian(hipotesis, tmp_path):
    d = decl_con(a=(3.0, 4.0), perdida_max=(200.0, 250.0, 300.0))        # 6 combinaciones
    d['reglas']['d'].update(azar=True, semilla=5, semillas=2)
    escribir(hipotesis, declaracion=d, politica=POLITICA_P.replace('oa=e.niveles_oa', "modo='azar', semilla=p.semilla, oa=e.niveles_oa"))
    final = correr(hipotesis, tmp_path / 'salida')
    filas = pd.read_parquet(final / 'corridas.parquet')
    assert len(filas) == 12 and set(filas['semilla']) == {5, 6}
    analisis = json.loads((final / 'analisis.json').read_text())
    f = activos.ficha_de('BTCUSD')
    por_comb = filas.groupby('combinacion').apply(lambda g: met.objetivos(
        g['valor_final'], g['peor_caida'], 3000.0, f.peso_valor, f.peso_caida, f.peso_error)['puntaje'])
    assert analisis['ganadora']['puntaje'] == pytest.approx(por_comb.max())
    assert analisis['ganadora']['combinacion'] == por_comb.idxmax()
    assert met.de_corrida(final)['puntaje'] == pytest.approx(por_comb.max())
    assert analisis['semilla'] is not None


def test_tras_un_cambio_de_pesos_realinear_rehace_la_corrida_guardada_de_la_nueva_ganadora(hipotesis, tmp_path, monkeypatch):
    d = decl_con(a=(3.0, 4.0), perdida_max=(200.0, 250.0, 300.0))
    d['reglas']['d'].update(azar=True, semilla=5, semillas=2)
    escribir(hipotesis, declaracion=d, politica=POLITICA_P.replace('oa=e.niveles_oa', "modo='azar', semilla=p.semilla, oa=e.niveles_oa"))
    final = correr(hipotesis, tmp_path / 'salida')
    antes = json.loads((final / 'corrida.json').read_text())['variantes']
    filas = pd.read_parquet(final / 'corridas.parquet')
    peor = filas.groupby('combinacion')['valor_final'].mean().idxmin()
    # Con el valor final pesando al revés, gana la combinación que peor terminaba.
    monkeypatch.setitem(activos.FICHAS, 'BTCUSD', replace(activos.FICHAS['BTCUSD'], peso_valor=-100.0, peso_caida=0.0, peso_error=0.0))
    assert c.realinear('BTCUSD', 'H000', tmp_path / 'salida', hipotesis, datos=(velas(), None, None), huella={}, version='v')
    man = json.loads((final / 'corrida.json').read_text())
    assert man['variantes']['combinacion_ganadora'] == peor != antes['combinacion_ganadora']
    assert man['realineada']['combinacion_anterior'] == antes['combinacion_ganadora']
    fila = filas[(filas['combinacion'] == peor) & (filas['semilla'] == man['variantes']['semilla_guardada'])].iloc[0]
    assert pd.read_parquet(final / 'curva.parquet')['valor'].iloc[-1] == pytest.approx(fila['valor_final'])
    assert not list(final.parent.glob('.H000.*'))
    assert not c.realinear('BTCUSD', 'H000', tmp_path / 'salida', hipotesis, datos=(velas(), None, None), huella={}, version='v')


def test_con_semillas_el_analisis_trae_la_confiabilidad_de_la_ganadora_y_su_separacion_de_la_segunda(hipotesis, tmp_path):
    d = decl_con(a=(3.0, 4.0))
    d['reglas']['d'].update(azar=True, semilla=5, semillas=4)
    escribir(hipotesis, declaracion=d, politica=POLITICA_P.replace('oa=e.niveles_oa', "modo='azar', semilla=p.semilla, oa=e.niveles_oa"))
    final = correr(hipotesis, tmp_path / 'salida')
    filas = pd.read_parquet(final / 'corridas.parquet')
    analisis = json.loads((final / 'analisis.json').read_text())
    k = analisis['confiabilidad']
    g = k['ganadora']
    de_g = filas[filas['combinacion'] == analisis['ganadora']['combinacion']]
    assert k['tol'] == activos.ficha_de('BTCUSD').tol_confiabilidad and k['opciones'] == analisis['ganadora']['opciones']
    assert g['n'] == 4 and g['promedio'] == pytest.approx(de_g['puntaje'].mean()) and g['desvio'] == pytest.approx(de_g['puntaje'].std(ddof=1))
    assert g['ee'] == pytest.approx(g['desvio'] / 2) and g['valor_final']['promedio'] == pytest.approx(de_g['valor_final'].mean())
    assert g['peor_caida']['desvio'] == pytest.approx(de_g['peor_caida'].std(ddof=1))
    s = k['segunda']
    de_s = filas[filas['combinacion'] == s['combinacion']]
    assert s['combinacion'] != analisis['ganadora']['combinacion'] and s['promedio'] == pytest.approx(de_s['puntaje'].mean())
    assert s['separacion'] == pytest.approx((g['promedio'] - s['promedio']) / (g['ee'] ** 2 + s['ee'] ** 2) ** 0.5)
    assert analisis['ganadora']['puntaje_desvio'] == pytest.approx(g['desvio'])


def test_reanalizar_rehace_el_analisis_desde_lo_guardado_y_deja_la_huella_al_dia(hipotesis, tmp_path):
    d = decl_con(a=(3.0,))
    d['reglas']['d'].update(azar=True, semilla=5, semillas=3)
    escribir(hipotesis, declaracion=d, politica=POLITICA_P.replace('oa=e.niveles_oa', "modo='azar', semilla=p.semilla, oa=e.niveles_oa"))
    destino = tmp_path / 'salida'
    final = correr(hipotesis, destino)
    completo = json.loads((final / 'analisis.json').read_text())
    # Una corrida de antes del KPI: su analisis.json no traía `confiabilidad`.
    (final / 'analisis.json').write_text(json.dumps({k: v for k, v in completo.items() if k != 'confiabilidad'}))
    rehecho = c.reanalizar('BTCUSD', 'H000', destino)
    assert rehecho == json.loads(json.dumps(completo)) and json.loads((final / 'analisis.json').read_text()) == rehecho
    manifiesto = json.loads((final / 'corrida.json').read_text())
    assert manifiesto['archivos']['analisis.json'] == c._huella_archivo(final / 'analisis.json')
    assert manifiesto['archivos']['curva.parquet'] == c._huella_archivo(final / 'curva.parquet')


def test_una_corrida_cortada_retoma_sin_repetir_lo_hecho(hipotesis, tmp_path, monkeypatch):
    destino = tmp_path / 'salida'
    original, llamadas = c._una, []

    def corta(i):
        if len(llamadas) == 3:
            raise KeyboardInterrupt
        llamadas.append(i)
        original(i)

    monkeypatch.setattr(c, '_una', corta)
    with pytest.raises(KeyboardInterrupt):
        correr(hipotesis, destino)
    assert not (destino / 'BTCUSD' / 'H000').exists()
    assert len(list((destino / 'BTCUSD' / '.H000.corriendo' / 'runs').glob('*.json'))) == 3

    retomadas = []
    monkeypatch.setattr(c, '_una', lambda i: (retomadas.append(i), original(i)))
    final = correr(hipotesis, destino)
    assert len(retomadas) == 3
    limpia = correr(hipotesis, tmp_path / 'limpia')
    pd.testing.assert_frame_equal(pd.read_parquet(final / 'corridas.parquet'), pd.read_parquet(limpia / 'corridas.parquet'))


def test_si_cambia_el_codigo_no_se_retoma(hipotesis, tmp_path, monkeypatch):
    destino = tmp_path / 'salida'
    original, llamadas = c._una, []

    def corta(i):
        if len(llamadas) == 2:
            raise KeyboardInterrupt
        llamadas.append(i)
        original(i)

    monkeypatch.setattr(c, '_una', corta)
    with pytest.raises(KeyboardInterrupt):
        correr(hipotesis, destino)
    rehechas = []
    monkeypatch.setattr(c, '_una', lambda i: (rehechas.append(i), original(i)))
    correr(hipotesis, destino, version='otra')
    assert len(rehechas) == 6


def test_las_corridas_miran_todas_las_velas_hasta_la_ultima(hipotesis, tmp_path):
    """Sin tramo apartado (`[X5V5-R1]`): lo que pasa en las últimas velas entra a las corridas y al análisis."""
    base = velas()
    futuro = base.copy()
    futuro.loc[futuro.index >= pd.Timestamp('2026-06-19')] *= 1.3
    uno = correr(hipotesis, tmp_path / 'uno', datos=(base, None, None))
    dos = correr(hipotesis, tmp_path / 'dos', datos=(futuro, None, None))
    a, b = pd.read_parquet(uno / 'corridas.parquet'), pd.read_parquet(dos / 'corridas.parquet')
    assert not a['valor_final'].equals(b['valor_final'])
    assert not (uno / 'reservado').exists() and not (dos / 'reservado').exists()
