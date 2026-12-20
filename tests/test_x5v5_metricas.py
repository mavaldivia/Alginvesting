"""
[X5V5-B3] Métricas y criterio provisorio (scripts/X5V5_metricas.py); el puntaje (criterio v2) es de `[X5V5-D5]` adelantado.

Curvas inventadas con el resultado hecho a mano, el criterio v0 con hipótesis inventadas, y una corrida sintética de
verdad (la de las pruebas de `[X5V5-B2]`) para ver que las métricas calzan con lo guardado y que no se abre el reservado.

    conda run -n revenAI python -m pytest tests -q
"""

import math
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5V5_activos as activos  # noqa: E402
import X5V5_metricas as mt  # noqa: E402
from test_x5v5_correr import correr, hipotesis, leer, motor_de_referencia  # noqa: E402,F401

SPREAD, UNIDADES = 4.48, 0.01


def curva(valores, ts=None, n_oa=0, perdida_max=250.0) -> pd.DataFrame:
    valores = list(valores)
    ts = pd.date_range('2022-01-01', periods=len(valores), freq='D') if ts is None else pd.to_datetime(ts)
    return pd.DataFrame({'ts': ts, 'valor': valores, 'n_oa': n_oa, 'perdida_max': perdida_max})


def sin_eventos() -> pd.DataFrame:
    return pd.DataFrame({'ts': pd.to_datetime([]), 'evento': pd.Series([], dtype=str)})


def metricas(c, eventos=None, nivel=10, **kw) -> dict:
    return mt.calcular(c, sin_eventos() if eventos is None else eventos, nivel_riesgo=nivel,
                       spread_compra_usd=SPREAD, unidades_por_oa=UNIDADES, **kw)


def dia(n) -> pd.Timestamp:
    return pd.Timestamp('2022-01-01') + pd.Timedelta(days=n)


# ─── Valor final y peor caída ────────────────────────────────────────────────────────────────────

def test_una_cuenta_que_solo_sube_no_tiene_caida():
    m = metricas(curva([3000, 3100, 3300]))
    assert m['valor_final'] == 3300 and m['resultado'] == 300
    assert m['peor_caida'] == 0 and m['peor_caida_usd'] == 0 and m['caida_dias'] == 0 and m['recuperada']


def test_la_peor_caida_se_mide_desde_el_maximo_y_se_ve_si_se_recupero():
    # máximo 3.300 el día 1, mínimo 2.700 el día 3 (600 USD = 600/3300), de vuelta sobre 3.300 el día 5
    m = metricas(curva([3000, 3300, 3100, 2700, 3000, 3400]))
    assert m['peor_caida'] == pytest.approx(600 / 3300) and m['peor_caida_usd'] == 600
    assert (m['caida_pico'], m['caida_minimo'], m['caida_fin']) == (dia(1), dia(3), dia(5))
    assert m['caida_dias'] == 4 and m['recuperada']
    assert m['valor_final'] == 3400 and m['resultado'] == 400


def test_una_caida_sin_recuperar_dura_hasta_el_corte():
    m = metricas(curva([3000, 3300, 2700, 2900]))
    assert m['peor_caida'] == pytest.approx(600 / 3300)
    assert m['caida_fin'] is None and not m['recuperada']
    assert m['caida_dias'] == 2                       # del día 1 al corte, el día 3


def test_los_3000_iniciales_cuentan_como_el_primer_maximo():
    m = metricas(curva([2400, 2600, 2800]))
    assert m['peor_caida'] == pytest.approx(0.20) and m['peor_caida_usd'] == 600
    assert m['caida_pico'] == dia(0) and m['caida_minimo'] == dia(0) and not m['recuperada']
    assert m['caida_dias'] == 2


def test_la_peor_caida_es_la_mayor_en_porcentaje_no_la_primera():
    # primera racha: 3.000 a 2.700 (10 %); segunda: 4.000 a 3.000 (25 %), que se recupera en el día 7
    m = metricas(curva([3000, 2700, 3000, 4000, 3500, 3000, 3900, 4100]))
    assert m['peor_caida'] == pytest.approx(0.25)
    assert (m['caida_pico'], m['caida_minimo'], m['caida_fin']) == (dia(3), dia(5), dia(7))
    assert m['caida_dias'] == 4


def test_una_cuenta_quemada_cae_100_por_ciento():
    m = metricas(curva([3000, 1500, 0]), quemada=True)
    assert m['peor_caida'] == 1.0 and m['quemada'] and m['valor_final'] == 0
    assert metricas(curva([3000, 1500, 0]))['quemada'], 'valor 0 es quemada aunque no se avise'
    assert not metricas(curva([3000, 1500, 100]))['quemada']


# ─── Resultado por año ───────────────────────────────────────────────────────────────────────────

def test_el_resultado_por_anio_parte_de_los_3000_y_se_encadena():
    ts = ['2022-03-01', '2022-12-31', '2023-06-01', '2023-12-31', '2024-01-02']
    m = metricas(curva([3200, 3500, 3200, 4000, 3900], ts))
    assert m['por_anio'] == {2022: 500, 2023: 500, 2024: -100}
    assert sum(m['por_anio'].values()) == m['resultado']


# ─── Compras, OA, costo y riesgo ─────────────────────────────────────────────────────────────────

def test_compras_y_costo_de_spread():
    eventos = pd.DataFrame({'ts': pd.to_datetime(['2022-01-01 01:00', '2022-01-01 02:00', '2022-01-01 03:00',
                                                  '2022-01-01 04:00', '2022-01-01 05:00']),
                            'evento': ['compra', 'compra', 'cierre', 'compra', 'compra']})
    m = metricas(curva([3000, 3000]), eventos)
    assert m['compras'] == 4
    assert m['costo_spread_usd'] == pytest.approx(4 * 4.48 * 0.01)
    sin = metricas(curva([3000, 3000]))
    assert sin['compras'] == 0 and sin['costo_spread_usd'] == 0


def test_el_maximo_de_OA_es_el_de_la_curva_al_cierre_de_cada_hora():
    c = curva([3000, 3000, 3000, 3000])
    c['n_oa'] = [0, 4, 7, 2]
    assert metricas(c)['max_oa'] == 7


def test_en_juego_es_la_mayor_fraccion_de_la_cuenta_que_se_perderia_con_todas_las_OA_en_su_perdida_maxima():
    c = curva([3000, 2500, 3000])
    c['n_oa'] = [1, 3, 2]
    # hora 1: 3 OA × 250 / 2.500 = 0,30; las otras: 250/3.000 y 500/3.000
    assert metricas(c)['en_juego_max'] == pytest.approx(0.30)
    assert metricas(c, perdida_por_oa=2.0)['en_juego_max'] == pytest.approx(0.60)


@pytest.mark.parametrize('nivel, zona', [(0, 'verde'), (14, 'verde'), (15, 'amarilla'), (21, 'amarilla'),
                                         (22, 'roja'), (100, 'roja')])
def test_la_zona_sale_del_nivel_de_riesgo(nivel, zona):
    assert mt.zona(nivel) == zona
    assert metricas(curva([3000]), nivel=nivel)['zona'] == zona


# ─── Criterio ────────────────────────────────────────────────────────────────────────────────────

def hip(valor_final, peor_caida, quemada=False) -> dict:
    return {'valor_final': valor_final, 'peor_caida': peor_caida, 'quemada': quemada}


HIPOTESIS = {'H000': hip(3500, .30), 'H001': hip(3400, .10), 'H002': hip(3600, .50),
             'H003': hip(3300, .20), 'H004': hip(9000, 1.0, quemada=True)}


def test_criterio_v0_elige_el_mayor_valor_final_sin_quemar_y_muestra_la_frontera():
    ev = mt.evaluar(HIPOTESIS, 0)
    assert ev.version == 0 and ev.mejor == 'H002', 'H004 vale más pero se quemó'
    assert ev.frontera == ['H001', 'H000', 'H002'], 'H003 pierde contra H001 en las dos medidas'
    assert ev.quemadas == ['H004']


def test_la_mejor_siempre_esta_en_la_frontera_y_a_igual_valor_gana_la_de_menos_caida():
    ev = mt.evaluar({**HIPOTESIS, 'H005': hip(3600, .40)}, 0)
    assert ev.mejor == 'H005' and ev.mejor in ev.frontera and 'H002' not in ev.frontera


def test_si_todas_se_quemaron_no_hay_mejor():
    ev = mt.evaluar({'H000': hip(0, 1.0, True), 'H001': hip(-50, 1.0, True)}, 0)
    assert ev.mejor is None and ev.frontera == [] and ev.quemadas == ['H000', 'H001']


def test_cambiar_el_criterio_recalcula_lo_guardado_sin_repetir_corridas(monkeypatch):
    def menos_caida(tabla):
        vivas = tabla[~tabla['quemada']]
        return vivas['peor_caida'].idxmin(), []
    monkeypatch.setitem(mt.CRITERIOS, 9, menos_caida)
    assert mt.evaluar(HIPOTESIS, 0).mejor == 'H002'
    ev = mt.evaluar(HIPOTESIS, 9)
    assert ev.version == 9 and ev.mejor == 'H001'


def test_criterio_v1_es_biobjetivo():
    ev = mt.evaluar(HIPOTESIS, 1)
    assert ev.version == 1 and ev.mejor is None, 'no hay una sola mejor'
    assert ev.frontera == ['H001', 'H000', 'H002'] and ev.quemadas == ['H004']


def test_en_v1_una_caida_muy_mala_cuenta_aunque_la_cuenta_no_se_queme():
    # H002 termina en 3.600 pero pasó por una caída de 50 %: sigue en la frontera solo porque nadie más llega a ese valor
    ev = mt.evaluar({**HIPOTESIS, 'H005': hip(3700, .15)}, 1)
    assert ev.frontera == ['H001', 'H005'], 'H005 gana más con menos caída que H000 y H002'


def test_en_v1_una_hipotesis_peor_no_cambia_la_frontera_y_una_mejor_entra():
    base = mt.evaluar(HIPOTESIS, 1).frontera
    assert mt.evaluar({**HIPOTESIS, 'H005': hip(3300, .40)}, 1).frontera == base, 'peor en las dos medidas que H000'
    assert 'H005' in mt.evaluar({**HIPOTESIS, 'H005': hip(3550, .25)}, 1).frontera


def test_si_todas_se_quemaron_en_v1_tampoco_hay_frontera():
    ev = mt.evaluar({'H000': hip(0, 1.0, True)}, 1)
    assert ev.mejor is None and ev.frontera == [] and ev.quemadas == ['H000']


# ─── Puntaje (criterio v2) ───────────────────────────────────────────────────────────────────────

def hip2(valor_final, peor_caida, quemada=False, **pesos) -> dict:
    return {**hip(valor_final, peor_caida, quemada), 'puntaje': mt.puntaje(valor_final, peor_caida, **pesos)}


def test_el_puntaje_es_el_logaritmo_del_valor_sobre_el_capital_menos_la_caida():
    assert mt.puntaje(3000, 0.0) == 0.0, 'terminar donde partió, sin caída'
    assert mt.puntaje(6000, 0.5) == pytest.approx(math.log(2) - 0.5)
    assert mt.puntaje(6000, 0.0) == pytest.approx(-mt.puntaje(1500, 0.0)), 'duplicar y partir a la mitad pesan lo mismo'
    assert mt.puntaje(1090.95, 0.8892) == pytest.approx(-1.9007, abs=1e-3), 'H_0 de BTCUSD'


def test_los_pesos_multiplican_cada_termino():
    assert mt.puntaje(6000, 0.5, peso_valor=2.0, peso_caida=3.0) == pytest.approx(2 * math.log(2) - 1.5)


def test_una_cuenta_quemada_puntua_como_si_hubiera_terminado_con_el_1_por_ciento():
    assert mt.puntaje(0, 1.0) == pytest.approx(math.log(mt.PISO_VALOR) - 1.0)
    assert mt.puntaje(-50, 1.0) == mt.puntaje(0, 1.0)


def test_calcular_trae_el_puntaje_con_el_capital_de_la_cuenta():
    m = metricas(curva([3000, 3300, 2700, 3600]))
    assert m['puntaje'] == pytest.approx(math.log(3600 / 3000) - 600 / 3300)
    assert metricas(curva([1000, 1200]), capital=1000.0)['puntaje'] == pytest.approx(math.log(1.2))


def test_los_pesos_de_la_ficha_llegan_al_puntaje_de_la_corrida(hipotesis, tmp_path, monkeypatch):
    final = correr(hipotesis, tmp_path / 'salida')
    base = mt.de_corrida(final)
    assert base['puntaje'] == pytest.approx(mt.puntaje(base['valor_final'], base['peor_caida']))
    monkeypatch.setitem(activos.FICHAS, 'BTCUSD', replace(activos.FICHAS['BTCUSD'], peso_valor=2.0, peso_caida=3.0))
    otro = mt.de_corrida(final)
    assert otro['puntaje'] == pytest.approx(mt.puntaje(otro['valor_final'], otro['peor_caida'], peso_valor=2.0, peso_caida=3.0))
    assert otro['valor_final'] == base['valor_final'] and otro['peor_caida'] == base['peor_caida']


def test_criterio_v2_es_el_de_hoy_y_elige_la_de_mayor_puntaje_entre_las_no_quemadas():
    assert mt.VERSION_CRITERIO == 2
    h = {'H000': hip2(3500, .30), 'H001': hip2(3400, .10), 'H002': hip2(3600, .50), 'H003': hip2(3300, .20),
         'H004': hip2(9000, 1.0, quemada=True)}
    ev = mt.evaluar(h)
    assert ev.version == 2 and ev.mejor == 'H001', 'poco valor pero casi sin caída; H004 se quemó'
    assert ev.frontera == ['H001', 'H000', 'H002'] and ev.quemadas == ['H004']
    assert mt.evaluar(h, 1).mejor is None, 'el v1 sigue sin una sola mejor'


def test_en_v2_una_caida_muy_mala_pesa_aunque_el_valor_final_sea_mayor():
    # En la frontera del v1 las dos; con puntaje gana la de 3.400 y 10 % de caída contra la de 3.600 y 50 %.
    ev = mt.evaluar({'H000': hip2(3600, .50), 'H001': hip2(3400, .10)})
    assert ev.mejor == 'H001' and sorted(ev.frontera) == ['H000', 'H001']


def test_la_mejor_en_v2_siempre_esta_en_la_frontera_y_a_igual_puntaje_gana_la_mas_antigua():
    rng = np.random.default_rng(7)
    for _ in range(50):
        h = {f'H{i:03d}': hip2(float(rng.uniform(500, 9000)), float(rng.uniform(0, 0.95))) for i in range(12)}
        ev = mt.evaluar(h)
        assert ev.mejor in ev.frontera
    ev = mt.evaluar({'H001': hip2(3600, .20), 'H000': hip2(3600, .20)})
    assert ev.mejor == 'H000'


def test_si_todas_se_quemaron_en_v2_tampoco_hay_mejor():
    ev = mt.evaluar({'H000': hip2(0, 1.0, True)})
    assert ev.mejor is None and ev.frontera == [] and ev.quemadas == ['H000']


# ─── Con una corrida de verdad ───────────────────────────────────────────────────────────────────

def test_las_metricas_calzan_con_lo_guardado_y_con_el_simulador(hipotesis, tmp_path):
    final = correr(hipotesis, tmp_path / 'salida')
    m = mt.de_corrida(final)
    cv, ev = leer(final, 'curva'), leer(final, 'eventos')
    assert m['valor_final'] == cv['valor'].iloc[-1] and m['hasta'] == cv['ts'].iloc[-1]
    assert m['peor_caida'] == pytest.approx(cv['caida'].max())          # la columna `caida` de B2, calculada en el motor
    assert m['compras'] == (ev['evento'] == 'compra').sum() > 0
    assert m['nivel_riesgo'] == 10 and m['zona'] == 'verde'
    assert m['costo_spread_usd'] == pytest.approx(m['compras'] * 4.48 * 0.01)
    # la cuenta hecha a mano sobre las operaciones: 3.000 + lo cerrado + lo que flota al corte
    cerrado = ev.loc[ev['evento'] == 'cierre', 'ganancia_usd'].sum()
    assert m['valor_final'] == pytest.approx(3000 + cerrado + cv['flotante'].iloc[-1])
    assert sum(m['por_anio'].values()) == pytest.approx(m['resultado'])
    assert m['max_oa'] == cv['n_oa'].max() > 0


def test_el_maximo_de_OA_al_cierre_de_la_hora_nunca_pasa_al_del_simulador(hipotesis, tmp_path):
    final = correr(hipotesis, tmp_path / 'salida')
    _, res = motor_de_referencia()
    assert 0 < mt.de_corrida(final)['max_oa'] <= res['max_oa']


def test_no_se_abre_el_reservado(hipotesis, tmp_path, monkeypatch):
    final = correr(hipotesis, tmp_path / 'salida')
    abiertos = []
    original = pd.read_parquet
    monkeypatch.setattr(pd, 'read_parquet', lambda ruta, *a, **k: (abiertos.append(Path(ruta)), original(ruta, *a, **k))[1])
    mt.de_corrida(final)
    assert abiertos and all('reservado' not in p.parts for p in abiertos)


def test_el_historial_junta_las_corridas_completas_y_deja_fuera_lo_que_se_esta_armando(hipotesis, tmp_path):
    salida = tmp_path / 'salida'
    correr(hipotesis, salida)
    (salida / 'BTCUSD' / '.H001.corriendo').mkdir()
    (salida / 'BTCUSD' / 'errores').mkdir()
    h = mt.historial('BTCUSD', salida)
    assert list(h) == ['H000']
    assert mt.historial('ETHUSD', salida) == {}
    ev = mt.evaluar(h)
    assert ev.mejor == 'H000' and ev.frontera == ['H000'] and mt.evaluar(h, 0).mejor == 'H000'


def test_la_linea_de_comandos_muestra_la_tabla_y_la_frontera(hipotesis, tmp_path, capsys):
    salida = tmp_path / 'salida'
    correr(hipotesis, salida)
    assert mt.main(['--activo', 'BTCUSD', '--destino', str(salida)]) == 0
    texto = capsys.readouterr().out
    assert 'criterio v2' in texto and 'puntaje' in texto and 'H000' in texto and 'frontera' in texto and 'mejor' in texto
    assert mt.main(['--activo', 'BTCUSD', '--criterio', '0', '--destino', str(salida)]) == 0
    assert 'criterio v0' in capsys.readouterr().out
    assert mt.main(['--activo', 'ETHUSD', '--destino', str(salida)]) == 0
    assert 'no hay corridas' in capsys.readouterr().out
    assert mt.main(['--criterio', '7', '--destino', str(salida)]) == 1
