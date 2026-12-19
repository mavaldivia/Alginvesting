"""
X5V5_motor.py

Motor de X5 v5 (`[X5V5-A2]`): el `Simulador` de X4_v4_recolector con una hipótesis que corre como política.

La hipótesis define los niveles, `A`, `factor_B` y `PERDIDA_MAX` como funciones del tiempo y del estado. El motor llama
a la política al abrir cada hora con el `Estado` (solo datos hasta la vela anterior) y aplica lo que devuelva: `None` o
un `Ajuste` en el que cada campo que viene en `None` queda como estaba. Una política constante, o que siempre devuelve
`None`, da lo mismo que `Simulador.correr`.

Qué hace el motor cuando algo cambia:
  - Antes de reaccionar, el bróker ya hizo lo suyo a la apertura: llenó las OE que quedaron sobre ella y cerró los
    stops que quedaron sobre ella. Si no, un nivel que el precio ya cruzó se reemplazaría antes de comprarse.
  - Reemplaza las OE con `decidir_ordenes`: primero entran los reemplazos y en la ronda siguiente el resto de los
    niveles a distancia A. X1 lo hace en ciclos de segundos; aquí las dos rondas caen en la misma hora.
  - `A`, `B` y `PERDIDA_MAX` nuevos rigen también para las OA que ya existen, como en X1.
  - Los niveles viejos que ya no están en la lista dejan de reponerse cuando su OA cierra.
  - La pausa de X1 (no reemplazar OE mientras una OA con stop tenga el precio a más de B/2 sobre él) frena los
    reemplazos y las podas.

Una cuenta quemada (`ts_quemado`, que el simulador solo anotaba) se cierra ahí: las OA se cierran al cierre de esa
vela, se cancelan las OE y la corrida termina; la curva termina en esa hora.
"""

import math
from dataclasses import dataclass
from typing import Callable, Mapping, Sequence

import pandas as pd

import reglas_ordenes as reglas
import X4_v4_recolector as r
import X5V5_niveles as niv

RONDAS = 3  # tope de seguridad: un reemplazo y la ronda que pone el resto de los niveles


@dataclass(frozen=True)
class Estado:
    """Lo que ve la política al abrir la hora `ts`. Solo datos hasta la vela anterior: `precio`, `minimo` y `maximo`
    son None en la primera hora; `valor`, `balance` y `drawdown` salen del cierre anterior.

    `drawdown` = 1 − valor / valor_maximo, con los 3.000 iniciales dentro del máximo (0,2 = 20 % bajo el máximo).
    `mercado`: la fila de la tabla `S_t` (X2 y X3) de la última vela anterior a `ts`, si el motor recibió esa tabla.
    `niveles_oa`: los niveles que hoy son OA; el generador de niveles los cuenta dentro de N (`X5V5_niveles.generar`)."""
    ts: pd.Timestamp
    precio: float | None
    minimo: float | None
    maximo: float | None
    valor: float
    balance: float
    valor_maximo: float
    drawdown: float
    n_oa: int
    n_oe: int
    niveles: tuple
    a: float
    factor_b: float
    perdida_max: float
    mercado: Mapping | None = None
    niveles_oa: tuple = ()


@dataclass(frozen=True)
class Ajuste:
    niveles: Sequence[float] | None = None
    a: float | None = None
    factor_b: float | None = None
    perdida_max: float | None = None


Politica = Callable[[Estado], Ajuste | None]


class Motor(r.Simulador):
    def __init__(self, soportes, params: r.Params, minutos: r.Minutos | None, politica: Politica | None = None,
                 mercado: pd.DataFrame | None = None):
        super().__init__(soportes, params, minutos)
        self.politica = politica
        if mercado is None:
            self._m_horas = self._m_filas = None
        else:
            mercado = mercado.sort_index()
            self._m_horas = mercado.index
            self._m_filas = mercado.to_dict('records')
        self.factor_b = params.b / params.a
        self.cambios: list = []
        self.registro_niveles: list = []  # por cada cambio de niveles: cuántos quedaron en O0, OE y OA, y por qué
        self.terminado = False
        self._valor = params.capital
        self._valor_maximo = params.capital
        self._precio = self._minimo = self._maximo = None

    # ─── Política ─────────────────────────────────────────────────────────────

    def _estado(self, ts) -> Estado:
        p = self.p
        return Estado(ts, self._precio, self._minimo, self._maximo, self._valor, self.balance, self._valor_maximo,
                      1 - self._valor / self._valor_maximo, len(self.oa), len(self.oe), tuple(self.soportes), p.a,
                      self.factor_b, p.perdida_max, self._fila_mercado(ts), tuple(sorted(self.oa)))

    def _fila_mercado(self, ts):
        # La fila de la vela `t` trae lo de `t` (su cierre incluido): al abrir `ts` solo se conoce la anterior.
        if self._m_horas is None:
            return None
        i = self._m_horas.searchsorted(ts, side='left') - 1
        return self._m_filas[i] if i >= 0 else None

    def _aplicar(self, ajuste: Ajuste | None, ts, apertura: float):
        if ajuste is None:
            return
        p = self.p
        cambio = {}
        if ajuste.niveles is not None:
            niveles = reglas.normalizar_soportes(ajuste.niveles)
            if niveles != self.soportes:
                self.soportes = niveles
                for s in niveles:
                    self.por_soporte.setdefault(s, {'compras': 0, 'cerrado_usd': 0.0, 'peor_flotante_usd': 0.0})
                cambio['niveles'] = len(niveles)
        a = p.a if ajuste.a is None else ajuste.a
        factor_b = self.factor_b if ajuste.factor_b is None else ajuste.factor_b
        perdida_max = p.perdida_max if ajuste.perdida_max is None else ajuste.perdida_max
        # isclose: factor_b se recupera como b / a y puede diferir del original en el último decimal.
        if not (math.isclose(a, p.a, rel_tol=1e-12) and math.isclose(factor_b, self.factor_b, rel_tol=1e-12)
                and math.isclose(perdida_max, p.perdida_max, rel_tol=1e-12)):
            self.p = p._replace(a=a, b=factor_b * a, perdida_max=perdida_max)
            self.factor_b = factor_b
            cambio.update(a=a, factor_b=factor_b, perdida_max=perdida_max)
        if not cambio:
            return
        self.cambios.append({'ts': ts, **cambio})
        self._broker_en_la_apertura(ts, apertura)
        self._decidir(apertura, apertura)
        if 'niveles' in cambio:
            self._anotar_niveles(ts, apertura)

    def _anotar_niveles(self, ts, apertura: float):
        p = self.p
        cupo = None if p.tope is None else self._cupo(self.valor_cuenta(apertura))
        self.registro_niveles.append({'ts': ts, **niv.contar(self.soportes, self.oe, self.oa, apertura, p.a,
                                                              p.min_lotaje, p.units, cupo, self._pausa(apertura))})

    def _broker_en_la_apertura(self, ts, apertura: float):
        """Lo que el bróker hace solo al abrir la hora, antes de que X1 reaccione: cierra los stops que quedaron sobre
        la apertura y llena las OE que quedaron sobre ella (todas al precio más bajo de ellas, como en `_llenar_oe`)."""
        for s, pos in list(self.oa.items()):
            if pos.stop and apertura <= pos.stop:
                self._cerrar(s, pos.stop, ts, 'trailing_stop')
        self._llenar_oe(ts, apertura, apertura)

    # ─── Pausa de X1 y rondas de decisión ─────────────────────────────────────

    def _pausa(self, precio: float) -> bool:
        p = self.p
        return any(reglas.pausa_por_stop(precio, pos.stop, p.b, p.min_lotaje, p.units) for pos in self.oa.values())

    def _decidir(self, precio: float, precio_cuenta: float):
        """Un reemplazo de OE deja el resto de los niveles para la ronda siguiente (ver `decidir_ordenes`): X1 lo termina
        en ciclos de segundos, aquí se repite hasta que no quede ninguna OE fuera de la lista."""
        for _ in range(RONDAS):
            antes = set(self.oe)
            hay_reemplazo = bool(antes - set(self.soportes))
            super()._decidir(precio, precio_cuenta)
            if not hay_reemplazo or self.oe == antes:
                break

    # ─── Avance ───────────────────────────────────────────────────────────────

    def vela(self, ts, apertura: float, maximo: float, minimo: float, cierre: float,
             usar_minutos: bool | None = None):
        if self.terminado:
            return
        if self.politica is not None:
            self._aplicar(self.politica(self._estado(ts)), ts, apertura)
        super().vela(ts, apertura, maximo, minimo, cierre, usar_minutos)
        self._cerrar_hora(ts, maximo, minimo, cierre)

    def _cerrar_hora(self, ts, maximo: float, minimo: float, cierre: float):
        """Lo que la política verá en la hora siguiente. Se llama con la curva de `ts` ya anotada."""
        self._precio = cierre
        self._minimo = minimo if self._minimo is None else min(self._minimo, minimo)
        self._maximo = maximo if self._maximo is None else max(self._maximo, maximo)
        self._valor = self.curva[-1][2]
        self._valor_maximo = max(self._valor_maximo, self._valor)
        if self.ts_quemado is not None:
            self._cerrar_cuenta(ts, cierre)

    def sembrar(self, precio: float, minimo: float, maximo: float):
        """Historia anterior al primer `ts` de la corrida (cierre, mínimo y máximo vistos), para que la política tenga
        con qué trabajar en la primera hora. Sin esto `Estado.precio`, `minimo` y `maximo` parten en None."""
        self._precio, self._minimo, self._maximo = precio, minimo, maximo

    def _cerrar_cuenta(self, ts, cierre: float):
        for s in sorted(self.oa):
            self._cerrar(s, cierre, ts, 'cuenta_quemada')
        self.oe.clear()
        self.terminado = True
        self.curva[-1] = (self.curva[-1][0], self.balance, self.balance, 0, 0)

    def correr(self, velas: pd.DataFrame, usar_minutos: bool | None = None) -> dict:
        columnas = velas[['Open', 'High', 'Low', 'Close']].to_numpy().tolist()
        for ts, (o, h, l, c) in zip(velas.index, columnas):
            self.vela(ts, o, h, l, c, usar_minutos)
            if self.terminado:
                break
        return self.resultado(self._precio)
