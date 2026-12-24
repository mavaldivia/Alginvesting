"""
[X5V5-B4] H_0 de BTCUSD (X5/v5/hipotesis/BTCUSD/H000.py): pasa el revisor con los parámetros de la demo y, si ya se
corrió (resources/x5/v5/BTCUSD/H000/, fuera de git), la cuenta de la curva calza con la que se arma a mano desde las
compras y los cierres, y llega al mismo número que `estado.json` (la cuenta entera, `[X5V5-R1]`).

    conda run -n revenAI python -m pytest tests/test_x5v5_h000.py -q
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import config as gc  # noqa: E402
import X5V5_hipotesis as h  # noqa: E402

CORRIDA = gc.CARPETA_X5_V5 / 'BTCUSD' / 'H000'


def test_h000_pasa_el_revisor_con_los_parametros_de_la_demo():
    assert h.revisar('BTCUSD', 'H000') == []
    r = h.cargar('BTCUSD', 'H000').declaracion['reglas']
    assert (r['n']['inicial'], r['a']['inicial'], r['factor_b']['inicial'], r['perdida_max']['inicial'],
            r['delta_h']['inicial']) == (180, 3.0, 0.5, 250.0, 24.0)
    assert all(r[k]['rango'][0] == r[k]['rango'][1] for k in ('n', 'a', 'factor_b', 'perdida_max', 'delta_h'))
    assert r['d']['azar'] is False


@pytest.mark.skipif(not (CORRIDA / 'corrida.json').exists(), reason='H000 de BTCUSD no se ha corrido en este equipo')
def test_h000_cuenta_de_la_curva_calza_con_la_hecha_a_mano():
    curva = pd.read_parquet(CORRIDA / 'curva.parquet')
    eventos = pd.read_parquet(CORRIDA / 'eventos.parquet')
    ultima = curva.iloc[-1]
    compras, cierres = eventos[eventos.evento == 'compra'], eventos[eventos.evento == 'cierre']
    abiertas = compras[~compras.operacion.isin(cierres.operacion)]
    L = (curva.exposicion_usd / (curva.n_oa * curva.precio)).dropna().iloc[-1]   # unidades por compra

    saldo = 3000.0 + cierres.ganancia_usd.sum()
    flotante = ((ultima.precio - abiertas.precio) * L).sum()
    assert len(abiertas) == ultima.n_oa
    assert ultima.saldo == pytest.approx(saldo, abs=1e-6)
    assert ultima.flotante == pytest.approx(flotante, abs=1e-6)
    assert ultima.valor == pytest.approx(saldo + flotante, abs=1e-6)


@pytest.mark.skipif(not (CORRIDA / 'estado.json').exists(), reason='H000 de BTCUSD sigue en el formato anterior a [X5V5-R1] (sin estado.json)')
def test_h000_la_curva_entera_llega_al_resultado_que_cierra_el_simulador():
    import json
    estado = json.loads((CORRIDA / 'estado.json').read_text(encoding='utf-8'))
    curva = pd.read_parquet(CORRIDA / 'curva.parquet')
    assert curva.valor.iloc[-1] == pytest.approx(3000.0 + estado['resultado_usd'], abs=1e-6)
    assert estado['velas'] == len(curva)
