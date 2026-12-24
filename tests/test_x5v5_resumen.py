"""
[X5V5-D3] Resumen para el celular y avisos (scripts/X5V5_resumen.py).

Se usa el mismo entorno de la memoria (corridas inventadas, sin simular nada). Se mira: que el primer uso no avise lo que ya
existía, que cada aviso salga una sola vez aunque el script se repita, la diferencia entre `mejor` y `salto`, la cadencia
del resumen y que `resumen.md` traiga lo de la plantilla del apartado 7 del encargo.

    conda run -n revenAI python -m pytest tests -q
"""

import dataclasses
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5V5_activos as activos  # noqa: E402
import X5V5_memoria as mem  # noqa: E402
import X5V5_resumen as rs  # noqa: E402
from test_x5v5_memoria import entorno  # noqa: E402,F401

SIGUE = 'formular H010'


def armar(entorno):
    return rs.armar('BTCUSD', entorno.destino, SIGUE)


def tipos(res) -> list:
    return [a.tipo for a in res.avisos]


def con_referencia(entorno):
    """H000 de referencia (1.000 USD, 90 % de caída) y el primer uso del resumen, que no avisa nada."""
    entorno.iteracion_completa('H000', -2.0, valor_final=1000.0, peor_caida=0.9)
    assert armar(entorno).avisos == []


def test_el_primer_uso_no_avisa_lo_que_ya_existia_y_deja_el_resumen(entorno):
    entorno.iteracion_completa('H000', -2.0, valor_final=1000.0, peor_caida=0.9)
    res = armar(entorno)
    assert res.avisos == []
    carpeta = entorno.destino / 'BTCUSD'
    assert (carpeta / rs.NOMBRE_RESUMEN).read_text(encoding='utf-8') == res.texto
    assert '"mejor": "H000"' in (carpeta / rs.NOMBRE_ESTADO).read_text(encoding='utf-8')


def test_una_mejor_nueva_avisa_una_sola_vez(entorno):
    con_referencia(entorno)
    entorno.iteracion_completa('H001', -1.0, valor_final=1100.0, peor_caida=0.8)   # +100 USD: bajo el umbral
    res = armar(entorno)
    assert tipos(res) == ['mejor']
    assert 'H001 es la nueva mejor' in res.avisos[0].texto and '(antes H000 1.000 USD, caída 90,0 %)' in res.avisos[0].texto
    assert armar(entorno).avisos == []   # el script se repite (un corte, otra sesión) y no avisa dos veces


def test_una_hipotesis_peor_no_avisa(entorno):
    con_referencia(entorno)
    entorno.iteracion_completa('H001', -3.0, valor_final=500.0, peor_caida=0.95)
    assert armar(entorno).avisos == []


def test_un_salto_es_una_mejor_que_sube_el_valor_final_en_el_umbral_o_mas(entorno):
    umbral = activos.ficha_de('BTCUSD').umbral_aviso_usd
    con_referencia(entorno)
    entorno.iteracion_completa('H001', -1.0, valor_final=1000.0 + umbral - 1, peor_caida=0.8)
    assert tipos(armar(entorno)) == ['mejor']
    entorno.iteracion_completa('H002', -0.5, valor_final=1000.0 + 2 * umbral, peor_caida=0.7)
    res = armar(entorno)
    assert tipos(res) == ['salto'] and res.avisos[0].texto.startswith('Salto en BTCUSD: H002')


def test_el_umbral_se_mide_contra_la_mejor_que_se_aviso_y_no_contra_la_ultima_corrida(entorno):
    con_referencia(entorno)
    entorno.iteracion_completa('H001', -1.0, valor_final=1200.0, peor_caida=0.8)
    armar(entorno)
    entorno.iteracion_completa('H002', -1.5, valor_final=100.0, peor_caida=0.9)   # peor: la mejor sigue siendo H001
    assert armar(entorno).avisos == []
    entorno.iteracion_completa('H003', -0.5, valor_final=1250.0, peor_caida=0.7)   # +50 sobre la mejor, aunque +1.150 sobre H002
    assert tipos(armar(entorno)) == ['mejor']


def test_el_resumen_sale_cada_resumen_cada_iteraciones_y_no_antes(entorno, monkeypatch):
    ficha = dataclasses.replace(activos.ficha_de('BTCUSD'), resumen_cada=3)
    monkeypatch.setattr(activos, 'ficha_de', lambda activo: ficha)
    con_referencia(entorno)                                  # n = 1: aquí parte la cuenta
    for i in (1, 2):
        entorno.iteracion_completa(f'H00{i}', -3.0 - i, valor_final=500.0)   # peores: solo cuenta la cadencia
        assert armar(entorno).avisos == []                   # n = 2 y 3
    entorno.iteracion_completa('H003', -6.0, valor_final=500.0)
    res = armar(entorno)                                     # n = 4: pasaron 3
    assert tipos(res) == ['resumen'] and '3 iteraciones más, 4 en total' in res.avisos[0].texto
    assert armar(entorno).avisos == []                       # ya se avisó
    entorno.iteracion_completa('H004', -7.0, valor_final=500.0)
    assert armar(entorno).avisos == []                       # n = 5: faltan dos más


def test_una_mejor_y_un_resumen_en_la_misma_iteracion_salen_los_dos(entorno, monkeypatch):
    ficha = dataclasses.replace(activos.ficha_de('BTCUSD'), resumen_cada=1)
    monkeypatch.setattr(activos, 'ficha_de', lambda activo: ficha)
    con_referencia(entorno)
    entorno.iteracion_completa('H001', -1.0, valor_final=1100.0, peor_caida=0.8)
    assert tipos(armar(entorno)) == ['mejor', 'resumen']


def test_el_resumen_trae_lo_de_la_plantilla(entorno):
    con_referencia(entorno)
    entorno.iteracion_completa('H001', -1.0, valor_final=4134.97, peor_caida=0.789)
    texto = armar(entorno).texto
    for esperado in ('# BTCUSD', 'hasta 2026-06-18', f'Sigue: {SIGUE}', 'Mejor: H001: valor final 4.135 USD',
                     'peor caída 78,9 %', 'Contra H000: +3.135 USD de valor final', '11,1 puntos menos de caída',
                     'Qué se aprendió', '## Historial', '| H000 |', '| H001 (mejor) |'):
        assert esperado in texto, esperado
    assert 'alidación' not in texto


def test_sin_hipotesis_no_hay_mejor_ni_falla(entorno):
    res = armar(entorno)
    assert res.avisos == [] and 'Mejor: ninguna todavía' in res.texto


@pytest.mark.parametrize('x, dec, esperado', [(4134.97, 0, '4.135'), (1234567.891, 2, '1.234.567,89'), (-0.468, 2, '-0,47'), (78.94, 1, '78,9')])
def test_los_numeros_van_con_punto_de_miles_y_coma_decimal(x, dec, esperado):
    assert rs._num(x, dec) == esperado


def test_un_activo_sin_ficha_termina_con_error_y_no_escribe_nada(entorno, capsys):
    assert rs.main(['--activo', 'XYZ', '--destino', str(entorno.destino), '--hipotesis', str(entorno.hipotesis)]) == 1
    assert 'XYZ' in capsys.readouterr().err


def test_los_avisos_caben_en_una_notificacion_de_celular(entorno, monkeypatch):
    """`PushNotification`: una línea, menos de 200 caracteres, sin markdown."""
    ficha = dataclasses.replace(activos.ficha_de('BTCUSD'), resumen_cada=1)
    monkeypatch.setattr(activos, 'ficha_de', lambda activo: ficha)
    entorno.iteracion_completa('H000', -2.0, valor_final=1000.0, peor_caida=0.9)
    armar(entorno)
    entorno.iteracion_completa('H001', -1.0, valor_final=99999.0, peor_caida=0.8)
    for a in armar(entorno).avisos:
        assert len(a.texto) <= rs.LARGO_AVISO and '\n' not in a.texto and '*' not in a.texto and '`' not in a.texto


# ─── [X5V5-G2] Un cambio de criterio o de pesos no es una mejor nueva ───────────────────────────

def con_criterio_v0_y_dos_hipotesis(entorno):
    """Con v0 (mayor valor final) manda H000; con v3 (el puntaje) mandaría H001. El primer uso del resumen ya pasó."""
    mem.recalcular('BTCUSD', 0, entorno.destino)
    entorno.iteracion_completa('H000', -2.0, valor_final=1000.0, peor_caida=0.9)
    assert armar(entorno).avisos == []
    entorno.iteracion_completa('H001', -1.0, valor_final=900.0, peor_caida=0.5)
    assert armar(entorno).avisos == [] and entorno.memoria()['mejor']['hipotesis'] == 'H000'


def test_cambiar_de_criterio_y_que_cambie_la_ganadora_no_avisa_una_mejor_nueva(entorno):
    con_criterio_v0_y_dos_hipotesis(entorno)
    assert mem.recalcular('BTCUSD', 3, entorno.destino) == 'H001'
    assert armar(entorno).avisos == []
    entorno.iteracion_completa('H002', -3.0, valor_final=500.0, peor_caida=0.9)   # peor: la ganadora sigue siendo H001
    assert armar(entorno).avisos == []


def test_tras_el_cambio_de_criterio_una_mejor_de_verdad_si_avisa(entorno):
    con_criterio_v0_y_dos_hipotesis(entorno)
    mem.recalcular('BTCUSD', 3, entorno.destino)
    assert armar(entorno).avisos == []
    entorno.iteracion_completa('H002', 0.5, valor_final=1050.0, peor_caida=0.4)
    res = armar(entorno)
    assert tipos(res) == ['mejor'] and 'H002 es la nueva mejor' in res.avisos[0].texto and '(antes H001' in res.avisos[0].texto


def test_la_mejor_nueva_que_llega_junto_con_el_cambio_de_criterio_si_avisa(entorno):
    con_criterio_v0_y_dos_hipotesis(entorno)
    mem.recalcular('BTCUSD', 3, entorno.destino)
    entorno.iteracion_completa('H002', 0.5, valor_final=1050.0, peor_caida=0.4)   # sin armar entre medio (un corte, otra sesión)
    assert tipos(armar(entorno)) == ['mejor']


def test_cambiar_los_pesos_y_que_cambie_la_ganadora_no_avisa(entorno):
    con_referencia(entorno)
    entorno.iteracion_completa('H001', -3.0, valor_final=500.0, peor_caida=0.95)
    assert armar(entorno).avisos == []
    entorno.resultados['H001']['puntaje'] = 5.0   # los pesos de la ficha cambiaron: `recalcular` rehace los puntajes
    assert mem.recalcular('BTCUSD', None, entorno.destino) == 'H001'
    assert armar(entorno).avisos == []


def test_si_cambia_el_puntaje_pero_no_la_ganadora_no_avisa(entorno):
    con_referencia(entorno)
    entorno.iteracion_completa('H001', -1.0, valor_final=1100.0, peor_caida=0.8)
    armar(entorno)
    entorno.resultados['H001']['puntaje'] = 9.0
    mem.recalcular('BTCUSD', None, entorno.destino)
    assert armar(entorno).avisos == []


# ─── Hipótesis retiradas (`[X5V5-F10b]`) ──────────────────────────────────────────────────────────

def test_retirar_la_mejor_no_avisa_una_mejor_nueva_y_la_saca_del_resumen(entorno):
    con_referencia(entorno)
    entorno.iteracion_completa('H001', -1.0, valor_final=1100.0, peor_caida=0.8)
    assert tipos(armar(entorno)) == ['mejor']
    mem.retirar('BTCUSD', 'H001', 'Creí que el tope actuaba y no actuaba.', destino=entorno.destino)
    res = armar(entorno)
    assert res.avisos == []   # la mejor vuelve a H000, que ya se había visto: no es una mejor nueva
    assert '| H001' not in res.texto and '- Mejor: H000' in res.texto
    assert '| H000 (mejor) |' in res.texto
    assert 'Estado: 2 iteraciones cerradas' in res.texto   # la retirada igual cerró la suya


def test_la_ultima_iteracion_del_resumen_es_la_ultima_vigente(entorno):
    con_referencia(entorno)
    entorno.iteracion_completa('H001', -1.0, valor_final=1100.0, peor_caida=0.8)
    mem.retirar('BTCUSD', 'H001', 'Creí que el tope actuaba y no actuaba.', destino=entorno.destino)
    assert '## Última iteración: H000' in armar(entorno).texto


# ─── Hipótesis repetidas (`[X5V5-F12]`) ───────────────────────────────────────────────────────────

def test_si_la_mejor_se_retira_por_idéntica_a_la_nueva_no_avisa_una_mejor_nueva(entorno):
    con_referencia(entorno)
    entorno.iteracion_completa('H001', -1.0, valor_final=1100.0, peor_caida=0.8)
    assert tipos(armar(entorno)) == ['mejor']
    entorno.iteracion_completa('H002', -1.0, valor_final=1100.0, peor_caida=0.8)   # idéntica: queda la última
    assert armar(entorno).avisos == []   # con la memoria como estaba, la mejor sigue siendo H001
    mem.retirar_repetidas('BTCUSD', entorno.destino, solo='H002')
    assert entorno.memoria()['mejor']['hipotesis'] == 'H002'
    assert armar(entorno).avisos == []   # H001 y H002 son el mismo punto: no es una mejor nueva
