"""
[X5V4-A3] (a): el simulador (scripts/X4_v4_recolector.py) contra el loop real de X1, con soportes fijos.

Cada ciclo de X1 es para el simulador una vela de un solo precio, así no hay dudas sobre el orden dentro de la vela y
los dos deben enviar y ejecutar lo mismo. El bróker simulado llena los saltos como el simulador (todas las OE cruzadas,
al precio más bajo de ellas), que es una regla del bróker y no de X1.

    conda run -n revenAI python -m pytest tests -q
"""

import random
from collections import Counter

import pandas as pd

import test_reglas_ordenes as t1
import X4_v4_recolector as r
from mt5_simulado import MT5Simulado

CAPITAL = 3000.0
SEMILLAS = range(40)


class BrokerDelSimulador(MT5Simulado):
    def mover(self, valor, precio):
        self.precios[valor] = precio
        for t, p in list(self.posiciones.items()):
            if p['symbol'] == valor and p['sl'] and precio <= p['sl']:
                self._cerrar(t, p['sl'], 'stop_tocado')
        cruzadas = [(t, o) for t, o in self.ordenes.items() if o['symbol'] == valor and precio <= o['price_open']]
        if not cruzadas:
            return
        precio_compra = min(o['price_open'] for _, o in cruzadas)
        for t, o in cruzadas:
            del self.ordenes[t]
            self.posiciones[t] = {'ticket': t, 'symbol': valor, 'volume': o['volume_initial'],
                                  'price_open': precio_compra, 'sl': 0, 'comment': o['comment']}
            self._anotar('compra', self.posiciones[t], precio_compra)


class SimuladorConRegistro(r.Simulador):
    """Anota lo mismo que anota el bróker simulado."""

    def __init__(self, soportes, params, registro):
        super().__init__(soportes, params, None, 0)
        self.registro, self.ciclo, self._stops = registro, 0, {}

    def _anotar(self, accion, soporte, dato=0):
        self.registro.append((self.ciclo, accion, self.p.activo, soporte, dato))

    def _abrir(self, soporte, precio, ts, en_salto):
        super()._abrir(soporte, precio, ts, en_salto)
        self._anotar('compra', soporte, precio)

    def _cerrar(self, soporte, precio, ts, motivo):
        self._anotar('stop_tocado' if motivo == 'trailing_stop' else 'cerrar', soporte, self.p.lote)
        super()._cerrar(soporte, precio, ts, motivo)

    def _decidir(self, precio, precio_cuenta):
        antes = set(self.oe)
        super()._decidir(precio, precio_cuenta)
        for s in self.oe - antes:
            self._anotar('poner', s, self.p.lote)
        for s in antes - self.oe:
            self._anotar('cancelar', s)

    def precio(self, ciclo, precio):
        self.ciclo = ciclo
        self.vela(pd.Timestamp('2025-01-01') + pd.Timedelta(hours=ciclo), precio, precio, precio, precio,
                  usar_minutos=False)
        stops = {s: pos.stop for s, pos in self.oa.items() if pos.stop}
        for s, stop in stops.items():
            if self._stops.get(s) != stop:
                self._anotar('stop', s, stop)
        self._stops = stops


def crear_escenario(semilla: int) -> dict:
    """Los precios al azar de las pruebas de la receta, con la lista de soportes fija desde el primer ciclo."""
    esc = t1.crear_escenario(semilla)
    rng = random.Random(f'fijos|{semilla}')
    for v in esc['valores']:
        precio0, paso = t1.ACTIVOS[v][:2]
        soportes = [precio0 - rng.uniform(-6, 20) * paso for _ in range(esc['params'][v]['N'])]
        esc['ciclos'][v] = [(precio, soportes) for precio, _ in esc['ciclos'][v]]
    return esc


def correr_simulador(esc: dict) -> tuple:
    registro, cerrado = [], 0.0
    for v in esc['valores']:
        p = esc['params'][v]
        params = r.Params(v, p['A'], p['B'], p['PM'], None, p['LOTE'], p['MIN'], p['UNITS'], 400, CAPITAL)
        sim = SimuladorConRegistro(esc['ciclos'][v][0][1], params, registro)
        for i, (precio, _) in enumerate(esc['ciclos'][v]):
            sim.precio(i, precio)
        cerrado += sim.balance - CAPITAL
    return registro, cerrado


def test_el_simulador_envia_y_ejecuta_lo_mismo_que_x1(tmp_path, monkeypatch):
    cobertura = Counter()
    for semilla in SEMILLAS:
        esc = crear_escenario(semilla)
        carpeta = tmp_path / str(semilla)
        carpeta.mkdir()
        with monkeypatch.context() as m:
            m.setattr(t1, 'MT5Simulado', BrokerDelSimulador)
            x1 = t1.correr_x1(esc, carpeta, m)
        registro, cerrado = correr_simulador(esc)
        en_x1, en_sim = sorted(x1.registro), sorted(registro)
        faltan = sorted((Counter(en_x1) - Counter(en_sim)).items())[:3]
        sobran = sorted((Counter(en_sim) - Counter(en_x1)).items())[:3]
        assert en_x1 == en_sim, f'semilla {semilla}: solo X1 {faltan} | solo simulador {sobran}'
        ganancia_x1 = sum(d.profit for d in x1.deals.values())  # UNITS = 1 en los dos activos
        assert abs(ganancia_x1 - cerrado) < 1e-6

        cobertura.update(accion for _, accion, *_ in registro)
        compras = [(c, v, s, d) for c, a, v, s, d in registro if a == 'compra']
        cobertura['compra a otro precio que el soporte'] += sum(d != s for _, _, s, d in compras)
        cobertura['segunda compra en un soporte'] += sum(n - 1 for n in Counter((v, s) for _, v, s, _ in compras).values())

    print(len(SEMILLAS), 'escenarios', dict(cobertura))
    for caso in ('poner', 'compra', 'compra a otro precio que el soporte', 'segunda compra en un soporte', 'stop',
                 'stop_tocado', 'cerrar'):
        assert cobertura[caso] > 0, f'ningún escenario pasó por: {caso}'
