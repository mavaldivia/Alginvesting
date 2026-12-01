"""
[X5V4-F2] El cierre por pérdida máxima vende el volumen de la posición, no el lote de config.py.

    conda run -n revenAI python -m pytest tests -q
"""

import importlib.util
import sys
from pathlib import Path

SCRIPTS = Path(__file__).parent.parent / 'scripts'
sys.path.insert(0, str(SCRIPTS))

import config  # noqa: E402
from mt5_simulado import MT5Simulado  # noqa: E402

VALOR = 'BTCUSD'


class BrokerQueAnotaPedidos(MT5Simulado):
    def __init__(self):
        super().__init__()
        self.pedidos = []

    def order_send(self, request):
        self.pedidos.append(request)
        return super().order_send(request)


def cargar_x1(broker, monkeypatch):
    monkeypatch.setitem(sys.modules, 'MetaTrader5', broker)
    spec = importlib.util.spec_from_file_location('X1_bajo_prueba', SCRIPTS / 'X1_trading.py')
    x1 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(x1)
    return x1


def test_cierra_con_el_volumen_de_la_posicion_aunque_el_lote_de_config_cambie(monkeypatch):
    broker = BrokerQueAnotaPedidos()
    x1 = cargar_x1(broker, monkeypatch)
    minimo, units, perdida_max = config.MIN_LOTAJES[VALOR], config.UNITS[VALOR], config.PERDIDA_MAX[VALOR]
    volumen = config.LOTAJES[VALOR] * 2  # la posición se creó con otro lote que el vigente en config.py
    apertura = 60000.0
    broker.posiciones[1] = {'ticket': 1, 'symbol': VALOR, 'volume': volumen, 'price_open': apertura, 'sl': 0,
                            'comment': ''}
    broker.precios[VALOR] = apertura - 2 * perdida_max / (minimo * units)

    x1.controlar_perdida_max(list(broker.positions_get(symbol=VALOR)), VALOR, perdida_max)

    cierres = [p for p in broker.pedidos if p['action'] == broker.TRADE_ACTION_DEAL]
    assert [(p['position'], p['volume']) for p in cierres] == [(1, volumen)]
    assert not broker.posiciones
