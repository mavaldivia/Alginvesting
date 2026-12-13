"""
Guardado, reanudación y lotes del recolector de X5 v4 (scripts/X5V4_recolectar.py), sobre velas H1 sintéticas.

    conda run -n revenAI python -m pytest tests -q
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5_sampleo_config as cfg  # noqa: E402
import X5V4_recolectar as rec  # noqa: E402
import X5V4_sampleo as s  # noqa: E402

SEMILLA = 7
T_DIAS = 20
K = 2


@pytest.fixture(scope='module')
def velas():
    rng = np.random.default_rng(0)
    n = 24 * 365 * 2
    cierre = 20000 * np.exp(np.cumsum(rng.normal(0, 0.004, n)))
    apertura = np.concatenate([[20000.0], cierre[:-1]])
    alto = np.maximum(apertura, cierre) * (1 + rng.uniform(0, 0.003, n))
    bajo = np.minimum(apertura, cierre) * (1 - rng.uniform(0, 0.003, n))
    return pd.DataFrame({'Open': apertura, 'High': alto, 'Low': bajo, 'Close': cierre},
                        index=pd.date_range('2022-01-01', periods=n, freq='h'))


@pytest.fixture(autouse=True)
def sampleo_corto(monkeypatch):
    monkeypatch.setattr(cfg, 'T_DIAS', T_DIAS)
    monkeypatch.setattr(cfg, 'N_RANGO', (10, 15))
    monkeypatch.setattr(cfg, 'K_CONFIGS', K)


def correr(destino, velas, n, lote=2, semilla=SEMILLA):
    return rec.ejecutar(destino, 'BTCUSD', semilla, n, lote, datos=(velas, None), version='test')


CLAVES = {'iteraciones': ['id'], 'configs': ['id', 'config'], 'soportes': ['id', 'config', 'soporte']}


def tabla(carpeta, nombre):
    return pd.read_parquet(carpeta / nombre).sort_values(CLAVES[nombre]).reset_index(drop=True)


def test_guarda_las_tres_tablas_con_lo_necesario(velas, tmp_path):
    carpeta = correr(tmp_path, velas, 4)
    iteraciones, configs, soportes = (tabla(carpeta, t) for t in ('iteraciones', 'configs', 'soportes'))
    assert list(iteraciones['id']) == [0, 1, 2, 3]
    assert len(configs) == 4 * K and len(soportes) == K * iteraciones['n'].sum()
    assert (iteraciones['T_dias'] == T_DIAS).all() and (iteraciones['version'] == 'test').all()
    assert all(len(x) == n for x, n in zip(iteraciones['soportes'], iteraciones['n']))

    for _, fila in configs.iterrows():
        curva = np.asarray(fila['curva_valor'])
        assert len(curva) == T_DIAS and not np.isnan(curva).any()
        assert curva[-1] - cfg.CAPITAL == pytest.approx(fila['resultado_usd'])
        assert fila['valor_min_usd'] <= curva.min() + 1e-9 and fila['caida_max_usd'] >= 0
        mios = soportes[(soportes['id'] == fila['id']) & (soportes['config'] == fila['config'])]
        assert mios['cerrado_usd'].sum() == pytest.approx(fila['cerrado_usd'])
        assert mios['abierto_usd'].sum() == pytest.approx(fila['abierto_usd'])
        assert mios['compras'].sum() == fila['n_compras'] and fila['n_cierres'] <= fila['n_compras']

    it = iteraciones.iloc[0]
    primeros = soportes[(soportes['id'] == 0) & (soportes['config'] == 0)]
    np.testing.assert_allclose(primeros['distancia_t'], primeros['soporte'] / it['precio_t'] - 1)


def test_es_reproducible(velas, tmp_path):
    a, b = correr(tmp_path / 'a', velas, 4), correr(tmp_path / 'b', velas, 4, lote=3)
    for nombre in rec.TABLAS:
        pd.testing.assert_frame_equal(tabla(a, nombre), tabla(b, nombre))


def test_reanudar_no_repite_lotes_y_equivale_a_una_corrida_entera(velas, tmp_path):
    carpeta = correr(tmp_path / 'poco', velas, 4)
    hechos = {p.name: p.stat().st_mtime_ns for p in (carpeta / 'configs').glob('lote_*')}
    assert rec.lotes_hechos(carpeta) == [(0, 2), (2, 4)]

    correr(tmp_path / 'poco', velas, 6)  # agrega el lote 4-6 sin tocar los anteriores
    assert rec.lotes_hechos(carpeta) == [(0, 2), (2, 4), (4, 6)]
    assert all(p.stat().st_mtime_ns == hechos[p.name] for p in (carpeta / 'configs').glob('lote_*') if p.name in hechos)

    entera = correr(tmp_path / 'entera', velas, 6)
    for nombre in rec.TABLAS:
        pd.testing.assert_frame_equal(tabla(carpeta, nombre), tabla(entera, nombre))


def test_un_corte_a_medio_lote_no_deja_filas_a_medias_ni_repetidas(velas, tmp_path, monkeypatch):
    original = s.correr

    def falla_en_3(it, minutos):
        if it.id == 3:
            raise KeyboardInterrupt
        return original(it, minutos)

    monkeypatch.setattr(s, 'correr', falla_en_3)
    with pytest.raises(KeyboardInterrupt):
        correr(tmp_path, velas, 6)
    carpeta = tmp_path / f'BTCUSD_s{SEMILLA}'
    assert rec.lotes_hechos(carpeta) == [(0, 2)]  # el lote 2-4 murió con la iteración 3

    # Un lote que alcanzó a escribir `iteraciones` y `soportes` pero no `configs` no cuenta y se rehace sin duplicar.
    for t in ('iteraciones', 'soportes'):
        (carpeta / t / 'lote_0000002_0000004.parquet').write_bytes(b'basura')
    (carpeta / 'configs' / '.lote_0000002_0000004.parquet.tmp').write_bytes(b'basura')
    monkeypatch.setattr(s, 'correr', original)
    correr(tmp_path, velas, 6)

    assert rec.lotes_hechos(carpeta) == [(0, 2), (2, 4), (4, 6)]
    assert not [p for t in rec.TABLAS for p in (carpeta / t).glob('.*')]
    assert tabla(carpeta, 'iteraciones')['id'].tolist() == list(range(6))
    entera = correr(tmp_path / 'entera', velas, 6)
    for nombre in rec.TABLAS:
        pd.testing.assert_frame_equal(tabla(carpeta, nombre), tabla(entera, nombre))


def test_cambiar_el_sampleo_entre_corridas_corta(velas, tmp_path, monkeypatch):
    correr(tmp_path, velas, 2)
    monkeypatch.setattr(cfg, 'A_RANGO', (2.0, 9.0))
    with pytest.raises(ValueError, match='sampleo_config'):
        correr(tmp_path, velas, 4)


def test_el_manifiesto_guarda_los_rangos_del_activo(tmp_path):
    for activo in ('BTCUSD', 'ETHUSD', 'TSLA'):
        carpeta = tmp_path / activo
        rec.abrir_corrida(carpeta, activo, SEMILLA)
        guardado = json.loads((carpeta / 'manifiesto.json').read_text())['sampleo_config']
        assert guardado == json.loads(json.dumps(cfg.de_activo(activo)))
    assert guardado['A_RANGO'] == list(cfg.POR_ACTIVO['TSLA']['A_RANGO']) and 'POR_ACTIVO' not in guardado


def test_pendientes_parte_en_lotes_y_salta_lo_hecho():
    assert rec.pendientes(7, [], 3) == [(0, 3), (3, 6), (6, 7)]
    assert rec.pendientes(10, [(0, 4), (6, 8)], 3) == [(4, 6), (8, 10)]
    assert rec.pendientes(5, [(0, 5)], 3) == []
    assert rec.pendientes(3, [(0, 8)], 3) == []


def test_curva_diaria_toma_el_ultimo_valor_de_cada_dia_y_arrastra_los_dias_sin_velas():
    t2 = pd.Timestamp('2024-01-01 06:00')
    ts = [t2, t2 + pd.Timedelta(hours=10), t2 + pd.Timedelta(hours=23), t2 + pd.Timedelta(hours=24 * 3 + 1)]
    curva = pd.DataFrame({'ts': ts, 'valor': [1.0, 2.0, 3.0, 9.0]})
    assert rec.curva_diaria(curva, t2, 5) == [3.0, 3.0, 3.0, 9.0, 9.0]
