"""
[X5V5-A4] La tabla `S_t` de X5 v5 (scripts/X5V5_estado.py): una fila por vela H1 con precios, X3 y X2.

La fila de la vela `t` trae lo de `t`; el atraso lo pone el motor al leerla. Pruebas, en orden: qué columnas trae; que
la fila `t` sea la vela `t`; el atraso de X2 con números; que calcular con la historia cortada en `t`, o con precios
futuros cambiados, deje las filas hasta `t` iguales; y que la política del motor vea solo filas de velas ya cerradas.

    conda run -n revenAI python -m pytest tests -q
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import config as gc  # noqa: E402
import X5V5_estado as e  # noqa: E402
import X5V5_x2_historia as historia  # noqa: E402
from test_x5v5_motor import motor  # noqa: E402

PRECIOS = ['Open', 'High', 'Low', 'Close']


def velas(n=400, semilla=0, inicio='2026-06-20 00:00') -> pd.DataFrame:
    rng = np.random.default_rng(semilla)
    cierre = 100 + np.cumsum(rng.normal(0, 1, n))
    abre = np.r_[100.0, cierre[:-1]]
    return pd.DataFrame({
        'DateTime': pd.date_range(inicio, periods=n, freq='h'),
        'Open': abre,
        'High': np.maximum(abre, cierre) + rng.uniform(0, 1, n),
        'Low': np.minimum(abre, cierre) - rng.uniform(0, 1, n),
        'Close': cierre,
        'Tick_Volume': rng.uniform(100, 200, n),
    })


def periodo(activo, inicio, fin, score):
    return {'activo': activo, 'periodo_inicio': inicio, 'periodo_fin': fin, 'score': score,
            'score_cross': score / 2, 'score_tendencia': 0.5}


X2 = [
    periodo('BTCUSD', '2026-06-25', '2026-06-27', 0.2),
    periodo('BTCUSD', '2026-06-28', '2026-06-28', 0.4),
    periodo('BTCUSD', '2026-07-02', '2026-07-02', 0.6),   # no hay dato del 29-jun al 1-jul
    periodo('ETHUSD', '2026-06-25', '2026-07-05', 0.9),   # otro activo: no entra
]


def diaria(inicio='2026-05-01', n=120) -> pd.DataFrame:
    """Cada métrica vale el número de días desde `inicio`: así se ve qué día se leyó."""
    return pd.DataFrame({c: np.arange(n, dtype=float) for c in historia.COLUMNAS},
                        index=pd.date_range(inicio, periods=n, freq='D'))


def tabla(h1, activo='BTCUSD', historia_x2=None):
    return e.tabla_estado(activo, h1, X2, diaria() if historia_x2 is None else historia_x2)


# ─── Qué trae ───────────────────────────────────────────────────────────────────────────────────

def test_trae_precio_x3_y_x2_sin_las_columnas_de_soportes():
    t = tabla(velas())
    assert list(t.columns[:5]) == e.COLUMNAS_PRECIO
    assert list(t.columns[-19:]) == e.COLUMNAS_X2 + e.COLUMNAS_HISTORIA_X2
    assert not set(e.X3_CON_SOPORTES) & set(t.columns)
    assert {'sma_200', 'rsi_14', 'macd_hist', 'atr_14', 'bb_pos', 'vol_7d', 'trend_slope_50'} <= set(t.columns)
    assert len(t.columns) == 5 + 26 + 5 + 14
    assert t.index.name == 'DateTime' and len(t) == 400


def test_la_fila_t_es_la_vela_t():
    h1 = velas()
    t = tabla(h1)
    assert t['Close'].to_numpy() == pytest.approx(h1['Close'].to_numpy())
    assert t['sma_20'].iloc[100] == pytest.approx(h1['Close'].iloc[81:101].mean())   # incluye el cierre de la fila
    assert pd.isna(t['sma_20'].iloc[18]) and pd.notna(t['sma_20'].iloc[19])


def test_acepta_velas_desordenadas_y_repetidas():
    h1 = velas(120)
    revuelto = pd.concat([h1, h1.iloc[10:20]]).sample(frac=1, random_state=1)
    pd.testing.assert_frame_equal(tabla(revuelto), tabla(h1))


# ─── X2 ─────────────────────────────────────────────────────────────────────────────────────────

# Los días con dato valen 0,2 (25 a 27-jun), 0,4 (28-jun) y 0,6 (2-jul); el 29-jun, el 30-jun y el 1-jul no tienen.
@pytest.mark.parametrize('hora, score, media, antiguedad', [
    ('2026-06-25 23:00', None, None, None),   # se publicó ese día: todavía no se ve
    ('2026-06-26 00:00', 0.2, 0.2, 1),         # publicado ayer; la media tiene un solo día
    ('2026-06-28 12:00', 0.2, 0.2, 1),         # el del 28 recién entra el 29
    ('2026-06-29 00:00', 0.4, 0.25, 1),        # media de 0,2 + 0,2 + 0,2 + 0,4 (25 al 28)
    ('2026-06-30 00:00', 0.4, 0.25, 2),        # sin dato del 29: sigue el del 28, con un día más
    ('2026-07-02 00:00', 0.4, 0.25, 4),
    ('2026-07-03 00:00', 0.6, 0.35, 1),        # los 7 días que terminan el 2-jul (26-jun al 2-jul): 0,2 + 0,2 + 0,4 + 0,6
])
def test_x2_entra_al_dia_siguiente_y_cuenta_su_antiguedad(hora, score, media, antiguedad):
    fila = tabla(velas()).loc[hora]
    if score is None:
        assert fila[e.COLUMNAS_X2].isna().all()
    else:
        assert fila['x2_score'] == pytest.approx(score)
        assert fila['x2_score_cross'] == pytest.approx(score / 2)
        assert fila['x2_score_media_7d'] == pytest.approx(media)
        assert fila['x2_antiguedad_dias'] == antiguedad


def test_sin_historial_de_x2_las_columnas_quedan_vacias():
    t = e.tabla_estado('TSLA', velas(), X2)
    assert t[e.COLUMNAS_HISTORIA_X2].isna().all().all()
    assert t[e.COLUMNAS_X2].isna().all().all()


# ─── Historia de X2 (`[X5V5-O1]`) ──────────────────────────────────────────────────────────────

def test_la_historia_entra_al_dia_siguiente_y_envejece():
    d = diaria('2026-06-19', 3)                 # hay dato del 19, 20 y 21 de junio
    t = tabla(velas(), historia_x2=d)           # velas desde el 20
    assert t.loc['2026-06-20 23:00', 'x2_mcap'] == 0 and t.loc['2026-06-20 23:00', 'x2_mcap_dias'] == 1
    assert t.loc['2026-06-21 00:00', 'x2_mcap'] == 1
    assert t.loc['2026-06-25 00:00', 'x2_mcap'] == 2 and t.loc['2026-06-25 00:00', 'x2_mcap_dias'] == 4


def test_momentum_sale_del_cierre_de_dias_terminados():
    h1 = velas()
    cierres = h1.set_index('DateTime')['Close'].resample('D').last()
    fila = tabla(h1).loc['2026-06-30 12:00']
    assert fila['x2_momentum_7d'] == pytest.approx((cierres['2026-06-29'] / cierres['2026-06-22'] - 1) * 100)
    assert fila['x2_momentum_7d_dias'] == 1


def test_cambiar_la_historia_desde_t_no_mueve_lo_anterior():
    d, otra = diaria(), diaria()
    otra.loc['2026-06-28':] *= 3
    a, b = tabla(velas(), historia_x2=d), tabla(velas(), historia_x2=otra)
    pd.testing.assert_frame_equal(a.loc[:'2026-06-28 23:00'], b.loc[:'2026-06-28 23:00'])
    assert a.loc['2026-06-29 00:00', 'x2_mcap'] != b.loc['2026-06-29 00:00', 'x2_mcap']


def test_volver_a_guardar_la_historia_no_cambia_lo_guardado(tmp_path, monkeypatch):
    monkeypatch.setattr(gc, 'CARPETA_FUNDAMENTALS', tmp_path)
    historia.guardar('BTCUSD', diaria(n=3))
    total = historia.guardar('BTCUSD', diaria(n=5) * 10)
    assert total['mcap'].tolist() == [0, 1, 2, 30, 40]


@pytest.mark.skipif(not (historia.ruta('BTCUSD').exists() and (gc.CARPETA_DATA / 'BTCUSD.parquet').exists()
                         and (gc.CARPETA_FUNDAMENTALS / 'x2_history.json').exists()),
                    reason='sin historia, velas o x2_history.json en esta máquina')
def test_la_historia_calza_con_el_x2_real():
    periodos = [p for p in e._leer_historial_x2('BTCUSD') if p['periodo_inicio'] <= '2026-11-19']
    real = pd.DataFrame([{k: np.nan if v is None else float(v) for k, v in p['raw'].items()} for p in periodos],
                        index=pd.to_datetime([p['periodo_inicio'] for p in periodos]))
    t = e.tabla_estado('BTCUSD')
    # X2 del día `d` calza con la fuente del día `d − 1` (fila `d` de S_t); fear_greed, con la del mismo `d` (`d + 1`).
    en_d = t.resample('D').first().reindex(real.index)
    en_d1 = t.resample('D').first().reindex(real.index + pd.Timedelta('1D')).set_axis(real.index)
    fg = pd.concat([real['fear_greed'], en_d1['x2_fear_greed']], axis=1).dropna()
    assert (fg.iloc[:, 0] == fg.iloc[:, 1]).mean() >= 0.95
    for metrica, tolerancia in (('mcap', 0.02), ('supply_ratio', 0.0001)):
        assert (en_d[f'x2_{metrica}'] / real[metrica] - 1).abs().dropna().quantile(0.9) <= tolerancia, metrica
    for metrica in ('momentum_7d', 'momentum_30d'):
        assert (en_d[f'x2_{metrica}'] - real[metrica]).abs().dropna().quantile(0.9) <= 2, metrica
    assert real['vol_mcap'].corr(en_d['x2_vol_mcap']) >= 0.8


# ─── Sin mirar el futuro ───────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize('k', [50, 150, 300])
def test_cortar_la_historia_en_t_da_las_mismas_filas(k):
    h1 = velas()
    pd.testing.assert_frame_equal(tabla(h1.iloc[:k + 1]), tabla(h1).iloc[:k + 1])


@pytest.mark.parametrize('k', [50, 150, 300])
def test_cambiar_precios_futuros_no_mueve_el_pasado(k):
    h1 = velas()
    otro = h1.copy()
    otro.loc[k + 1:, PRECIOS + ['Tick_Volume']] *= 1.3
    pd.testing.assert_frame_equal(tabla(h1).iloc[:k + 1], tabla(otro).iloc[:k + 1])
    assert not tabla(h1).iloc[k + 1:].equals(tabla(otro).iloc[k + 1:])


@pytest.mark.skipif(not (gc.CARPETA_DATA / 'BTCUSD.parquet').exists(), reason='sin Data/BTCUSD.parquet en esta máquina')
def test_con_datos_reales_de_btcusd_cortar_en_t_da_lo_mismo():
    h1 = pd.read_parquet(gc.CARPETA_DATA / 'BTCUSD.parquet').tail(2500).reset_index(drop=True)
    completa = e.tabla_estado('BTCUSD', h1)
    for k in (700, 1500, 2300):
        pd.testing.assert_frame_equal(e.tabla_estado('BTCUSD', h1.iloc[:k + 1]), completa.iloc[:k + 1])


def test_la_politica_del_motor_ve_solo_filas_de_velas_cerradas():
    h1 = velas(200)
    otro = h1.copy()
    otro.loc[120:, PRECIOS + ['Tick_Volume']] *= 1.2   # cambia desde la vela 120 en adelante
    vistos = {}
    for nombre, base in (('a', h1), ('b', otro)):
        sim = motor([50.0, 80.0], lambda est, n=nombre: vistos.setdefault(n, []).append(est.mercado),
                    mercado=tabla(base))
        sim.correr(base.set_index('DateTime')[PRECIOS])
    assert vistos['a'][0] is None
    # Las decisiones de las horas 0 a 120 ven filas hasta la vela 119, que no cambió.
    pd.testing.assert_frame_equal(pd.DataFrame(vistos['a'][1:121]), pd.DataFrame(vistos['b'][1:121]))
    assert vistos['a'][121]['Close'] != vistos['b'][121]['Close']
