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


# ─── [X5V5-R5] Tope de tiempo: la tanda se corta y deja dicho lo que faltó ──────────────────────

AZAR = POLITICA_P.replace('oa=e.niveles_oa', "modo='azar', semilla=p.semilla, oa=e.niveles_oa")


class RelojFalso:
    """Un segundo por cada corrida que termina: así el tope se prueba sin esperar."""

    def __init__(self, monkeypatch):
        self.t = 0.0
        monkeypatch.setattr(c, '_reloj', lambda: self.t)
        original = c._una

        def con_tiempo(i):
            original(i)
            self.t += 1.0

        monkeypatch.setattr(c, '_una', con_tiempo)


def correr_con_tope(hipotesis, destino, tope_s, procesos=1):
    datos = (velas(), None, None)
    return c.correr('BTCUSD', 'H000', destino, hipotesis, datos=datos, huella=HUELLA, version='prueba', procesos=procesos,
                    tiempo_max_s=tope_s)


def test_el_orden_de_lanzamiento_baraja_las_combinaciones_y_deja_juntas_las_semillas_de_cada_una(hipotesis):
    d = decl_con(a=(3.0, 4.0), perdida_max=(200.0, 250.0, 300.0))
    d['reglas']['d'].update(azar=True, semilla=5, semillas=3)
    plan = c.hip.plan_de(d)
    orden = c._orden(plan, 'abcdef0123456789')
    assert sorted(orden) == list(range(len(plan))) and orden == c._orden(plan, 'abcdef0123456789')
    combinaciones = [plan[i].combinacion for i in orden]
    assert combinaciones != sorted(combinaciones), 'en el orden natural un corte dejaría sin correr las últimas combinaciones'
    for tramo in (combinaciones[i:i + 3] for i in range(0, len(combinaciones), 3)):
        assert len(set(tramo)) == 1
    assert orden != c._orden(plan, '0123456789abcdef'), 'cada hipótesis se baraja distinto'


def test_con_el_tope_cortado_no_se_lanzan_corridas_nuevas_y_se_analiza_lo_que_corrio(hipotesis, tmp_path, monkeypatch):
    RelojFalso(monkeypatch)
    final = correr_con_tope(hipotesis, tmp_path / 'salida', tope_s=2.5)    # se lanzan en t = 0, 1 y 2: tres de las seis
    filas = pd.read_parquet(final / 'corridas.parquet')
    assert len(filas) == 3 and filas['combinacion'].is_unique
    pend = json.loads((final / 'pendientes.json').read_text())
    assert (pend['programadas'], pend['hechas'], pend['faltan']) == (6, 3, 3)
    assert (pend['combinaciones'], pend['completas'], pend['a_medias'], pend['sin_correr']) == (6, 3, 0, 3)
    assert sorted(f['combinacion'] for f in pend['combinaciones_faltantes']) == sorted(set(range(6)) - set(filas['combinacion']))
    assert all(set(f['opciones']) == {'n', 'a', 'factor_b', 'perdida_max', 'delta_h', 'd'} and f['corridas_hechas'] == 0
               for f in pend['combinaciones_faltantes'])
    por_a = {o['opcion']: (o['programadas'], o['hechas']) for o in pend['por_decision']['a']}
    assert sum(h for _, h in por_a.values()) == 3 and all(p == 3 for p, _ in por_a.values())
    manifiesto = json.loads((final / 'corrida.json').read_text())
    assert manifiesto['variantes']['pendientes']['faltan'] == 3 and manifiesto['variantes']['pendientes']['archivo'] == 'pendientes.json'
    assert 'pendientes.json' in manifiesto['archivos']
    analisis = json.loads((final / 'analisis.json').read_text())
    assert analisis['corridas'] == 3 and met.de_corrida(final)['puntaje'] == pytest.approx(analisis['ganadora']['puntaje_guardada'])
    assert {p.name for p in final.iterdir()}.isdisjoint({'runs', 'plan.json', 'tiempo.json'})
    assert json.loads((final / 'ejecucion.json').read_text())['cortada_por_tiempo'] is True


def test_una_corrida_que_cabe_en_el_tope_no_deja_pendientes(hipotesis, tmp_path):
    final = correr_con_tope(hipotesis, tmp_path / 'salida', tope_s=3600.0)
    assert not (final / 'pendientes.json').exists()
    manifiesto = json.loads((final / 'corrida.json').read_text())
    assert 'pendientes' not in manifiesto['variantes'] and 'cortada_por_tiempo' not in json.loads((final / 'ejecucion.json').read_text())


def test_una_combinacion_con_semillas_a_medias_queda_fuera_del_analisis_y_en_los_pendientes(hipotesis, tmp_path, monkeypatch):
    d = decl_con(a=(3.0, 4.0), perdida_max=(200.0, 250.0, 300.0))
    d['reglas']['d'].update(azar=True, semilla=5, semillas=2)
    escribir(hipotesis, declaracion=d, politica=AZAR)
    RelojFalso(monkeypatch)
    final = correr_con_tope(hipotesis, tmp_path / 'salida', tope_s=2.5)    # tres corridas: una combinación entera y una a medias
    filas = pd.read_parquet(final / 'corridas.parquet')
    assert len(filas) == 2 and filas['combinacion'].nunique() == 1 and set(filas['semilla']) == {5, 6}
    pend = json.loads((final / 'pendientes.json').read_text())
    assert (pend['hechas'], pend['faltan'], pend['completas'], pend['a_medias'], pend['sin_correr']) == (3, 9, 1, 1, 4)
    a_medias = [f for f in pend['combinaciones_faltantes'] if f['corridas_hechas'] == 1]
    assert len(a_medias) == 1 and len(a_medias[0]['semillas_faltantes']) == 1 and a_medias[0]['semillas_faltantes'][0] in (5, 6)
    sin_correr = [f for f in pend['combinaciones_faltantes'] if f['corridas_hechas'] == 0]
    assert all(f['semillas_faltantes'] == [5, 6] for f in sin_correr)
    assert json.loads((final / 'analisis.json').read_text())['corridas'] == 2


def test_si_ninguna_combinacion_alcanza_a_correr_es_un_error_tecnico_y_no_deja_corrida(hipotesis, tmp_path):
    destino = tmp_path / 'salida'
    with pytest.raises(RuntimeError, match='ninguna combinación'):
        correr_con_tope(hipotesis, destino, tope_s=-1.0)
    assert not (destino / 'BTCUSD' / 'H000').exists() and list((destino / 'BTCUSD' / 'errores').glob('H000_*.json'))


def test_una_tanda_cortada_que_retoma_sigue_con_el_tiempo_que_ya_gasto(hipotesis, tmp_path, monkeypatch):
    destino = tmp_path / 'salida'
    reloj = RelojFalso(monkeypatch)
    con_tiempo, llamadas = c._una, []

    def corta(i):
        if len(llamadas) == 2:
            raise KeyboardInterrupt
        llamadas.append(i)
        con_tiempo(i)

    monkeypatch.setattr(c, '_una', corta)
    with pytest.raises(KeyboardInterrupt):
        correr_con_tope(hipotesis, destino, tope_s=3.5)
    assert json.loads((destino / 'BTCUSD' / '.H000.corriendo' / 'tiempo.json').read_text())['segundos'] <= 2.0
    # Dos corridas hechas y dos segundos gastados: con el tope en 3,5 caben dos más y no cuatro.
    reloj.t = 100.0
    monkeypatch.setattr(c, '_una', con_tiempo)
    final = correr_con_tope(hipotesis, destino, tope_s=3.5)
    assert len(pd.read_parquet(final / 'corridas.parquet')) == 4
    assert json.loads((final / 'pendientes.json').read_text())['faltan'] == 2


@pytest.mark.skipif('fork' not in multiprocessing.get_all_start_methods(), reason='la pool usa fork')
def test_en_paralelo_el_tope_tambien_corta_y_nunca_hay_mas_corridas_en_vuelo_que_procesos(hipotesis, tmp_path, monkeypatch):
    llamadas = iter(range(1000))
    monkeypatch.setattr(c, '_reloj', lambda: float(next(llamadas)) / 4)   # cada consulta del reloj adelanta un cuarto de segundo
    final = correr_con_tope(hipotesis, tmp_path / 'salida', tope_s=1.0, procesos=2)
    filas = pd.read_parquet(final / 'corridas.parquet')
    pend = json.loads((final / 'pendientes.json').read_text())
    assert 0 < len(filas) < 6 and pend['hechas'] == len(filas) and pend['faltan'] == 6 - len(filas)
    assert not (tmp_path / 'salida' / 'BTCUSD' / '.H000.corriendo').exists()


def test_el_analisis_automatico_y_la_memoria_dicen_que_la_hipotesis_se_corto(hipotesis, tmp_path, monkeypatch):
    import X5V5_iteracion as it
    import X5V5_memoria as mem
    destino = tmp_path / 'salida'
    RelojFalso(monkeypatch)
    correr_con_tope(hipotesis, destino, tope_s=2.5)
    m = mem.abrir('BTCUSD', destino)
    mem._poner_corrida(m, 'H000', destino / 'BTCUSD' / 'H000')
    que_paso, _ = it.analisis_automatico(m, 'H000', None, None)
    assert 'Cortada por el tope de tiempo: corrieron 3 de 6 backtestings (3 de 6 combinaciones completas)' in que_paso
    r = mem.Reanudacion('formular', 'H001', None, [])
    texto = mem.texto_estado(m, r)
    assert 'Cortadas por el tope de tiempo' in texto and 'H000: corrieron 3 de 6 backtestings' in texto and 'Faltaron 3' in texto
    m['hipotesis']['H000']['descartada'] = {'puesto': 9}
    assert 'Cortadas por el tope de tiempo' not in mem.texto_estado(m, r), 'una hipótesis fuera del mapa no se menciona'
