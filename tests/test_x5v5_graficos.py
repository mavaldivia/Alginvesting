"""
[X5V5-B3, ampliado] Gráficos de cada componente por hipótesis (scripts/X5V5_graficos.py).

Corridas guardadas a mano (curva y corrida.json) con el resultado conocido: los gráficos salen, cada componente por
separado, con los datos que dicen los archivos, y un componente nuevo en `COMPONENTES` aparece solo.

    conda run -n revenAI python -m pytest tests/test_x5v5_graficos.py -q
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5V5_graficos as gr  # noqa: E402
import X5V5_metricas as mt  # noqa: E402


@pytest.fixture(autouse=True)
def sin_minimo_de_compras(monkeypatch):
    """Las cuentas de estas pruebas no tienen compras: el mínimo de compras al año (`[X5V5-F16]`) se prueba aparte."""
    monkeypatch.setattr(mt, 'MIN_COMPRAS_ANIO', 0)


def guardar(raiz: Path, hipotesis: str, valores, activo='BTCUSD') -> None:
    """Una corrida con la forma de lo que deja `X5V5_correr`, solo lo que leen las métricas y los gráficos."""
    carpeta = raiz / activo / hipotesis
    carpeta.mkdir(parents=True)
    valores = np.asarray(valores, float)
    ts = pd.date_range('2022-01-01', periods=len(valores), freq='h')
    pd.DataFrame({'ts': ts, 'valor': valores, 'n_oa': 1, 'perdida_max': 250.0}).to_parquet(carpeta / 'curva.parquet')
    pd.DataFrame({'ts': ts[:1], 'evento': ['compra']}).to_parquet(carpeta / 'eventos.parquet')
    (carpeta / 'corrida.json').write_text(json.dumps(
        {'activo': activo, 'partida': {'capital': 3000.0, 'nivel_riesgo': 10}, 'ts_quemado': None}), encoding='utf-8')


@pytest.fixture
def salida(tmp_path) -> Path:
    t = np.arange(24 * 40)
    guardar(tmp_path, 'H000', 3000 + 2 * t - 600 * (t > 600) * (t < 800))     # sube, con una caída de ~20 %
    guardar(tmp_path, 'H001', 3000 + 1 * t)                                      # sube menos, sin caída
    guardar(tmp_path, 'H002', 3000 + 0.5 * t - 1500 * (t > 300))                 # peor que H001 en las dos medidas
    return tmp_path


def test_salen_un_grafico_por_componente_un_plano_y_el_csv_con_los_datos(salida):
    rutas = gr.graficar('BTCUSD', salida)
    nombres = sorted(p.name for p in rutas)
    assert nombres == ['componentes.csv', 'peor_caida.png', 'plano_valor_final_peor_caida.png', 'valor_final.png']
    assert all(p.exists() and p.stat().st_size > 5_000 for p in rutas if p.suffix == '.png')
    assert all(p.parent == salida / 'BTCUSD' / 'graficos' for p in rutas)


def test_el_csv_trae_cada_componente_por_separado_y_la_frontera(salida):
    gr.graficar('BTCUSD', salida)
    csv = pd.read_csv(salida / 'BTCUSD' / 'graficos' / 'componentes.csv', index_col='hipotesis')
    m = mt.historial('BTCUSD', salida)
    assert list(csv.index) == ['H000', 'H001', 'H002']
    for h in csv.index:
        assert csv.loc[h, 'valor_final'] == pytest.approx(m[h]['valor_final'])
        assert csv.loc[h, 'peor_caida'] == pytest.approx(m[h]['peor_caida'])
    assert csv['en_frontera'].tolist() == [True, True, False]
    assert csv.loc['H001', 'peor_caida'] == 0 and csv.loc['H000', 'peor_caida'] > 0.1


def test_con_un_componente_nuevo_salen_su_grafico_y_sus_planos(salida, monkeypatch):
    nuevo = mt.Componente('Máximo de OA', 'OA', 'min', lambda cv, capital: cv.set_index('ts')['valor'] * 0 + 1)
    monkeypatch.setitem(mt.COMPONENTES, 'max_oa', nuevo)
    nombres = sorted(p.name for p in gr.graficar('BTCUSD', salida))
    assert 'max_oa.png' in nombres
    assert {'plano_valor_final_peor_caida.png', 'plano_valor_final_max_oa.png', 'plano_peor_caida_max_oa.png'} <= set(nombres)


def test_no_se_abre_el_reservado(salida, monkeypatch):
    (salida / 'BTCUSD' / 'H000' / 'reservado').mkdir()
    abiertos = []
    original = pd.read_parquet
    monkeypatch.setattr(pd, 'read_parquet', lambda ruta, *a, **k: (abiertos.append(Path(ruta)), original(ruta, *a, **k))[1])
    gr.graficar('BTCUSD', salida)
    assert abiertos and all('reservado' not in p.parts for p in abiertos)


def test_sin_corridas_no_hay_nada_que_graficar(tmp_path, capsys):
    assert gr.graficar('BTCUSD', tmp_path) == []
    assert gr.main(['--destino', str(tmp_path)]) == 0 and 'no hay corridas' in capsys.readouterr().out
    assert gr.main(['--criterio', '7', '--destino', str(tmp_path)]) == 1


def test_el_color_sigue_a_la_hipotesis_y_pasada_la_octava_es_gris():
    assert gr.color_de('H000') == gr.SERIES[0] and gr.color_de('H007') == gr.SERIES[7]
    assert gr.color_de('H008') == gr.GRIS and gr.color_de('sin_numero') == gr.GRIS


def test_los_nombres_al_final_de_la_linea_no_se_pisan():
    pos = gr._separar({'a': 100.0, 'b': 101.0, 'c': 130.0}, 10.0)
    assert pos == {'a': 100.0, 'b': 110.0, 'c': 130.0}


def test_con_solo_algunas_hipotesis_salen_esas_y_la_frontera_se_calcula_con_todas(salida):
    gr.graficar('BTCUSD', salida, solo=['H000', 'H002'])
    csv = pd.read_csv(salida / 'BTCUSD' / 'graficos' / 'componentes.csv', index_col='hipotesis')
    assert list(csv.index) == ['H000', 'H001', 'H002'], 'el CSV trae todas'


def test_pedir_una_hipotesis_que_no_existe_avisa(salida):
    with pytest.raises(SystemExit, match='H009'):
        gr.graficar('BTCUSD', salida, solo=['H000', 'H009'])
