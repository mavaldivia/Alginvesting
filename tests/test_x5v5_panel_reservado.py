"""
[X5V5-C2] Curva del tramo reservado para el panel (scripts/X5V5_panel_reservado.py).

Corridas guardadas a mano con su carpeta `reservado/`: la curva sale continua con el aprendizaje, la caída cuenta el máximo
que la cuenta ya había alcanzado, y el script del aprendizaje sigue sin abrir `reservado/`.

    conda run -n revenAI python -m pytest tests/test_x5v5_panel_reservado.py -q
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5V5_metricas as mt  # noqa: E402
import X5V5_panel as pn  # noqa: E402
import X5V5_panel_reservado as pr  # noqa: E402
from test_x5v5_panel import HORAS, guardar  # noqa: E402

HORAS_RESERVADO = 24 * 10


def con_reservado(raiz: Path, hipotesis: str, valores) -> None:
    """Agrega `reservado/curva.parquet` a una corrida guardada: sigue la cuenta después de la última hora del aprendizaje."""
    ultimo = pd.read_parquet(raiz / 'BTCUSD' / hipotesis / 'curva.parquet')['ts'].iloc[-1]
    valores = np.asarray(valores, float)
    carpeta = raiz / 'BTCUSD' / hipotesis / 'reservado'
    carpeta.mkdir()
    ts = pd.date_range(ultimo + pd.Timedelta(hours=1), periods=len(valores), freq='h')
    pd.DataFrame({'ts': ts, 'valor': valores, 'n_oa': 1, 'perdida_max': 250.0}).to_parquet(carpeta / 'curva.parquet')


@pytest.fixture
def origen(tmp_path) -> Path:
    t = np.arange(HORAS)
    guardar(tmp_path, 'H000', 3000 + t)                       # sube hasta 3959 al cierre del aprendizaje
    con_reservado(tmp_path, 'H000', 3959 - 2 * np.arange(1, HORAS_RESERVADO + 1))   # y en el reservado cae
    guardar(tmp_path, 'H001', 3000 + 2 * t)                   # sin carpeta reservado (corrida vieja)
    return tmp_path


def leer(salida: Path) -> list:
    return json.loads((salida / 'datos' / 'reservado.json').read_text(encoding='utf-8'))


def test_solo_salen_las_hipotesis_con_reservado_y_nada_mas_se_escribe(origen, tmp_path):
    salida = tmp_path / 'panel'
    rutas = pr.armar_reservado(origen, salida=salida)
    assert [r.name for r in rutas] == ['reservado.json']
    assert [f['hipotesis'] for f in leer(salida)] == ['H000']
    assert sorted(p.name for p in (salida / 'datos').iterdir()) == ['reservado.json']


def test_la_linea_parte_en_el_ultimo_dia_del_aprendizaje_y_llega_al_corte(origen, tmp_path):
    salida = tmp_path / 'panel'
    pr.armar_reservado(origen, salida=salida)
    fila = leer(salida)[0]
    assert fila['desde'] == '2022-02-09'                                     # 40 días desde el 2022-01-01
    assert fila['valor_final'][0] == pytest.approx(3959.0)                   # el mismo valor que cierra el aprendizaje
    assert len(fila['valor_final']) == 1 + 10                                # ese día más los 10 del reservado
    assert fila['valor_final'][-1] == pytest.approx(3959 - 2 * HORAS_RESERVADO)


def test_la_caida_sigue_contando_el_maximo_del_aprendizaje(origen, tmp_path):
    salida = tmp_path / 'panel'
    pr.armar_reservado(origen, salida=salida)
    fila = leer(salida)[0]
    assert fila['peor_caida'][0] == 0
    esperado = 1 - (3959 - 2 * HORAS_RESERVADO) / 3959          # contra 3959, no contra el primer valor del reservado
    assert fila['peor_caida'][-1] == pytest.approx(esperado, abs=1e-4)
    assert esperado > 0.1


def test_el_resumen_del_tramo_trae_la_ganancia_desde_que_parte_y_el_drawdown_contra_toda_la_cuenta(origen, tmp_path):
    salida = tmp_path / 'panel'
    pr.armar_reservado(origen, salida=salida)
    fila = leer(salida)[0]
    assert fila['valor_inicio'] == pytest.approx(3959.0) and fila['valor_fin'] == pytest.approx(3959 - 2 * HORAS_RESERVADO)
    assert fila['ganancia_usd'] == pytest.approx(-480.0)
    assert fila['ganancia'] == pytest.approx(-480.0 / 3959.0)
    assert fila['drawdown_max'] == pytest.approx(480.0 / 3959.0)


def test_el_drawdown_del_tramo_cuenta_el_maximo_de_antes_del_corte_aunque_el_tramo_termine_en_ganancia(origen, tmp_path):
    # Sube a 5.000, baja a 4.000 antes del corte; en el tramo sube de 4.001 a 4.500: gana 500 y aun así su drawdown es 20 %.
    t = np.arange(HORAS)
    guardar(origen, 'H003', np.where(t <= 480, 3000 + 2000 * t / 480, 5000 - 1000 * (t - 480) / (HORAS - 1 - 480)))
    con_reservado(origen, 'H003', np.linspace(4001, 4500, HORAS_RESERVADO))
    salida = tmp_path / 'panel'
    pr.armar_reservado(origen, salida=salida)
    fila = next(f for f in leer(salida) if f['hipotesis'] == 'H003')
    assert fila['valor_inicio'] == pytest.approx(4000.0) and fila['valor_fin'] == pytest.approx(4500.0)
    assert fila['ganancia_usd'] == pytest.approx(500.0) and fila['ganancia'] == pytest.approx(0.125)
    assert fila['drawdown_max'] == pytest.approx(1 - 4001 / 5000)


def test_un_componente_nuevo_tambien_sale_en_el_reservado(origen, tmp_path, monkeypatch):
    nuevo = mt.Componente('Máximo de OA', 'OA', 'min', lambda cv, capital: cv.set_index('ts')['valor'] * 0 + 1)
    monkeypatch.setitem(mt.COMPONENTES, 'max_oa', nuevo)
    salida = tmp_path / 'panel'
    pr.armar_reservado(origen, salida=salida)
    assert len(leer(salida)[0]['max_oa']) == len(leer(salida)[0]['valor_final'])


def test_el_script_del_aprendizaje_no_abre_reservado_y_este_si(origen, tmp_path, monkeypatch):
    abiertos = []
    original = pd.read_parquet
    monkeypatch.setattr(pd, 'read_parquet', lambda ruta, *a, **k: (abiertos.append(Path(ruta)), original(ruta, *a, **k))[1])
    pn.armar(origen, salida=tmp_path / 'a')
    assert abiertos and all('reservado' not in p.parts for p in abiertos)
    abiertos.clear()
    pr.armar_reservado(origen, salida=tmp_path / 'b')
    assert any('reservado' in p.parts for p in abiertos)


def test_se_publica_aparte_del_aprendizaje(origen, tmp_path, capsys):
    salida = tmp_path / 'panel'
    assert pr.main(['--origen', str(origen), '--salida', str(salida)]) == 0
    texto = capsys.readouterr().out
    assert '"as": "datos/reservado.json"' in texto and 'datos/curvas.json' not in texto
    assert pr.main(['publicado', '--version', 'v1', '--salida', str(salida)]) == 0
    assert (salida / 'publicacion_reservado.json').exists() and not (salida / 'publicacion.json').exists()
    assert pn.pendientes(pr.archivos_reservado(salida), salida / 'publicacion_reservado.json') == []


def test_una_corrida_con_reservado_ilegible_no_frena_a_las_demas(origen, tmp_path, capsys):
    t = np.arange(HORAS)
    guardar(origen, 'H002', 3000 + 3 * t)
    (origen / 'BTCUSD' / 'H002' / 'reservado').mkdir()
    (origen / 'BTCUSD' / 'H002' / 'reservado' / 'curva.parquet').write_text('no es parquet', encoding='utf-8')
    salida = tmp_path / 'panel'
    pr.armar_reservado(origen, salida=salida)
    assert [f['hipotesis'] for f in leer(salida)] == ['H000']
    assert 'AVISO BTCUSD H002' in capsys.readouterr().err


def test_sin_ningun_reservado_no_escribe_nada(tmp_path):
    guardar(tmp_path, 'H000', 3000 + np.arange(HORAS))
    assert pr.armar_reservado(tmp_path, salida=tmp_path / 'panel') == []
    assert not (tmp_path / 'panel').exists()
