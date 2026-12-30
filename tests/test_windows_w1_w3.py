"""`scripts/windows/w1_w3.py` con un MT5 simulado y las velas de `Data/`."""

import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts' / 'windows'))

import config as gc  # noqa: E402
import w1_w3  # noqa: E402
from test_x1_hipotesis import MT5ConVelas, velas_de  # noqa: E402


def test_arma_el_zip_sin_enviar_ordenes(tmp_path, monkeypatch):
    velas = velas_de('BTCUSD')
    velas.to_parquet(tmp_path / 'BTCUSD.parquet')
    monkeypatch.setattr(gc, 'CARPETA_DATA', tmp_path)
    monkeypatch.setattr(gc, 'CARPETA_ESTADO_X1_HIP', tmp_path / 'estado')
    mt5 = MT5ConVelas(velas)
    mt5.i = len(velas) - 1
    mt5.precios = {'BTCUSD': float(velas['Close'].iloc[-1])}
    mt5.posiciones[7] = {'ticket': 7, 'symbol': 'BTCUSD', 'volume': 0.01, 'price_open': mt5.precios['BTCUSD'] + 1e6,
                         'sl': 0, 'comment': 'P0=1.0'}
    w1_w3.empaquetar(tmp_path / 'z.zip', ['BTCUSD'], mt5)
    with zipfile.ZipFile(tmp_path / 'z.zip') as z:
        chequeo = z.read('chequeo.txt').decode()
        assert 'BTCUSD H1: última vela' in z.read('info.txt').decode()
    assert 'hipótesis H' in chequeo and 'cupo' in chequeo and 'SE CERRARÍA AL PARTIR' in chequeo and 'FALLA' not in chequeo, chequeo
    assert not mt5.registro and not (tmp_path / 'estado').exists()
