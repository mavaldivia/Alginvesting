"""
X4_v4_recolector.py

Simulador de un periodo para X5 v4: un activo, soportes fijos, velas H1 y, solo cuando hace falta, minutos.
Las órdenes se deciden con la receta de X1 (`reglas_ordenes`); los datos y el ajuste de los minutos salen de X4.
Los minutos son siempre los reales de esa hora (`Minutos`).

Cómo imita al bróker (igual que X4, salvo que cada compra es una OA aparte y el orden dentro de la vela):
  - Cada vela (hora o minuto) se recorre según su dirección: si baja, apertura → máximo → mínimo → cierre; si no,
    apertura → mínimo → máximo → cierre. Es un supuesto (provisorio hasta compararlo con ticks, `[X5V4-A3]`).
  - OE → OA cuando el mínimo la toca, a su precio.
  - Salto: las OE en o sobre la apertura pasan todas a OA, al precio más bajo de ellas.
  - Una OE puesta con el máximo de la vela y que el cierre deja sobre el precio pasa a OA en esa misma vela.
  - Trailing stop tocado: OA → OC al precio del stop. Pérdida máxima: OA → OC al mínimo de la vela.
  - Spread 0. Sin stop-out ni freno por margen: la cuenta sigue en negativo y solo se anota cuándo se habría quemado.

Un soporte se identifica por su precio redondeado a 2 decimales, aunque en un salto se compre a otro precio.
"""

from bisect import bisect_left
from itertools import repeat
from operator import attrgetter, sub
from types import SimpleNamespace
from typing import NamedTuple

import pandas as pd

import config as gc
import reglas_ordenes as reglas
import X4_backtester as x4


class Params(NamedTuple):
    activo: str
    a: float             # USD a lotaje mínimo
    b: float             # USD a lotaje mínimo
    perdida_max: float   # USD por cada MIN_LOTAJES
    tope: float | None   # fracción de la cuenta para el tope de OA; None = sin tope
    lote: float
    min_lotaje: float
    units: float
    apalancamiento: float
    capital: float = 3000.0
    stop_out_level: float = 50.0
    limite_oe: int | None = None   # máximo de OE a la vez (X5 v5, `[X5V5-F20]`); None = sin límite, como X5 v4


def construir_params(activo: str, a: float, factor_b: float, perdida_max: float, tope: float | None,
                     capital: float = 3000.0, limite_oe: int | None = None) -> Params:
    return Params(activo, a, factor_b * a, perdida_max, tope, gc.LOTAJES[activo], gc.MIN_LOTAJES[activo],
                  gc.UNITS[activo], gc.APALANCAMIENTO[activo], capital, limite_oe=limite_oe)


class Minutos:
    """Minutos reales de `Data_minuto` por hora de reloj, ajustados al OHLC de la vela H1 que se simula: si la vela
    viene multiplicada, quedan multiplicados igual. Una hora incompleta usa los minutos que tiene; nunca se
    reemplazan por los de otra hora."""

    def __init__(self, datos_m1: pd.DataFrame):
        datos = datos_m1.sort_values('DateTime').reset_index(drop=True)
        self.valores = datos[['Open', 'High', 'Low', 'Close']].to_numpy(dtype=float)   # una fila por minuto
        self.fechas = datos['DateTime'].to_numpy()  # de cada fila de `datos`; el control con ticks ubica cada minuto
        n = datos.groupby(datos['DateTime'].dt.floor('h')).size()
        fin = n.cumsum()
        self.por_hora = dict(zip(n.index, zip(fin - n, fin)))

    def bloque(self, vela, ts) -> pd.DataFrame | None:
        """Minutos de la hora `ts` ajustados a `vela` (OHLC), o None si esa hora no tiene ninguno."""
        tramo = self.por_hora.get(ts)
        if tramo is None:
            return None
        return pd.DataFrame(x4._escalar_valores_m1(self.valores[tramo[0]:tramo[1]], vela), columns=['Open', 'High', 'Low', 'Close'])

    def filas(self, vela, ts):
        """Lo mismo que `bloque`, como arreglo de (Open, High, Low, Close) por minuto, sin armar un DataFrame (`[X5V5-R6]`:
        escalar los minutos con pandas era lo más caro de una vela que mira minutos)."""
        tramo = self.por_hora.get(ts)
        if tramo is None:
            return None
        return x4._escalar_valores_m1(self.valores[tramo[0]:tramo[1]], vela)


def cargar_datos(activo: str, desde: str = gc.FECHA_INICIAL) -> tuple:
    """(velas H1 indexadas por DateTime, `Minutos`) con los cargadores de X4."""
    cfg = SimpleNamespace(valores=[activo], fecha_inicio=desde, CARPETA_DATA=gc.CARPETA_DATA,
                          CARPETA_DATA_MINUTO=gc.CARPETA_DATA_MINUTO)
    m1 = x4._cargar_datos_m1(cfg)[activo]
    return x4._cargar_datos_h1(cfg)[activo], None if m1 is None else Minutos(m1)


_PRECIO_DE = attrgetter('precio')


class _OA:
    __slots__ = ('precio', 'stop', 'ts', 'en_salto')

    def __init__(self, precio: float, ts, en_salto: bool):
        self.precio, self.stop, self.ts, self.en_salto = precio, 0.0, ts, en_salto


class Simulador:
    """Estado de una cuenta que opera `soportes` fijos. `vela` avanza una hora; `correr`, un periodo entero.

    El `ts` de cada vela es su fecha original (con ella se buscan los minutos), también si los precios vienen
    multiplicados."""

    def __init__(self, soportes, params: Params, minutos: Minutos | None):
        self.p = params
        self._const = None   # (params, k, L, a_m, tope de pérdida) de `_constantes`, con los `params` de los que salió
        self.soportes = reglas.normalizar_soportes(soportes)
        self.minutos = minutos
        self.L = params.lote * params.units
        self.balance = params.capital
        self.oe: set = set()
        self.oa: dict = {}  # soporte -> _OA
        self.por_soporte = {s: {'compras': 0, 'cerrado_usd': 0.0, 'peor_flotante_usd': 0.0} for s in self.soportes}
        self.operaciones: list = []
        self.curva: list = []
        self.max_oa = 0
        self.compras_en_salto_multiple = 0
        self.velas_con_minutos = 0
        self.velas_sin_m1 = 0
        self.tope_activado = False
        self.ts_quemado = None
        self._maximo_previo = None
        # Velas H1 sin sesión regular (`[X5V5-F2]`, acciones): el bróker no coloca ni llena órdenes pendientes ahí, pero los
        # stops y los cierres siguen. Vacío = todas las velas operan, como siempre.
        self.fuera_de_sesion: frozenset = frozenset()
        self._operable = True
        self._venia_de_fuera = False

    @property
    def soportes(self) -> list:
        return self._soportes

    @soportes.setter
    def soportes(self, valor):
        self._soportes = valor
        # `set(soportes)` ya armado para `decidir_ordenes`; solo vale si la lista viene ordenada, como la deja `normalizar_soportes`.
        self._lista = frozenset(valor) if all(a < b for a, b in zip(valor, valor[1:])) else None

    # ─── Cuenta ───────────────────────────────────────────────────────────────

    def valor_cuenta(self, precio: float) -> float:
        # Mismas restas y mismo orden de suma que `sum(precio - pos.precio for pos in oa)`, todo en C (`[X5V5-R6]`).
        return self.balance + sum(map(sub, repeat(precio), map(_PRECIO_DE, self.oa.values()))) * self.L

    def _cupo(self, valor: float) -> int:
        p = self.p
        return reglas.cupo_oa(p.tope, valor, p.perdida_max, p.lote, p.min_lotaje)

    # ─── Receta ───────────────────────────────────────────────────────────────

    def _distancia_ok(self, soporte: float, precio: float) -> bool:
        return reglas.distancia_ok(soporte, precio, self.p.a, self.p.min_lotaje, self.p.units)

    def _constantes(self) -> tuple:
        """(k, L, a_m, tope de pérdida) de `reglas_ordenes` para los `A`, `B` y `PERDIDA_MAX` de hoy (`[X5V5-R6]`): se calculan
        una vez por cada cambio de parámetros y no una vez por OA y por vela. Con ellas el simulador hace en línea lo que
        `reglas.nuevo_stop` y `reglas.perdida_max_alcanzada` hacen OA por OA (`tests/test_x4_v4_recolector.py` lo compara)."""
        p = self.p
        c = self._const
        if c is None or c[0] is not p:
            k, L, a_m = reglas.constantes_stop(p.lote, p.a, p.b, p.min_lotaje, p.units)
            c = self._const = (p, k, L, a_m, reglas.umbral_perdida_max(p.lote, p.perdida_max, p.min_lotaje, p.units)[1])
        return c[1:]

    def _nuevo_stop(self, precio: float, pos: _OA) -> float | None:
        p = self.p
        return reglas.nuevo_stop(precio, pos.precio, pos.stop, p.lote, p.a, p.b, p.min_lotaje, p.units)

    def _perdida_max(self, precio: float, precio_apertura: float) -> bool:
        p = self.p
        return reglas.perdida_max_alcanzada(precio, precio_apertura, p.lote, p.perdida_max, p.min_lotaje, p.units)

    def _pausa(self, precio: float) -> bool:
        """Con soportes fijos la pausa de X1 no cambia ninguna decisión (solo frena reemplazos y podas); X5 v5 la usa."""
        return False

    def _decidir(self, precio: float, precio_cuenta: float):
        """O0 → OE (y cancelaciones del tope) con el precio `precio`; la cuenta se valora en `precio_cuenta`. Fuera de la
        sesión regular no se coloca ni se cancela nada."""
        if not self._operable:
            return
        p = self.p
        cupo = None
        if p.tope is not None:
            cupo = self._cupo(self.valor_cuenta(precio_cuenta))
            if len(self.oa) >= cupo:
                self.tope_activado = True
        d = reglas.decidir_ordenes(self.soportes, self.oe, self.oa, precio, p.a, p.min_lotaje, p.units,
                                   max_oe=len(self.soportes), pausa=self._pausa(precio), cupo=cupo, lista=self._lista)
        if p.limite_oe is not None:
            d = reglas.limitar_oe(d, self.oe, p.limite_oe)
        self.oe.difference_update(d.cancelar)
        self.oe.update(d.poner)

    # ─── Bróker ───────────────────────────────────────────────────────────────

    def _abrir(self, soporte: float, precio: float, ts, en_salto: bool):
        self.oe.discard(soporte)
        self.oa[soporte] = _OA(precio, ts, en_salto)
        self.por_soporte[soporte]['compras'] += 1

    def _llenar_oe(self, ts, apertura: float, minimo: float):
        if not self._operable or not self.oe or max(self.oe) < min(apertura, minimo):   # ninguna OE a la altura de la vela
            return
        salto = [s for s in self.oe if s >= apertura]
        if salto:
            precio = min(salto)
            multiple = len(salto) > 1
            if multiple:
                self.compras_en_salto_multiple += len(salto)
            for s in sorted(salto):
                self._abrir(s, precio, ts, multiple)
        for s in sorted(s for s in self.oe if minimo <= s):
            self._abrir(s, s, ts, False)

    def _cerrar(self, soporte: float, precio: float, ts, motivo: str):
        pos = self.oa.pop(soporte)
        ganancia = (precio - pos.precio) * self.L
        self.balance += ganancia
        dato = self.por_soporte[soporte]
        dato['cerrado_usd'] += ganancia
        dato['peor_flotante_usd'] = min(dato['peor_flotante_usd'], ganancia)
        self.operaciones.append((soporte, pos.ts, pos.precio, ts, precio, motivo, pos.en_salto))

    def _paso(self, ts, apertura: float, maximo: float, minimo: float, cierre: float):
        """Una vela (hora o minuto) recorrida según su dirección."""
        maximo, minimo = max(maximo, cierre), min(minimo, cierre)
        if not self.necesita_minutos(maximo, minimo, cierre):  # ningún orden cambia el resultado: de una vez
            self._tramo(ts, apertura, maximo, minimo, cierre)
            return
        self._punto(ts, apertura)
        previo = apertura
        for precio in (maximo, minimo, cierre) if cierre < apertura else (minimo, maximo, cierre):
            if precio < previo:
                self._bajar(ts, previo, precio)
            else:
                self._punto(ts, precio)
            previo = precio

    def _punto(self, ts, precio: float, mirar_perdida_max: bool = True):
        self._tramo(ts, precio, precio, precio, precio, mirar_perdida_max)

    def _bajar(self, ts, desde: float, hasta: float):
        """Al bajar, cada OE se compra en su precio y cada stop se toca en el suyo. La pérdida máxima se mira solo en
        los 4 precios de la vela."""
        precio = desde
        while True:
            niveles = [s for s in self.oe if hasta < s < precio]
            niveles += [pos.stop for pos in self.oa.values() if hasta < pos.stop < precio]
            if not niveles:
                break
            precio = max(niveles)
            self._punto(ts, precio, mirar_perdida_max=False)
        self._punto(ts, hasta)

    def _tramo(self, ts, apertura: float, maximo: float, minimo: float, cierre: float,
               mirar_perdida_max: bool = True):
        """Compras, trailing stop, cierres y, al final, O0 → OE mirando el máximo, sin considerar el orden."""
        # El cierre puede quedar fuera del rango: el ajuste de minutos de X4 fija el del último minuto con el de la
        # hora. Ese precio también se recorrió.
        maximo, minimo = max(maximo, cierre), min(minimo, cierre)
        self._llenar_oe(ts, apertura, minimo)
        self.max_oa = max(self.max_oa, len(self.oa))
        if self.oa:
            # Por cada OA, en este orden: el trailing stop, el cierre y el peor flotante. Las OA no se afectan entre sí; los
            # cierres se hacen al final y en el mismo orden, así el saldo suma igual. `A`, `B` y la pérdida máxima ya vienen
            # hechos cuentas (`_constantes`): las condiciones son las de `reglas.nuevo_stop` y `perdida_max_alcanzada`.
            k, L, a_m, tope_perdida = self._constantes()
            candidato = maximo - k
            redondeado = float(round(candidato, 2))
            por_soporte = self.por_soporte
            cierres = []
            for s, pos in self.oa.items():
                stop = pos.stop
                if stop == 0:
                    if (maximo - pos.precio) * L >= a_m:
                        pos.stop = stop = redondeado
                elif candidato > stop:
                    pos.stop = stop = redondeado
                # Con stop puesto no se mira la pérdida máxima: el stop queda sobre el precio de compra y el bróker
                # cierra ahí antes de que el precio llegue a la pérdida máxima.
                if not stop:
                    if mirar_perdida_max and (pos.precio - minimo) * L > tope_perdida:
                        cierres.append((s, minimo, 'perdida_max'))
                        continue
                elif minimo <= stop:
                    cierres.append((s, stop, 'trailing_stop'))
                    continue
                dato = por_soporte[s]
                peor = (minimo - pos.precio) * L
                if peor < dato['peor_flotante_usd']:
                    dato['peor_flotante_usd'] = peor
            for s, precio, motivo in cierres:
                self._cerrar(s, precio, ts, motivo)
        self._decidir(maximo, cierre)
        # Una OE no puede quedar sobre el precio: si el cierre está bajo ella, el precio ya la cruzó al bajar. Sin esto
        # la vela siguiente la compraría como parte de un salto que no existió.
        if self._operable and self.oe and max(self.oe) >= cierre:
            for s in sorted((s for s in self.oe if s >= cierre), reverse=True):
                self._abrir(s, s, ts, False)
        self.max_oa = max(self.max_oa, len(self.oa))

    # ─── ¿Hace falta mirar los minutos? ───────────────────────────────────────

    def necesita_minutos(self, maximo: float, minimo: float, cierre: float) -> bool:
        """True si el orden de los precios dentro de la vela (hora o minuto) puede cambiar el resultado."""
        # Sin posición: el soporte puede pasar a OE y a OA en la misma hora.
        soportes, oa = self.soportes, self.oa
        for i in range(bisect_left(soportes, minimo), len(soportes)):
            s = soportes[i]
            if not self._distancia_ok(s, maximo):
                break
            if s not in oa:
                return True
        k, L, a_m, tope_perdida = self._constantes()
        candidato = maximo - k
        redondeado = float(round(candidato, 2))
        for s, pos in oa.items():
            stop = pos.stop
            # El stop que mandaría el trailing en esta vela (`reglas.nuevo_stop`), sin tocar el de la OA.
            if stop == 0:
                nuevo = redondeado if (maximo - pos.precio) * L >= a_m else None
            else:
                nuevo = redondeado if candidato > stop else None
            if nuevo is not None and minimo <= nuevo:
                return True
            if not stop:
                if (pos.precio - minimo) * L > tope_perdida:
                    return True
            # Tras OA → OC el soporte puede volver a OE: importa si el precio además llega a él (nueva compra en la misma
            # hora) o si cierra a menos de A (no se sabe si el máximo fue antes o después del cierre).
            elif (minimo <= stop and self._distancia_ok(s, maximo)
                  and (minimo <= s or not self._distancia_ok(s, cierre))):
                return True
        # Una OE ya puesta que la vela alcanza y que queda más allá de la pérdida máxima. La pérdida solo crece con el nivel:
        # si alguna cumple, cumple la más alta.
        if self.oe:
            techo = max(self.oe)
            if minimo <= techo and (techo - minimo) * L > tope_perdida:
                return True
        return self.p.tope is not None and self._tope_puede_actuar(maximo, minimo)

    def _tope_puede_actuar(self, maximo: float, minimo: float) -> bool:
        oe = self.oe
        llenables = [s for s in oe if minimo <= s] if oe and max(oe) >= minimo else ()
        valor_bajo = self.valor_cuenta(minimo) + sum(minimo - s for s in llenables) * self.L
        if len(self.oa) + len(llenables) < self._cupo(valor_bajo):
            return False
        # Tope puesto toda la hora y sin nada que pueda soltarlo: los minutos no cambian nada.
        fijo = (len(self.oa) >= self._cupo(self.valor_cuenta(maximo)) and not self.oe
                and not any(pos.stop and minimo <= pos.stop for pos in self.oa.values()))
        return not fijo

    # ─── Avance ───────────────────────────────────────────────────────────────

    def _situar(self, ts):
        """Marca si la vela `ts` tiene sesión regular, antes de cualquier decisión que se tome en ella."""
        self._operable = ts not in self.fuera_de_sesion

    def vela(self, ts, apertura: float, maximo: float, minimo: float, cierre: float,
             usar_minutos: bool | None = None):
        """Avanza una vela H1. `usar_minutos`: None = solo si `necesita_minutos`; True/False lo fuerza."""
        self._situar(ts)
        # Como X1, las OE se ponen apenas el precio lo permite: al partir, cuando la hora abre más arriba y al abrir la
        # sesión (en una vela fuera de la sesión no se pudo poner ninguna).
        if self._maximo_previo is None or apertura > self._maximo_previo or self._venia_de_fuera:
            self._decidir(apertura, apertura)
        self._venia_de_fuera = not self._operable
        self._maximo_previo = maximo

        if usar_minutos is None:
            usar_minutos = self.necesita_minutos(maximo, minimo, cierre)
        bloque = None
        if usar_minutos:
            if self.minutos is not None:
                h1 = {'Open': apertura, 'High': maximo, 'Low': minimo, 'Close': cierre}
                bloque = self.minutos.filas(h1, ts)
            if bloque is None:
                self.velas_sin_m1 += 1

        if bloque is not None:
            self.velas_con_minutos += 1
            for o, h, l, c in bloque.tolist():
                self._paso(ts, o, h, l, c)
        else:
            self._paso(ts, apertura, maximo, minimo, cierre)
        self._anotar_cuenta(ts, cierre)

    def _anotar_cuenta(self, ts, cierre: float):
        valor = self.valor_cuenta(cierre)
        self.curva.append((ts, self.balance, valor, len(self.oa), len(self.oe)))
        if self.ts_quemado is None:
            margen = sum(pos.precio for pos in self.oa.values()) * self.L / self.p.apalancamiento
            if valor <= 0 or (margen > 0 and valor / margen * 100 <= self.p.stop_out_level):
                self.ts_quemado = ts

    def correr(self, velas: pd.DataFrame, usar_minutos: bool | None = None) -> dict:
        """Opera todas las `velas` H1 (índice DateTime) y devuelve `resultado()`."""
        columnas = velas[['Open', 'High', 'Low', 'Close']].to_numpy().tolist()
        for ts, (o, h, l, c) in zip(velas.index, columnas):
            self.vela(ts, o, h, l, c, usar_minutos)
        return self.resultado(columnas[-1][3])

    def resultado(self, precio_final: float) -> dict:
        abierto = {s: (precio_final - pos.precio) * self.L for s, pos in self.oa.items()}
        abiertas = [(s, pos.ts, pos.precio, None, None, None, pos.en_salto) for s, pos in self.oa.items()]
        return {
            'resultado_usd': self.valor_cuenta(precio_final) - self.p.capital,
            'cerrado_usd': self.balance - self.p.capital,
            'abierto_usd': sum(abierto.values()),
            'max_oa': self.max_oa,
            'tope_activado': self.tope_activado,
            'ts_quemado': self.ts_quemado,
            'compras_en_salto_multiple': self.compras_en_salto_multiple,
            'velas_con_minutos': self.velas_con_minutos,
            'velas_sin_m1': self.velas_sin_m1,
            'curva': pd.DataFrame(self.curva, columns=['ts', 'balance', 'valor', 'n_OA', 'n_OE']),
            'soportes': pd.DataFrame([{'soporte': s, **d, 'abierto_usd': abierto.get(s, 0.0)}
                                      for s, d in self.por_soporte.items()]),
            'operaciones': pd.DataFrame(self.operaciones + abiertas,
                                        columns=['soporte', 'ts_apertura', 'precio_apertura', 'ts_cierre',
                                                 'precio_cierre', 'motivo', 'en_salto_multiple']),
        }
