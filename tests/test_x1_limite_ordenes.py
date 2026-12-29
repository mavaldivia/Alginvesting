"""
[X5V4-F5] Límite de órdenes de la cuenta en X1: al chocar con el límite no se cancela una OE para poner otra más lejana.

Loop real de X1 contra el simulador, con un bróker que rechaza (retcode 10040) toda OE nueva cuando ya hay `LIMITE`
entre órdenes y posiciones. Precio fijo en 60.000 y soportes cada 1.000 (el caso del documento `x5v4_reglas_ordenes.md`).

    conda run -n revenAI python -m pytest tests -q
"""

import sys
from types import SimpleNamespace

import test_reglas_ordenes as t1
from config import soporte_de_orden
from mt5_simulado import MT5Simulado

LIMITE = 5
PRECIO = 60000.0
TODOS = [float(p) for p in range(50000, 60000, 1000)]
CERCANOS = sorted(TODOS, reverse=True)[:LIMITE]


class BrokerConLimite(MT5Simulado):
    def order_send(self, request):
        if request['action'] == self.TRADE_ACTION_PENDING and len(self.ordenes) + len(self.posiciones) >= LIMITE:
            return SimpleNamespace(retcode=10040, _asdict=lambda: {'comment': 'Too many orders'})
        return super().order_send(request)


def escenario(soportes_por_ciclo) -> dict:
    params = {'A': 3.0, 'B': 1.5, 'PM': 1000.0, 'MIN': 0.01, 'UNITS': 1, 'LOTE': 0.01, 'N': len(TODOS)}
    ciclos = [(PRECIO, soportes_por_ciclo(i)) for i in range(t1.CICLOS)]
    return {'valores': ['BTCUSD'], 'params': {'BTCUSD': params}, 'ciclos': {'BTCUSD': ciclos}}


def oe_finales(broker) -> list:
    return sorted((soporte_de_orden(o) for o in broker.orders_get()), reverse=True)


def correr(esc, tmp_path, monkeypatch):
    with monkeypatch.context() as m:
        m.setattr(t1, 'MT5Simulado', BrokerConLimite)
        return t1.correr_x1(esc, tmp_path, m)


def test_con_limite_x1_no_cancela_una_oe_para_poner_otra_mas_lejana(tmp_path, monkeypatch):
    broker = correr(escenario(lambda i: list(TODOS)), tmp_path, monkeypatch)
    assert oe_finales(broker) == CERCANOS
    assert not [r for r in broker.registro if r[1] == 'cancelar']


def test_con_limite_x1_cancela_la_mas_lejana_para_poner_una_mas_cercana(tmp_path, monkeypatch):
    # Parte con los 5 soportes más lejanos (la cuenta queda en el límite) y desde el ciclo 50 llegan los cercanos.
    lejanos = TODOS[:LIMITE]
    broker = correr(escenario(lambda i: lejanos if i < 50 else list(TODOS)), tmp_path, monkeypatch)
    assert oe_finales(broker) == CERCANOS
    assert [r for r in broker.registro if r[1] == 'cancelar']


def test_con_limite_x1_no_libera_oe_de_un_activo_con_la_sesion_cerrada(monkeypatch):
    # Con ticks frescos pero rechazado con `session closed`: cancelar su OE lo dejaría sin poder reponerla.
    broker = MT5Simulado()
    monkeypatch.setitem(sys.modules, 'MetaTrader5', broker)  # no existe en Mac
    import X1_trading as x1

    broker.precios['TSLA'] = 370.0
    broker.order_send({'action': broker.TRADE_ACTION_PENDING, 'symbol': 'TSLA', 'price': 100.0, 'volume': 0.01,
                       'type': broker.ORDER_TYPE_BUY_LIMIT, 'comment': 'P0=100.0'})
    monkeypatch.setattr(x1, 'mt5', broker)
    monkeypatch.setattr(x1, 'mercado_abierto', lambda valor: True)

    monkeypatch.setitem(x1._mercado_cerrado_notificado, 'TSLA', True)
    assert x1.liberar_orden_lejana({}, 0.0) is None and len(broker.orders_get()) == 1

    monkeypatch.setitem(x1._mercado_cerrado_notificado, 'TSLA', False)
    assert x1.liberar_orden_lejana({}, 0.0) == ('TSLA', 100.0) and not broker.orders_get()
