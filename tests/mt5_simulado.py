"""
MetaTrader5 simulado, solo con lo que usa X1. Se instala como `sys.modules['MetaTrader5']`.

Bróker mínimo sin spread: una OE pasa a OA cuando el precio la toca (si salta bajo ella, se compra al precio nuevo) y
una OA pasa a OC cuando el precio toca su stop. `registro` guarda en orden todo lo enviado y todo lo ejecutado.
"""

from types import SimpleNamespace

from config import soporte_de_orden

COMENTARIO_MAX = 31   # MT5 real: order_send devuelve None con "Invalid comment argument" si el comentario es más largo


class MT5Simulado:
    TRADE_ACTION_DEAL, TRADE_ACTION_PENDING, TRADE_ACTION_SLTP, TRADE_ACTION_REMOVE = 1, 5, 6, 8
    ORDER_TYPE_SELL, ORDER_TYPE_BUY_LIMIT = 1, 2
    ORDER_TIME_GTC, ORDER_FILLING_FOK = 0, 0
    ORDER_STATE_CANCELED, ORDER_STATE_REJECTED, ORDER_STATE_EXPIRED = 2, 5, 6
    SYMBOL_TRADE_MODE_FULL, DEAL_ENTRY_OUT = 4, 1
    TRADE_RETCODE_DONE = 10009

    def __init__(self):
        self.precios = {}
        self.ordenes = {}
        self.posiciones = {}
        self.deals = {}
        self.registro = []
        self.ciclo = -1
        self.al_iniciar_ciclo = None
        self._ticket = 0
        self.balance = 3000.0
        self._ultimo_error = (1, 'ok')

    # ─── Mercado ──────────────────────────────────────────────────────────────

    def mover(self, valor: str, precio: float):
        self.precios[valor] = precio
        for t, p in list(self.posiciones.items()):
            if p['symbol'] == valor and p['sl'] and precio <= p['sl']:
                self._cerrar(t, p['sl'], 'stop_tocado')
        for t, o in list(self.ordenes.items()):
            if o['symbol'] == valor and precio <= o['price_open']:
                del self.ordenes[t]
                self.posiciones[t] = {'ticket': t, 'symbol': valor, 'volume': o['volume_initial'],
                                      'price_open': precio, 'sl': 0, 'comment': o['comment']}
                self._anotar('compra', self.posiciones[t], precio)

    def _anotar(self, accion: str, orden: dict, dato=None):
        self.registro.append((self.ciclo, accion, orden['symbol'], soporte_de_orden(SimpleNamespace(**orden)),
                              0 if dato is None else dato))

    def _cerrar(self, ticket: int, precio: float, accion: str):
        p = self.posiciones.pop(ticket)
        self.deals[ticket] = SimpleNamespace(entry=self.DEAL_ENTRY_OUT, price=precio,
                                             profit=(precio - p['price_open']) * p['volume'])
        self._anotar(accion, p, p['volume'])

    # ─── API de MetaTrader5 ───────────────────────────────────────────────────

    def initialize(self):
        return True

    def last_error(self):
        return self._ultimo_error

    def account_info(self):
        flotante = sum((self.precios[p['symbol']] - p['price_open']) * p['volume'] for p in self.posiciones.values())
        saldo = self.balance + sum(d.profit for d in self.deals.values())
        return SimpleNamespace(equity=saldo + flotante, balance=saldo)

    def symbol_info(self, valor):
        return SimpleNamespace(name=valor, visible=True, trade_mode=self.SYMBOL_TRADE_MODE_FULL)

    def symbol_info_tick(self, valor):
        precio = self.precios.get(valor)
        return None if precio is None else SimpleNamespace(bid=precio, ask=precio, time=1_000_000)

    def positions_get(self, symbol=None, ticket=None):
        # X1 llama positions_get() sin argumentos una vez al comienzo de cada ciclo: ahí avanza el mercado.
        if symbol is None and ticket is None and self.al_iniciar_ciclo:
            self.al_iniciar_ciclo()
        return tuple(
            SimpleNamespace(**p, price_current=self.precios[p['symbol']],
                            profit=(self.precios[p['symbol']] - p['price_open']) * p['volume'])
            for t, p in self.posiciones.items()
            if (symbol is None or p['symbol'] == symbol) and (ticket is None or t == ticket)
        )

    def orders_get(self, symbol=None):
        return tuple(SimpleNamespace(**o) for o in self.ordenes.values() if symbol is None or o['symbol'] == symbol)

    def orders_total(self):
        return len(self.ordenes)

    def positions_total(self):
        return len(self.posiciones)

    def history_deals_get(self, position):
        return [self.deals[position]] if position in self.deals else []

    def history_orders_get(self, desde, hasta):
        return ()

    def order_send(self, request):
        if len(request.get('comment', '')) > COMENTARIO_MAX:
            self._ultimo_error = (-2, 'Invalid "comment" argument')
            return None
        self._ultimo_error = (1, 'ok')
        accion = request['action']
        if accion == self.TRADE_ACTION_PENDING:
            self._ticket += 1
            orden = {'ticket': self._ticket, 'symbol': request['symbol'], 'price_open': request['price'],
                     'volume_initial': request['volume'], 'comment': request['comment'],
                     'type': request['type'], 'position_id': 0}
            self.ordenes[self._ticket] = orden
            self._anotar('poner', orden, request['volume'])
        elif accion == self.TRADE_ACTION_REMOVE:
            self._anotar('cancelar', self.ordenes.pop(request['order']))
        elif accion == self.TRADE_ACTION_SLTP:
            p = self.posiciones[request['position']]
            p['sl'] = request['sl']
            self._anotar('stop', p, request['sl'])
        else:
            self._cerrar(request['position'], self.precios[request['symbol']], 'cerrar')
        return SimpleNamespace(retcode=self.TRADE_RETCODE_DONE, _asdict=lambda: {})
