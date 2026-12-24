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


# ─── Puntaje (criterio v3) ───────────────────────────────────────────────────────────────────────

def hip2(valor_final, peor_caida, quemada=False, **pesos) -> dict:
    return {**hip(valor_final, peor_caida, quemada), 'puntaje': mt.puntaje(valor_final, peor_caida, **pesos)}


def test_el_puntaje_por_semilla_es_el_valor_sobre_el_capital_menos_la_caida():
    assert mt.puntaje(3000, 0.0) == 1.0, 'terminar donde partió, sin caída'
    assert mt.puntaje(6000, 0.5) == pytest.approx(1.5)
    assert mt.puntaje_v2(1090.95, 0.8892) == pytest.approx(-1.9007, abs=1e-3), 'H_0 de BTCUSD con el criterio anterior'


def test_los_pesos_multiplican_cada_termino():
    assert mt.puntaje(6000, 0.5, peso_valor=2.0, peso_caida=3.0) == pytest.approx(2 * 2 - 1.5)


def test_una_cuenta_quemada_puntua_como_si_hubiera_terminado_con_el_1_por_ciento():
    assert mt.puntaje(0, 1.0) == pytest.approx(mt.PISO_VALOR - 1.0)
    assert mt.puntaje(-50, 1.0) == mt.puntaje(0, 1.0)


def test_el_puntaje_de_una_combinacion_descuenta_el_error_estandar_de_sus_semillas():
    o = mt.objetivos([3000, 6000], [0.4, 0.6], peso_valor=2.0, peso_caida=1.0, peso_error=3.0)
    s = [2 * 1 - 0.4, 2 * 2 - 0.6]
    ee = np.std(s, ddof=1) / math.sqrt(2)
    assert o['f1'] == pytest.approx(1.5) and o['f2'] == pytest.approx(0.5) and o['f3'] == pytest.approx(ee)
    assert o['puntaje'] == pytest.approx(2 * 1.5 - 0.5 - 3 * ee)
    una = mt.objetivos([6000], [0.5])
    assert una['f3'] == 0.0 and una['puntaje'] == pytest.approx(1.5)


def test_con_el_mismo_promedio_y_mas_semillas_distintas_baja_el_error_y_sube_el_puntaje():
    # `[X5V5-D5]`, idea de Mauricio: profundizar una combinación ya corrida tiene que subir su puntaje.
    valores, caidas = [5000, 7000] * 15, [0.55] * 30
    pocas = mt.objetivos(valores, caidas, peso_error=20.0)
    muchas = mt.objetivos(valores * 4, caidas * 4, peso_error=20.0)
    assert muchas['f1'] == pytest.approx(pocas['f1']) and muchas['f2'] == pytest.approx(pocas['f2'])
    assert muchas['f3'] < pocas['f3'] / 1.9 and muchas['puntaje'] > pocas['puntaje']


def test_los_pesos_de_btcusd_son_alfa_sobre_el_promedio_de_cada_objetivo():
    f = activos.ficha_de('BTCUSD')
    pesos = (f.peso_valor, f.peso_caida, f.peso_error)
    assert f.alphas == (1.0, 0.5, 1.0), 'Mauricio, 2026-12-24: la caída pesa la mitad'
    assert pesos == pytest.approx([a / x for a, x in zip(f.alphas, f.promedios_criterio)])
    assert [round(x, 2) for x in pesos[:2]] == [0.95, 0.69] and round(pesos[2], 1) == 18.7


@pytest.mark.parametrize('activo', ['ETHUSD', 'TSLA', 'GOOGL', 'NVDA', 'AMZN', 'MSFT', 'ANT'])
def test_las_fichas_en_disco_llevan_los_mismos_alfas_y_el_peso_de_la_caida_es_la_mitad_del_que_era(activo):
    f = activos.ficha_de(activo)
    assert f.alphas == (1.0, 0.5, 1.0)
    assert f.peso_caida == pytest.approx(0.5 / f.promedios_criterio[1])


def test_operar_es_comprar_al_menos_doce_veces_al_anio():
    assert mt.MIN_COMPRAS_ANIO == 12 and mt.VERSION_CRITERIO == 4
    assert mt.compras_por_anio(24, 730.5) == pytest.approx(12.0) and mt.opera(24, 730.5)
    assert not mt.opera(23, 730.5) and not mt.opera(5, 0)
    assert mt.opera(2, 32), 'ANT: 2 compras en 32 días son 22 al año'


def test_calcular_dice_cuantas_compras_al_anio_hace_y_si_opera():
    c = curva([3000] * 366)
    compras = pd.DataFrame({'ts': [dia(i) for i in range(12)], 'evento': 'compra'})
    m = metricas(c, compras)
    assert m['dias'] == pytest.approx(365) and m['compras_anio'] == pytest.approx(12 * 365.25 / 365) and m['opera']
    assert not metricas(c, compras.head(11))['opera'] and not metricas(c)['opera']


def hip_op(valor_final, caida, puntaje, opera, quemada=False) -> dict:
    return {**hip(valor_final, caida, quemada), 'puntaje': puntaje, 'opera': opera}


OPERAN = {'H000': hip_op(3500, .30, 1.0, True), 'H001': hip_op(3000, 0.0, 1.5, False), 'H002': hip_op(3300, .10, 0.8, True)}


def test_el_criterio_v4_no_elige_como_mejor_a_la_que_no_opera_aunque_tenga_mas_puntaje():
    ev = mt.evaluar(OPERAN, 4)
    assert ev.mejor == 'H000' and ev.sin_operar == ['H001'] and 'H001' not in ev.frontera
    assert mt.evaluar(OPERAN, 3).mejor == 'H001' and mt.evaluar(OPERAN, 3).sin_operar == []


def test_en_v4_las_que_no_operan_van_detras_de_las_que_operan_y_delante_de_las_quemadas():
    todas = {**OPERAN, 'H003': hip_op(0, 1.0, -2.0, False, quemada=True), 'H004': hip_op(3000, 0.0, 1.2, False)}
    assert mt.ordenar(todas, 4) == ['H000', 'H002', 'H001', 'H004', 'H003']
    assert mt.ordenar(todas, 3) == ['H001', 'H004', 'H000', 'H002', 'H003']


def test_si_ninguna_opera_no_hay_mejor_en_v4():
    ev = mt.evaluar({'H000': hip_op(3000, 0.0, 1.0, False), 'H001': hip_op(3100, 0.01, 0.9, False)}, 4)
    assert ev.mejor is None and ev.frontera == [] and ev.sin_operar == ['H000', 'H001']


def test_calcular_trae_el_puntaje_con_el_capital_de_la_cuenta():
    m = metricas(curva([3000, 3300, 2700, 3600]))
    assert m['puntaje'] == pytest.approx(3600 / 3000 - 600 / 3300) and m['f3'] == 0.0
    assert m['puntaje_v2'] == pytest.approx(math.log(3600 / 3000) - 600 / 3300)
    assert metricas(curva([1000, 1200]), capital=1000.0)['puntaje'] == pytest.approx(1.2)


def test_los_pesos_de_la_ficha_llegan_al_puntaje_de_la_corrida(hipotesis, tmp_path, monkeypatch):
    final = correr(hipotesis, tmp_path / 'salida')
    base, f = mt.de_corrida(final), activos.ficha_de('BTCUSD')
    assert base['puntaje'] == pytest.approx(mt.puntaje(base['valor_final'], base['peor_caida'],
                                                      peso_valor=f.peso_valor, peso_caida=f.peso_caida))
    monkeypatch.setitem(activos.FICHAS, 'BTCUSD', replace(activos.FICHAS['BTCUSD'], peso_valor=2.0, peso_caida=3.0))
    otro = mt.de_corrida(final)
    assert otro['puntaje'] == pytest.approx(mt.puntaje(otro['valor_final'], otro['peor_caida'], peso_valor=2.0, peso_caida=3.0))
    assert otro['valor_final'] == base['valor_final'] and otro['peor_caida'] == base['peor_caida']


def test_criterio_v3_elige_la_de_mayor_puntaje_entre_las_no_quemadas_y_el_v4_sin_datos_de_operacion_es_el_mismo():
    assert mt.VERSION_CRITERIO == 4
    h = {'H000': hip2(3500, .30), 'H001': hip2(3400, .10), 'H002': hip2(3600, .50), 'H003': hip2(3300, .20),
         'H004': hip2(9000, 1.0, quemada=True)}
    ev = mt.evaluar(h)
    assert ev.version == mt.VERSION_CRITERIO and ev.mejor == 'H001', 'poco valor pero casi sin caída; H004 se quemó'
    assert ev.frontera == ['H001', 'H000', 'H002'] and ev.quemadas == ['H004']
    assert mt.evaluar(h, 1).mejor is None, 'el v1 sigue sin una sola mejor'


def test_el_v2_sigue_disponible_con_su_propio_puntaje():
    h = {'H000': {**hip(9000, .60), 'puntaje': 1.0, 'puntaje_v2': 0.5}, 'H001': {**hip(4000, .10), 'puntaje': 0.9, 'puntaje_v2': 0.6}}
    assert mt.evaluar(h).mejor == 'H000' and mt.evaluar(h, 2).mejor == 'H001'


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
    assert 'criterio v4' in texto and 'puntaje' in texto and 'H000' in texto and 'frontera' in texto and 'mejor' in texto
    assert mt.main(['--activo', 'BTCUSD', '--criterio', '0', '--destino', str(salida)]) == 0
    assert 'criterio v0' in capsys.readouterr().out
    assert mt.main(['--activo', 'ETHUSD', '--destino', str(salida)]) == 0
    assert 'no hay corridas' in capsys.readouterr().out
    assert mt.main(['--criterio', '7', '--destino', str(salida)]) == 1


# ─── Confiabilidad de las semillas ([X5V5-C3]) ───────────────────────────────────────────────────

def _t_acumulada(t: float, gl: int) -> float:
    """Probabilidad de que una t de Student con `gl` grados de libertad quede entre −t y t, integrando su densidad a mano
    (así la prueba no repite la fórmula de scipy que usa el código)."""
    c = math.gamma((gl + 1) / 2) / (math.sqrt(gl * math.pi) * math.gamma(gl / 2))
    x = np.linspace(-t, t, 200_001)
    y = c * (1 + x ** 2 / gl) ** (-(gl + 1) / 2)
    return float(((y[1:] + y[:-1]) / 2 * np.diff(x)).sum())


def semillas(n: int, promedio: float, desvio: float) -> np.ndarray:
    """`n` puntajes con ese promedio y ese desvío (de la muestra), repartidos parejo."""
    z = np.linspace(-1, 1, n)
    z = (z - z.mean()) / z.std(ddof=1)
    return promedio + desvio * z


def test_la_confiabilidad_es_la_probabilidad_de_que_el_promedio_real_este_a_menos_de_tol():
    k = mt.confiabilidad([1.0, 2.0, 3.0, 4.0], tol=1.0)
    assert k['n'] == 4 and k['promedio'] == 2.5 and k['suma'] == 10.0 and k['suma_cuadrados'] == pytest.approx(5.0)
    assert k['desvio'] == pytest.approx(math.sqrt(5 / 3)) and k['ee'] == pytest.approx(math.sqrt(5 / 3) / 2)
    assert k['grados_libertad'] == 3 and k['t'] == pytest.approx(1 / k['ee'])
    assert k['confiabilidad'] == pytest.approx(_t_acumulada(k['t'], 3), abs=1e-6)


def test_con_los_numeros_de_h002_da_52_por_ciento_y_unas_150_semillas():
    k = mt.confiabilidad(semillas(20, -1.151, 0.622), tol=0.10)
    assert k['promedio'] == pytest.approx(-1.151) and k['desvio'] == pytest.approx(0.622) and k['ee'] == pytest.approx(0.139, abs=5e-4)
    assert k['confiabilidad'] == pytest.approx(0.52, abs=0.005)
    assert 148 <= k['semillas_para_confiable'] <= 155


def test_mas_semillas_con_el_mismo_desvio_dan_mas_confiabilidad():
    c = [mt.confiabilidad(semillas(n, 0.0, 0.6), 0.10)['confiabilidad'] for n in (5, 20, 80, 320)]
    assert c == sorted(c) and c[0] < 0.4 and c[-1] > 0.99


def test_las_semillas_que_faltan_son_las_justas_para_llegar_al_95():
    k = mt.confiabilidad(semillas(20, 0.0, 0.6), 0.10)
    m = k['semillas_para_confiable']
    llega = lambda n: mt.confiabilidad(semillas(n, 0.0, 0.6), 0.10)['confiabilidad'] >= mt.NIVEL_CONFIABLE
    assert llega(m) and not llega(m - 1)


def test_con_una_sola_semilla_no_hay_confiabilidad_y_sin_dispersion_es_total():
    assert mt.confiabilidad([1.5], 0.10) is None
    k = mt.confiabilidad([2.0, 2.0, 2.0], 0.10)
    assert k['confiabilidad'] == 1.0 and k['ee'] == 0.0 and k['t'] is None


def test_la_separacion_se_mide_en_errores_estandar():
    a, b = {'promedio': 1.0, 'ee': 0.3}, {'promedio': 0.2, 'ee': 0.4}
    assert mt.separacion(a, b) == pytest.approx(0.8 / 0.5)
    assert mt.separacion({'promedio': 1.0, 'ee': 0.0}, {'promedio': 0.0, 'ee': 0.0}) is None
    assert mt.resumen_semillas([2.0, 4.0]) == {'promedio': 3.0, 'desvio': pytest.approx(math.sqrt(2))}
    assert mt.resumen_semillas([2.0])['desvio'] is None


# ─── Orden de las hipótesis ([X5V5-C5]) ──────────────────────────────────────────────────────────

def test_ordenar_va_de_la_mejor_a_la_peor_y_las_quemadas_al_final():
    h = {'H000': hip2(3500, .30), 'H001': hip2(3400, .10), 'H002': hip2(3600, .50), 'H003': hip2(3300, .20),
         'H004': hip2(9000, 1.0, quemada=True)}
    orden = mt.ordenar(h)
    assert orden[0] == mt.evaluar(h).mejor == 'H001' and orden[-1] == 'H004'
    puntajes = [h[x]['puntaje'] for x in orden[:-1]]
    assert puntajes == sorted(puntajes, reverse=True) and sorted(orden) == sorted(h)


def test_ordenar_a_igual_puntaje_gana_la_mas_antigua_como_la_mejor():
    h = {'H002': hip2(3600, .20), 'H000': hip2(3600, .20), 'H001': hip2(3600, .20)}
    assert mt.ordenar(h) == ['H000', 'H001', 'H002'] and mt.evaluar(h).mejor == 'H000'


def test_ordenar_con_el_criterio_v0_va_por_valor_final_y_con_el_v2_por_su_puntaje():
    h = {'H000': {**hip(9000, .60), 'puntaje': 1.0, 'puntaje_v2': 0.5}, 'H001': {**hip(4000, .10), 'puntaje': 0.9, 'puntaje_v2': 0.6}}
    assert mt.ordenar(h, 0) == ['H000', 'H001'] == [mt.evaluar(h, 0).mejor, 'H001']
    assert mt.ordenar(h, 2) == ['H001', 'H000'] and mt.ordenar(h, 3) == ['H000', 'H001']
