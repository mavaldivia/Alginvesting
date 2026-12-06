"""
X1 elimina las OE (buy limit) de activos que no están en VALORES (OE > O0) y no toca nada más de esos activos.

    conda run -n revenAI python -m pytest tests -q
"""

import test_reglas_ordenes as t1
import test_x4_v4_contra_x1 as paridad
from mt5_simulado import MT5Simulado

AJENO = 'EURUSD'


class ConOrdenesAjenas(MT5Simulado):
    """Cuenta con dos buy limit, una venta pendiente y una posición de un activo fuera de VALORES."""

    def __init__(self):
        super().__init__()
        self.precios[AJENO] = 1.10
        for ticket, precio, tipo in [(9001, 1.05, self.ORDER_TYPE_BUY_LIMIT), (9002, 1.04, self.ORDER_TYPE_BUY_LIMIT),
                                     (9003, 1.20, self.ORDER_TYPE_SELL)]:
            self.ordenes[ticket] = {'ticket': ticket, 'symbol': AJENO, 'price_open': precio, 'volume_initial': 0.01,
                                    'comment': f'P0={precio}', 'type': tipo, 'position_id': 0}
        self.posiciones[9004] = {'ticket': 9004, 'symbol': AJENO, 'volume': 0.01, 'price_open': 1.08, 'sl': 0,
                                 'comment': 'P0=1.08'}


def test_elimina_solo_las_oe_de_activos_fuera_de_valores(tmp_path, monkeypatch):
    esc = {**paridad.crear_escenario(0), 'valores': ['BTCUSD']}
    with monkeypatch.context() as m:
        m.setattr(t1, 'MT5Simulado', ConOrdenesAjenas)
        x1 = t1.correr_x1(esc, tmp_path, m)

    canceladas = [r for r in x1.registro if r[1] == 'cancelar' and r[2] == AJENO]
    assert sorted(r[3] for r in canceladas) == [1.04, 1.05]
    assert {t for t, o in x1.ordenes.items() if o['symbol'] == AJENO} == {9003}, 'solo la venta pendiente debía quedar'
    assert 9004 in x1.posiciones, 'las OA del activo ajeno no se tocan'
    assert all(r[0] == 0 for r in canceladas), 'se eliminan en el primer ciclo, no después'
