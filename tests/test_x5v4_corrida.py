"""[X5V4-F4d] Tramos y carpetas de los análisis de X5 v4 (`X5/verificaciones_v4/X5V4_corrida.py`)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'X5' / 'verificaciones_v4'))
import X5V4_corrida as co  # noqa: E402


def test_rangos_de_btcusd_s0_dan_los_tramos_publicados():
    t = co.tramos({'TOPE_RANGO': [0.5, 1.0], 'PERDIDA_MAX_RANGO': [100.0, 300.0]})
    assert t.tope_cortes == [0.499, 0.6, 0.7, 0.8, 0.9, 1.0]
    assert t.tope_medios == [0.55, 0.65, 0.75, 0.85, 0.95]
    assert t.pm_cortes == [99, 167, 233, 300]
    assert t.pm_medios == [133.5, 200.0, 266.5]


@pytest.mark.parametrize('pm', [[150.0, 400.0], [70.0, 190.0], [75.0, 200.0]])
def test_rangos_anchos_no_dejan_valores_fuera_de_un_tramo(pm):
    t = co.tramos({'TOPE_RANGO': [0.5, 4.0], 'PERDIDA_MAX_RANGO': pm})
    assert t.tope_max == 4.0 and len(t.tope_medios) == len(t.tope_cortes) - 1
    assert not pd.isna(pd.cut(np.linspace(0.5, 4.0, 500), t.tope_cortes, labels=False)).any()
    assert not pd.isna(pd.cut(np.linspace(*pm, 500), t.pm_cortes, labels=False)).any()


def test_btcusd_s0_escribe_donde_siempre_y_las_demas_en_subcarpeta():
    if not (Path(co.gc.CARPETA_X5_V4) / 'BTCUSD_s0' / 'manifiesto.json').exists():
        pytest.skip('sin corrida BTCUSD_s0')
    assert co.corrida([]).salida_c2 == co.SALIDAS / 'v4_c2'
    if (Path(co.gc.CARPETA_X5_V4) / 'ETHUSD_s0' / 'manifiesto.json').exists():
        assert co.corrida(['--activo', 'ETHUSD']).salida_c2 == co.SALIDAS / 'v4_c2' / 'ETHUSD_s0'
