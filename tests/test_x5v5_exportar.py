"""
Exportación de la mejor hipótesis (`[X5V5-W2]`). La comparación con las corridas de verdad se hace en el Mac con
`python scripts/X5V5_exportar.py --verificar`.
"""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import config as gc  # noqa: E402
import X5V5_exportar as exp  # noqa: E402


@pytest.mark.parametrize('activo', gc.VALORES + ['ANT'] if 'ANT' not in gc.VALORES else gc.VALORES)
def test_lo_exportado_en_git_carga_con_su_huella(activo):
    exportado, cargada, valores = exp.cargar(activo)
    assert cargada.id == exportado['hipotesis'] and cargada.huella == exportado['huella']
    assert isinstance(valores.n, int)


def test_una_hipotesis_cambiada_no_se_usa(tmp_path):
    exportado = json.loads(exp.ruta_de('BTCUSD').read_text(encoding='utf-8'))
    exportado['huella'] = '0' * 16
    exp.ruta_de('BTCUSD', tmp_path).write_text(json.dumps(exportado), encoding='utf-8')
    with pytest.raises(exp.SinExportado):
        exp.cargar('BTCUSD', tmp_path)
