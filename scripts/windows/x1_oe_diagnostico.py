"""
x1_oe_diagnostico.py (skill mac-to-windows)

Por qué un activo tiene las OE que tiene en `X1 --hipotesis`. Deja `windows_x1_oe.zip` con lo de `w1_w3.py` (info.txt,
chequeo.txt con lo que X1 pondría ahora, logs de X0 y X1) más `diagnostico.txt`, que dice por activo:

  - cuenta: equity, margen usado y libre, cuántas órdenes y posiciones hay en total y por activo;
  - OE de hoy con su precio y la hora en que se pusieron;
  - OA de hoy;
  - historial de órdenes de los últimos 3 días: cuáles se cancelaron, quién (X1 con su comentario, el bróker con el suyo
    o la persona desde el celular), a qué hora y a qué precio, y cuáles se ejecutaron;
  - margen que pide el bróker por una compra cerca del precio y por una lejana (a prueba de si el margen deja poner
    solo las OE baratas).

No envía ni cancela órdenes y no escribe fuera del zip. Se puede correr con X0 y X1 andando.

Uso (en Windows, desde cualquier carpeta):
    python scripts/windows/x1_oe_diagnostico.py
    python scripts/windows/x1_oe_diagnostico.py --activos BTCUSD ETHUSD TSLA
"""

import argparse
import sys
import traceback
import zipfile
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config as gc  # noqa: E402
import w1_w3  # noqa: E402

NOMBRE_ZIP = 'windows_x1_oe.zip'
DIAS_HISTORIAL = 3
FILAS_HISTORIAL = 120
ACTIVOS_POR_DEFECTO = ['BTCUSD', 'ETHUSD']


def _hora(epoch: int) -> str:
    # MT5 entrega la hora del servidor codificada como si fuera UTC.
    return datetime.utcfromtimestamp(epoch).strftime('%m-%d %H:%M:%S') if epoch else '-'


def _nombre(mt5, prefijo: str, valor: int) -> str:
    for nombre in dir(mt5):
        if nombre.startswith(prefijo) and getattr(mt5, nombre) == valor:
            return nombre[len(prefijo):]
    return str(valor)


def cuenta(mt5) -> str:
    c = mt5.account_info()
    todas = mt5.orders_get() or ()
    posiciones = mt5.positions_get() or ()
    por_activo = Counter(o.symbol for o in todas)
    pos_activo = Counter(p.symbol for p in posiciones)
    nivel = 'sin posiciones' if not c.margin else f'{c.margin_level:.0f} %'
    lineas = [f'== CUENTA  equity {c.equity:.2f}  balance {c.balance:.2f}  margen usado {c.margin:.2f}  '
              f'margen libre {c.margin_free:.2f}  nivel de margen {nivel}',
              f'órdenes pendientes {len(todas)}, posiciones {len(posiciones)} (suma {len(todas) + len(posiciones)})',
              'OE por activo: ' + ', '.join(f'{v} {n}' for v, n in sorted(por_activo.items())),
              'OA por activo: ' + ', '.join(f'{v} {n}' for v, n in sorted(pos_activo.items()))]
    return '\n'.join(lineas)


def margen(mt5, valor: str, precio_cerca: float, precio_lejos: float) -> list:
    """Margen que calcula el bróker por una compra del lote de X1, cerca del precio y lejos."""
    lote = gc.LOTAJES[valor]
    salida = []
    for nombre, precio in (('cerca', precio_cerca), ('lejos', precio_lejos)):
        m = mt5.order_calc_margin(mt5.ORDER_TYPE_BUY, valor, lote, precio)
        salida.append(f'margen de {lote} lote a {precio:.2f} ({nombre}): {"?" if m is None else f"{m:.2f}"}')
    info = mt5.symbol_info(valor)
    if info is not None:
        salida.append(f'stops level {info.trade_stops_level}, lote mínimo {info.volume_min}, '
                      f'modo de margen {_nombre(mt5, "SYMBOL_CALC_MODE_", info.trade_calc_mode)}')
    return salida


def historial(mt5, valor: str) -> list:
    ahora = datetime.now()
    ordenes = mt5.history_orders_get(ahora - timedelta(days=DIAS_HISTORIAL), ahora + timedelta(days=1),
                                     group=f'*{valor}*')
    if ordenes is None:
        return [f'historial de órdenes: MT5 no lo entrega ({mt5.last_error()})']
    ordenes = sorted((o for o in ordenes if o.symbol == valor), key=lambda o: o.time_done)
    estados = Counter((_nombre(mt5, 'ORDER_STATE_', o.state), _nombre(mt5, 'ORDER_REASON_', o.reason), o.comment)
                      for o in ordenes)
    lineas = [f'historial de órdenes de los últimos {DIAS_HISTORIAL} días: {len(ordenes)}',
              '  estado / quién (reason) / comentario: cantidad']
    lineas += [f'  {e} / {r} / {c or "(sin comentario)"}: {n}' for (e, r, c), n in estados.most_common()]
    terminales = [o for o in ordenes if _nombre(mt5, 'ORDER_STATE_', o.state) != 'PLACED']
    lineas.append(f'últimas {min(len(terminales), FILAS_HISTORIAL)} órdenes terminadas '
                  f'(puesta, terminada, precio, estado, reason, comentario):')
    for o in terminales[-FILAS_HISTORIAL:]:
        lineas.append(f'  {_hora(o.time_setup)}  {_hora(o.time_done)}  {o.price_open:.2f}  '
                      f'{_nombre(mt5, "ORDER_STATE_", o.state)}  {_nombre(mt5, "ORDER_REASON_", o.reason)}  {o.comment}')
    return lineas


def tratos(mt5, valor: str) -> list:
    ahora = datetime.now()
    deals = mt5.history_deals_get(ahora - timedelta(days=DIAS_HISTORIAL), ahora + timedelta(days=1), group=f'*{valor}*')
    if deals is None:
        return [f'tratos: MT5 no los entrega ({mt5.last_error()})']
    deals = sorted((d for d in deals if d.symbol == valor), key=lambda d: d.time)
    lineas = [f'tratos de los últimos {DIAS_HISTORIAL} días (compras y ventas que ya ocurrieron): {len(deals)}']
    for d in deals[-60:]:
        lineas.append(f'  {_hora(d.time)}  {_nombre(mt5, "DEAL_TYPE_", d.type)}  {_nombre(mt5, "DEAL_ENTRY_", d.entry)}  '
                      f'{d.price:.2f}  vol {d.volume}  ganancia {d.profit:.2f}  {d.comment}')
    return lineas


def activo(mt5, valor: str) -> str:
    tick = mt5.symbol_info_tick(valor)
    ordenes = sorted(mt5.orders_get(symbol=valor) or (), key=lambda o: o.price_open, reverse=True)
    posiciones = mt5.positions_get(symbol=valor) or ()
    lineas = [f'== {valor}  precio {tick.bid} / {tick.ask}  (tick de {_hora(tick.time)})']
    lineas.append(f'OE hoy: {len(ordenes)}'
                  + (f', de {ordenes[-1].price_open:.2f} a {ordenes[0].price_open:.2f}' if ordenes else ''))
    for o in ordenes:
        lineas.append(f'  OE {o.price_open:.2f}  puesta {_hora(o.time_setup)}  vol {o.volume_initial}  {o.comment}')
    lineas.append(f'OA hoy: {len(posiciones)}')
    for p in posiciones:
        lineas.append(f'  OA {p.price_open:.2f}  abierta {_hora(p.time)}  vol {p.volume}  stop {p.sl:.2f}  '
                      f'ganancia {p.profit:.2f}')
    cerca = tick.bid * 0.97
    lejos = ordenes[-1].price_open if ordenes else tick.bid * 0.6
    lineas += margen(mt5, valor, cerca, lejos)
    lineas += historial(mt5, valor)
    lineas += tratos(mt5, valor)
    return '\n'.join(lineas)


def diagnostico(mt5, activos: list) -> str:
    partes = [f'armado: {datetime.now():%Y-%m-%d %H:%M}', cuenta(mt5)]
    for valor in activos:
        try:
            partes.append(activo(mt5, valor))
        except Exception:   # noqa: BLE001 -- un activo que falla no detiene a los demás
            partes.append(f'== {valor}\nFALLA\n{traceback.format_exc()}')
        print(partes[-1], flush=True)
    return '\n\n'.join(partes) + '\n'


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--activos', nargs='+', choices=gc.VALORES, default=ACTIVOS_POR_DEFECTO)
    args = ap.parse_args(argv)
    destino = gc.BASE_DIR / NOMBRE_ZIP

    import MetaTrader5 as mt5
    if not mt5.initialize():
        print(f'MT5 initialize() falló: {mt5.last_error()}')
        return 1
    try:
        texto = diagnostico(mt5, args.activos)
    except Exception:   # noqa: BLE001
        texto = f'FALLA general\n{traceback.format_exc()}'
        print(texto)
    w1_w3.empaquetar(destino, args.activos, mt5)
    with zipfile.ZipFile(destino, 'a', zipfile.ZIP_DEFLATED) as z:
        z.writestr('diagnostico.txt', texto)
    print(f'\nListo: {destino}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
