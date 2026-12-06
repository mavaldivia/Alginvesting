"""
[X5V4-P2] X1 con tope de Órdenes Abiertas: con las OA en el cupo cancela todas las OE y no pone nuevas.

Misma comparación que test_x4_v4_contra_x1.py (loop real de X1 contra el simulador), pero con tope y un solo activo:
la cuenta del bróker simulado es una sola, así que con dos activos el valor de la cuenta no sería el del simulador.

Sin cierres por pérdida máxima (se fija enorme): X1 decide O0 → OE antes de cerrar por pérdida máxima y el simulador
después, así que cuando un cierre libera el cupo X1 pone la OE un ciclo más tarde (segundos en vivo). Es la diferencia
conocida, no un error; el tope se escala con la fracción para que el cupo siga entre 1 y 4 OA.

    conda run -n revenAI python -m pytest tests -q
"""

from collections import Counter
from types import SimpleNamespace

import test_reglas_ordenes as t1
import test_x4_v4_contra_x1 as paridad
import X4_v4_recolector as r
from mt5_simulado import MT5Simulado

PERDIDA_MAX_SIN_CIERRES = 1000.0
TOPE = 1.0  # cupo = 1 × 3000 / 1000 = 3 OA con el lote mínimo y 1 con el doble: menos que N, el tope actúa
SEMILLAS = range(0, 40, 2)


def escenario_de_un_activo(semilla: int) -> dict:
    esc = {**paridad.crear_escenario(semilla), 'valores': ['BTCUSD']}
    esc['params']['BTCUSD']['PM'] = PERDIDA_MAX_SIN_CIERRES
    return esc


def correr_simulador_con_tope(esc: dict) -> list:
    registro = []
    p = esc['params']['BTCUSD']
    params = r.Params('BTCUSD', p['A'], p['B'], p['PM'], TOPE, p['LOTE'], p['MIN'], p['UNITS'], 400, paridad.CAPITAL)
    sim = paridad.SimuladorConRegistro(esc['ciclos']['BTCUSD'][0][1], params, registro)
    for i, (precio, _) in enumerate(esc['ciclos']['BTCUSD']):
        sim.precio(i, precio)
    return registro


def test_x1_con_tope_envia_y_ejecuta_lo_mismo_que_el_simulador(tmp_path, monkeypatch):
    con_efecto = 0
    for semilla in SEMILLAS:
        esc = escenario_de_un_activo(semilla)
        carpeta = tmp_path / str(semilla)
        carpeta.mkdir()
        with monkeypatch.context() as m:
            m.setattr(t1, 'MT5Simulado', paridad.BrokerDelSimulador)
            x1 = t1.correr_x1(esc, carpeta, m, tope=TOPE)
        en_sim = sorted(correr_simulador_con_tope(esc))
        en_x1 = sorted(x1.registro)
        faltan = sorted((Counter(en_x1) - Counter(en_sim)).items())[:3]
        sobran = sorted((Counter(en_sim) - Counter(en_x1)).items())[:3]
        assert en_x1 == en_sim, f'semilla {semilla}: solo X1 {faltan} | solo simulador {sobran}'

        carpeta_sin = tmp_path / f'{semilla}_sin_tope'
        carpeta_sin.mkdir()
        with monkeypatch.context() as m:
            m.setattr(t1, 'MT5Simulado', paridad.BrokerDelSimulador)
            sin_tope = t1.correr_x1(esc, carpeta_sin, m)
        con_efecto += sorted(sin_tope.registro) != en_x1

    assert con_efecto > 0, 'el tope no cambió nada en ningún escenario'


def test_sin_tope_x1_no_pide_el_valor_de_la_cuenta(tmp_path, monkeypatch):
    class SinCuenta(MT5Simulado):
        def account_info(self):
            raise AssertionError('X1 consultó la cuenta con el tope apagado')

    esc = escenario_de_un_activo(0)
    with monkeypatch.context() as m:
        m.setattr(t1, 'MT5Simulado', SinCuenta)
        t1.correr_x1(esc, tmp_path, m)


def test_equity_cero_no_cancela_las_oe(tmp_path, monkeypatch):
    """Demo 2026-12-05: una lectura de equity 0.00 daba cupo 0 y X1 cancelaba todas las OE; ahora salta el ciclo."""
    ciclo_falla = 100

    class EquityCeroUnCiclo(MT5Simulado):
        pendientes_en_falla = 0

        def account_info(self):
            if self.ciclo == ciclo_falla:
                self.pendientes_en_falla = len(self.ordenes)
                return SimpleNamespace(equity=0.0)
            return super().account_info()

    esc = escenario_de_un_activo(0)
    with monkeypatch.context() as m:
        m.setattr(t1, 'MT5Simulado', EquityCeroUnCiclo)
        x1 = t1.correr_x1(esc, tmp_path, m, tope=TOPE, con_errores=True)

    assert x1.pendientes_en_falla > 0, 'sin OE en el ciclo de la falla la prueba no prueba nada'
    cancelaciones = [r for r in x1.registro if r[0] == ciclo_falla and r[1] == 'cancelar']
    assert not cancelaciones, f'X1 canceló {len(cancelaciones)} OE con equity 0.00'
