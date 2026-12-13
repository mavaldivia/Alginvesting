"""
Sampleo de una iteración de X5 v4 (scripts/X5V4_sampleo.py), sobre velas H1 sintéticas de tres años.

    conda run -n revenAI python -m pytest tests -q
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5_sampleo_config as cfg  # noqa: E402
import X5V4_sampleo as s  # noqa: E402

SEMILLA = 7


@pytest.fixture(scope='module')
def velas():
    rng = np.random.default_rng(0)
    n = 24 * 365 * 3
    cierre = 20000 * np.exp(np.cumsum(rng.normal(0, 0.004, n)))
    apertura = np.concatenate([[20000.0], cierre[:-1]])
    alto = np.maximum(apertura, cierre) * (1 + rng.uniform(0, 0.003, n))
    bajo = np.minimum(apertura, cierre) * (1 - rng.uniform(0, 0.003, n))
    return pd.DataFrame({'Open': apertura, 'High': alto, 'Low': bajo, 'Close': cierre},
                        index=pd.date_range('2022-01-01', periods=n, freq='h'))


def ventana(it):
    return it.t2, it.t2 + it.T


def test_los_sorteos_respetan_sus_rangos(velas):
    t1 = velas.index[0] + pd.DateOffset(months=cfg.MESES_PREVIOS)
    for i in range(300):
        it = s.muestrear(velas, 'BTCUSD', SEMILLA, i)
        assert t1 <= it.t <= velas.index[-1]
        assert t1 <= it.t2 <= velas.index[-1] - it.T
        assert cfg.N_RANGO[0] <= len(it.soportes) <= cfg.N_RANGO[1]
        pasado = velas[velas.index <= it.t]
        assert it.soportes == sorted(it.soportes)
        assert pasado['Low'].min() <= it.soportes[0] and it.soportes[-1] <= pasado['High'].max()
        assert len(it.configs) == cfg.K_CONFIGS
        for p in it.configs:
            assert cfg.A_RANGO[0] <= p.a <= cfg.A_RANGO[1]
            assert cfg.FACTOR_B_RANGO[0] <= p.b / p.a <= cfg.FACTOR_B_RANGO[1]
            assert cfg.PERDIDA_MAX_RANGO[0] <= p.perdida_max <= cfg.PERDIDA_MAX_RANGO[1]
            assert p.tope is None or cfg.TOPE_RANGO[0] <= p.tope <= cfg.TOPE_RANGO[1]
            assert p.capital == cfg.CAPITAL


def test_t_y_t2_cubren_todo_su_rango(velas):
    iteraciones = [s.muestrear(velas, 'BTCUSD', SEMILLA, i, k=1) for i in range(400)]
    t = pd.Series([it.t for it in iteraciones])
    t2 = pd.Series([it.t2 for it in iteraciones])
    assert t.min() < velas.index[0] + pd.DateOffset(months=5) and t.max() > velas.index[-1] - pd.Timedelta(days=60)
    assert t2.min() < velas.index[0] + pd.DateOffset(months=5)
    assert t2.max() > velas.index[-1] - iteraciones[0].T - pd.Timedelta(days=60)


def test_la_proporcion_sin_tope_sigue_al_config(velas, monkeypatch):
    monkeypatch.setattr(cfg, 'P_SIN_TOPE', 1 / 3)
    topes = [p.tope for i in range(500) for p in s.muestrear(velas, 'BTCUSD', SEMILLA, i).configs]
    assert 0.29 < sum(x is None for x in topes) / len(topes) < 0.37


def test_es_reproducible_y_cada_i_sortea_distinto(velas):
    a, b = s.muestrear(velas, 'BTCUSD', SEMILLA, 5), s.muestrear(velas, 'BTCUSD', SEMILLA, 5)
    assert (a.t, a.t2, a.soportes, a.configs) == (b.t, b.t2, b.soportes, b.configs)
    pd.testing.assert_frame_equal(a.velas, b.velas)
    otra = s.muestrear(velas, 'BTCUSD', SEMILLA, 6)
    assert (a.t, a.soportes) != (otra.t, otra.soportes)
    assert s.muestrear(velas, 'BTCUSD', SEMILLA + 1, 5).soportes != a.soportes


def test_no_usa_datos_posteriores_a_t_salvo_las_velas_de_t2(velas):
    for i in range(30):
        it = s.muestrear(velas, 'BTCUSD', SEMILLA, i)
        desde, hasta = ventana(it)
        # Todo lo posterior a t y ajeno a la ventana de t2 se vuelve basura: nada de la iteración puede cambiar.
        corrompida = velas.copy()
        ajeno = (velas.index > it.t) & ~((velas.index >= desde) & (velas.index < hasta))
        corrompida.loc[ajeno, s.OHLC] *= 10
        otra = s.muestrear(corrompida, 'BTCUSD', SEMILLA, i)
        assert (otra.t, otra.t2, otra.soportes, otra.configs, otra.factor) == (it.t, it.t2, it.soportes, it.configs,
                                                                                it.factor)
        pd.testing.assert_frame_equal(otra.velas, it.velas)

        # Control: cambiar el pasado sí cambia los soportes (la prueba anterior no es vacía).
        pasado = velas.copy()
        pasado.loc[pasado.index <= it.t, s.OHLC] *= 2
        assert s.muestrear(pasado, 'BTCUSD', SEMILLA, i).soportes != it.soportes


def test_las_velas_trasladadas_parten_en_el_cierre_de_t_y_conservan_porcentajes(velas):
    it = s.muestrear(velas, 'BTCUSD', SEMILLA, 3)
    original = velas[(velas.index >= it.t2) & (velas.index < it.t2 + it.T)]
    assert it.velas.index.equals(original.index)
    assert it.velas['Open'].iloc[0] == pytest.approx(velas.loc[it.t, 'Close'])
    pd.testing.assert_frame_equal(it.velas / it.factor, original[s.OHLC])
    caida = lambda v: v['Low'].min() / v['Open'].iloc[0] - 1  # noqa: E731
    assert caida(it.velas) == pytest.approx(caida(original))
    assert len(it.velas) == 24 * cfg.T_DIAS


def test_el_horizonte_y_los_rangos_se_leen_de_la_configuracion(velas, monkeypatch):
    monkeypatch.setattr(cfg, 'T_DIAS', 30)
    monkeypatch.setattr(cfg, 'N_RANGO', (10, 12))
    monkeypatch.setattr(cfg, 'A_RANGO', (5.0, 5.5))
    monkeypatch.setattr(cfg, 'P_SIN_TOPE', 1.0)
    monkeypatch.setattr(cfg, 'K_CONFIGS', 2)
    it = s.muestrear(velas, 'BTCUSD', SEMILLA, 1)
    assert it.T == pd.Timedelta(days=30) and len(it.velas) == 24 * 30
    assert 10 <= len(it.soportes) <= 12
    assert len(it.configs) == 2 and all(5.0 <= p.a <= 5.5 and p.tope is None for p in it.configs)


@pytest.mark.parametrize('activo', ['ETHUSD', 'TSLA'])
def test_cada_activo_sortea_dentro_de_sus_rangos(velas, activo):
    c = cfg.de_activo(activo)
    assert c['A_RANGO'] != cfg.A_RANGO and c['PERDIDA_MAX_RANGO'] != cfg.PERDIDA_MAX_RANGO
    params = [p for i in range(100) for p in s.muestrear(velas, activo, SEMILLA, i).configs]
    assert all(c['A_RANGO'][0] <= p.a <= c['A_RANGO'][1] for p in params)
    assert all(c['PERDIDA_MAX_RANGO'][0] <= p.perdida_max <= c['PERDIDA_MAX_RANGO'][1] for p in params)
    assert all(p.capital == c['CAPITAL'] for p in params)
    # Los rangos se acercan a los extremos: no se quedó con los de BTCUSD.
    assert min(p.a for p in params) < cfg.A_RANGO[0] or max(p.a for p in params) < cfg.A_RANGO[1]


def test_btcusd_y_un_activo_sin_rangos_propios_usan_las_constantes_del_archivo():
    base = {k: v for k, v in vars(cfg).items() if k.isupper() and k != 'POR_ACTIVO'}
    assert cfg.de_activo('BTCUSD') == base
    assert cfg.de_activo('GOOGL') == base
    assert cfg.de_activo('TSLA') != base and 'POR_ACTIVO' not in cfg.de_activo('TSLA')


def test_las_k_configuraciones_comparten_soportes_y_velas_y_difieren_en_los_parametros(velas):
    it = s.muestrear(velas, 'BTCUSD', SEMILLA, 2, k=5)
    assert len({p.a for p in it.configs}) == 5
    resultados = s.correr(it, minutos=None)
    assert len(resultados) == 5
    for res in resultados:
        assert res['curva']['ts'].iloc[0] == it.velas.index[0]
        assert res['resultado_usd'] == pytest.approx(res['curva']['valor'].iloc[-1] - cfg.CAPITAL)
        assert res['cerrado_usd'] == pytest.approx(res['curva']['balance'].iloc[-1] - cfg.CAPITAL)
