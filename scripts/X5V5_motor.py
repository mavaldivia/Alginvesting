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

Reloj `Δ` (`[X5V5-A6]`): con un `Reloj`, los niveles solo se regeneran cuando él lo dice; la resolución del motor (hora,
minutos) no cambia. El reloj marca `Estado.actualiza` y solo valen los `niveles` que la política devuelve en ese momento
(los demás se descartan). `A`, `factor_B` y `PERDIDA_MAX` siguen pudiendo cambiar cualquier hora. Sin reloj, la política
decide cuándo cambia los niveles, como antes.
"""

import math
from dataclasses import dataclass, replace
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
    `niveles_oa`: los niveles que hoy son OA; el generador de niveles los cuenta dentro de N (`X5V5_niveles.generar`).
    `actualiza`: con reloj `Δ`, esta hora toca regenerar los niveles; sin reloj es siempre False."""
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
    actualiza: bool = False


@dataclass(frozen=True)
class Ajuste:
    """`delta_h`: el `Δ` desde esta actualización en adelante; solo cuenta si el ajuste trae `niveles` y el motor tiene
    reloj."""
    niveles: Sequence[float] | None = None
    a: float | None = None
    factor_b: float | None = None
    perdida_max: float | None = None
    delta_h: float | None = None


Politica = Callable[[Estado], Ajuste | None]

DELTA_MINIMO_H = 1.0


def _validar_delta(delta_h: float) -> pd.Timedelta:
    # Una hora es la resolución de la política: regenerar dentro de una vela exigiría decidir con precios que la
    # política aún no puede ver (solo conoce hasta la vela anterior). Un Δ menor se rechaza en vez de redondearlo.
    if not delta_h >= DELTA_MINIMO_H:
        raise ValueError(f'Δ = {delta_h} h: el mínimo es {DELTA_MINIMO_H:g} hora, la resolución del motor')
    return pd.Timedelta(hours=delta_h)


class Reloj:
    """Cuándo se regeneran los niveles. Las horas son las del bróker, las mismas del índice de las velas.

    El primer recálculo es el primer que la política logra entregar con niveles (si al principio no hay historia y
    devuelve `None`, el reloj espera). Desde ahí la hora prevista de cada actualización es la anterior más `Δ`, sin
    arrastrar atrasos. La efectiva es la primera vela que existe desde la prevista: si faltan velas, se actualiza en la
    siguiente que haya y las previstas que quedaron en el hueco se saltan (cuentan como una sola actualización). `Δ`
    puede no ser múltiplo de una hora: la efectiva es la primera vela en o después de la prevista.

    Con `aperturas` (activos por sesión, `X5V5_sesion.aperturas`) solo se actualiza en la vela de apertura de la sesión
    regular y `Δ` se cuenta en días calendario, redondeado hacia arriba (24 h = cada sesión, 168 h = una vez por semana,
    36 h = cada 2 días): la prevista es un día y la efectiva es la apertura del primer día de mercado desde ahí. Se
    compara por día y no por hora porque la apertura corre una hora con el cambio de hora (13:00 UTC en verano, 14:00 en
    invierno) y una prevista a la hora de ayer saltaría la apertura de hoy."""

    def __init__(self, delta_h: float = 24.0, aperturas: frozenset | None = None):
        self.delta = _validar_delta(delta_h)
        self.aperturas = aperturas
        self.prevista: pd.Timestamp | None = None

    def _desde(self, ts) -> pd.Timestamp:
        return ts if self.aperturas is None else ts.normalize()

    def _paso(self) -> pd.Timedelta:
        if self.aperturas is None:
            return self.delta
        return pd.Timedelta(days=max(1, math.ceil(self.delta / pd.Timedelta(days=1))))

    def toca(self, ts) -> bool:
        if self.aperturas is not None and ts not in self.aperturas:
            return False
        return self.prevista is None or self._desde(ts) >= self.prevista

    def actualizar(self, ts, delta_h: float | None = None) -> pd.Timestamp:
        """Anota una actualización efectiva en `ts` y devuelve su hora prevista (con aperturas, el día previsto)."""
        desde = self._desde(ts)
        prevista = desde if self.prevista is None else self.prevista
        if delta_h is not None:
            self.delta = _validar_delta(delta_h)
        paso = self._paso()
        siguiente = prevista + paso
        if siguiente <= desde:
            siguiente = prevista + ((desde - prevista) // paso + 1) * paso
        self.prevista = siguiente
        return prevista


class Motor(r.Simulador):
    def __init__(self, soportes, params: r.Params, minutos: r.Minutos | None, politica: Politica | None = None,
                 mercado: pd.DataFrame | None = None, reloj: Reloj | None = None,
                 fuera_de_sesion: frozenset | None = None):
        super().__init__(soportes, params, minutos)
        self.politica = politica
        self.reloj = reloj
        self.fuera_de_sesion = frozenset(fuera_de_sesion or ())
        self.actualizaciones: list = []  # con reloj: hora prevista y efectiva de cada regeneración, y si cambió algo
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
        self._pausa_de = None   # (params, B/2 en precio) de `_pausa`
        self._niveles_crudos = self._niveles_normalizados = None   # la última lista que dio la política y cómo quedó normalizada

    # ─── Política ─────────────────────────────────────────────────────────────

    def _estado(self, ts, actualiza: bool = False) -> Estado:
        p = self.p
        return Estado(ts, self._precio, self._minimo, self._maximo, self._valor, self.balance, self._valor_maximo,
                      1 - self._valor / self._valor_maximo, len(self.oa), len(self.oe), tuple(self.soportes), p.a,
                      self.factor_b, p.perdida_max, self._fila_mercado(ts), tuple(sorted(self.oa)), actualiza)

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
            # Con una grilla que no cambia la política devuelve la misma lista cada vez: no se normaliza de nuevo (`[X5V5-R6]`).
            crudos = tuple(ajuste.niveles)
            if crudos != self._niveles_crudos:
                self._niveles_crudos, self._niveles_normalizados = crudos, reglas.normalizar_soportes(crudos)
            niveles = list(self._niveles_normalizados)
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
        """`reglas.pausa_por_stop` para cada OA, con el umbral (B/2) calculado una vez por cada valor de `B`."""
        p = self.p
        if self._pausa_de is None or self._pausa_de[0] is not p:
            self._pausa_de = (p, reglas.umbral_pausa(p.b, p.min_lotaje, p.units))
        umbral = self._pausa_de[1]
        for pos in self.oa.values():
            if pos.stop != 0 and (precio - pos.stop) > umbral:
                return True
        return False

    def _decidir(self, precio: float, precio_cuenta: float):
        """Un reemplazo de OE deja el resto de los niveles para la ronda siguiente (ver `decidir_ordenes`): X1 lo termina
        en ciclos de segundos, aquí se repite hasta que no quede ninguna OE fuera de la lista."""
        if self._lista is not None and self.oe <= self._lista:   # ninguna OE fuera de la lista: una sola ronda
            super()._decidir(precio, precio_cuenta)
            return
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
        self._situar(ts)  # la política también puede cambiar los niveles o `A`, y eso decide y llena órdenes
        if self.politica is not None:
            self._politica(ts, apertura)
        super().vela(ts, apertura, maximo, minimo, cierre, usar_minutos)
        self._cerrar_hora(ts, maximo, minimo, cierre)

    def _politica(self, ts, apertura: float):
        if self.reloj is None:
            self._aplicar(self.politica(self._estado(ts)), ts, apertura)
            return
        toca = self.reloj.toca(ts)
        ajuste = self.politica(self._estado(ts, toca))
        if ajuste is None or ajuste.niveles is None:
            self._aplicar(ajuste, ts, apertura)
            return
        if not toca:
            self._aplicar(replace(ajuste, niveles=None), ts, apertura)
            return
        prevista = self.reloj.actualizar(ts, ajuste.delta_h)  # valida el Δ antes de tocar la cuenta
        antes = self.soportes
        self._aplicar(ajuste, ts, apertura)
        self.actualizaciones.append({'ts_prevista': prevista, 'ts_efectiva': ts,
                                     'delta_h': self.reloj.delta / pd.Timedelta(hours=1),
                                     'cambio': self.soportes != antes, 'niveles': len(self.soportes)})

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
