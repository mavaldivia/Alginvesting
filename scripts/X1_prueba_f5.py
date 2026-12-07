"""
[X5V4-F5] Prueba en Windows del límite de órdenes de X1, en la cuenta demo y con X1 detenido.

    python scripts/X1_prueba_f5.py                      # corre la prueba (dura minutos)
    python scripts/X1_prueba_f5.py --limpiar            # borra las órdenes de prueba si la corrida quedó a medias
    python scripts/X1_prueba_f5.py --eliminar-previas   # además borra las OE (buy limit) que ya había en la cuenta

Llena la cuenta de OE de prueba lejos del precio (BTCUSD, entre el 40 y el 60 % del precio) hasta que el bróker
rechaza una nueva, y con la cuenta en el límite llama a `crear_ordenes_espera` de X1 dos veces:

  1. Soporte más cerca del precio que todas las OE de prueba: X1 debe cancelar la OE más lejana y poner la nueva.
  2. Soporte más lejos que todas: X1 no debe cancelar nada y dejar la nueva sin poner (queda en O0).

X1 no puede estar corriendo: repondría y podaría las OE de prueba. Se mide también el número del límite y el retcode
real del rechazo (X1 solo reacciona al 10040). Al final borra todo lo que puso y deja el informe en
resources/x1/logs/prueba_f5_*.json, que se le entrega a Claude.
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from config import CARPETA_LOGS_X1, soporte_de_orden  # noqa: E402

ARCHIVO_TICKETS = CARPETA_LOGS_X1 / 'prueba_f5_tickets.json'
RETCODE_LIMITE = 10040
FRACCION_PRIMERA = 0.60   # la primera OE de prueba, como fracción del precio; las demás bajan 0,02 % cada una
FRACCION_PASO = 0.0002
FRACCION_NUEVA_CERCA = 0.80
FRACCION_NUEVA_LEJOS = 0.20


def _ordenes(mt5) -> dict:
    return {o.ticket: o for o in (mt5.orders_get() or ())}


def _total_cuenta(mt5) -> int:
    return len(mt5.orders_get() or ()) + mt5.positions_total()


def _guardar_tickets(tickets: set) -> None:
    ARCHIVO_TICKETS.parent.mkdir(parents=True, exist_ok=True)
    ARCHIVO_TICKETS.write_text(json.dumps(sorted(tickets)))


def _borrar(x1, tickets: set) -> set:
    """Cancela las OE de `tickets` que sigan en la cuenta; retorna las que no se pudieron cancelar."""
    for ticket, orden in _ordenes(x1.mt5).items():
        if ticket in tickets:
            x1._cancelar_orden(orden, orden.symbol)
    return tickets & set(_ordenes(x1.mt5))


def llenar_hasta_el_limite(x1, valor: str, p0: float, tope: int) -> tuple:
    """Pone OE de prueba, cada una más lejos que la anterior, hasta que el bróker rechaza una. Retorna
    (tickets puestos, hallazgo)."""
    mt5 = x1.mt5
    propias = set()
    for k in range(tope):
        precio = round(p0 * (FRACCION_PRIMERA - FRACCION_PASO * k), 2)
        antes = set(_ordenes(mt5))
        request = x1.generate_request_buy_limit(valor, mt5.ORDER_TYPE_BUY_LIMIT, x1.LOTAJES[valor], precio, precio)
        resultado = mt5.order_send(request)
        if resultado is None:
            return propias, {'resultado': 'sin_respuesta', 'detalle': str(mt5.last_error()), 'puestas': len(propias)}
        if resultado.retcode != mt5.TRADE_RETCODE_DONE:
            return propias, {'resultado': 'rechazo', 'retcode': resultado.retcode,
                             'comment': resultado._asdict().get('comment'), 'puestas': len(propias),
                             'total_cuenta': _total_cuenta(mt5)}
        propias |= set(_ordenes(mt5)) - antes
        _guardar_tickets(propias)
    return propias, {'resultado': 'sin_limite', 'puestas': len(propias), 'total_cuenta': _total_cuenta(mt5)}


def intentar_nueva(x1, valor: str, soporte: float, propias: set) -> dict:
    """Una pasada de `crear_ordenes_espera` con un único soporte nuevo (a = 0: el margen de distancia no es lo que se
    prueba) y lo que cambió en la cuenta."""
    mt5 = x1.mt5
    antes = _ordenes(mt5)
    bloqueados = {}
    ejecutadas, intentos = x1.crear_ordenes_espera([], [], [soporte], valor, 0.0, x1.LOTAJES, bloqueados)
    despues = _ordenes(mt5)
    nuevas = [o for t, o in despues.items() if t not in antes]
    propias |= {o.ticket for o in nuevas}
    _guardar_tickets(propias)
    return {
        'soporte_nuevo': soporte,
        'ejecutadas': ejecutadas,
        'intentos': intentos,
        'canceladas': sorted(soporte_de_orden(o) for t, o in antes.items() if t not in despues),
        'puestas': sorted(soporte_de_orden(o) for o in nuevas),
        'bloqueados': sorted(bloqueados.get(valor, {})),
        'ordenes_antes': len(antes),
        'ordenes_despues': len(despues),
    }


def correr_prueba(x1, valor: str, tope: int) -> dict:
    """Corre los dos casos sobre la cuenta de `x1.mt5` y borra lo que puso. No pide confirmaciones ni mira la cuenta."""
    mt5 = x1.mt5
    informe = {'valor': valor, 'hora': datetime.now().isoformat(timespec='seconds')}
    cuenta = mt5.account_info()
    informe['limit_orders_de_la_cuenta'] = getattr(cuenta, 'limit_orders', None)
    informe['posiciones_abiertas'] = mt5.positions_total()
    propias = set()
    try:
        if not x1.mercado_abierto(valor):
            informe['veredicto'] = f'NO OK: el mercado de {valor} está cerrado, no se puede probar'
            return informe
        p0 = x1.obtener_precio_actual(valor, modo='B')
        informe['precio'] = p0
        propias, informe['llenado'] = llenar_hasta_el_limite(x1, valor, p0, tope)
        hallazgo = informe['llenado']
        if hallazgo['resultado'] != 'rechazo':
            informe['veredicto'] = ('NO OK: el bróker no rechazó ninguna OE nueva' if hallazgo['resultado'] == 'sin_limite'
                                    else 'NO OK: el bróker no respondió') + f' tras {hallazgo["puestas"]} OE de prueba'
            return informe
        if hallazgo['retcode'] != RETCODE_LIMITE:
            informe['veredicto'] = (f'NO OK: el bróker rechaza con retcode {hallazgo["retcode"]}, no {RETCODE_LIMITE}: '
                                    f'X1 no entra a liberar OE y F5 no se ejercita')
            return informe

        mas_lejana = min(soporte_de_orden(o) for t, o in _ordenes(mt5).items() if t in propias)
        cerca = informe['caso_1_nueva_mas_cerca'] = intentar_nueva(x1, valor, round(p0 * FRACCION_NUEVA_CERCA, 2), propias)
        cerca['ok'] = (cerca['ejecutadas'] == [cerca['soporte_nuevo']] and cerca['canceladas'] == [mas_lejana]
                       and cerca['puestas'] == [cerca['soporte_nuevo']] and cerca['bloqueados'] == [mas_lejana]
                       and cerca['ordenes_despues'] == cerca['ordenes_antes'])
        lejos = informe['caso_2_nueva_mas_lejos'] = intentar_nueva(x1, valor, round(p0 * FRACCION_NUEVA_LEJOS, 2), propias)
        lejos['ok'] = (lejos['ejecutadas'] == [] and lejos['intentos'] == 1 and not lejos['canceladas']
                       and not lejos['puestas'] and lejos['bloqueados'] == [lejos['soporte_nuevo']]
                       and lejos['ordenes_despues'] == lejos['ordenes_antes'])
        fallas = [n for n, c in (('caso 1', cerca), ('caso 2', lejos)) if not c['ok']]
        informe['veredicto'] = 'OK' if not fallas else f'NO OK: fallan {" y ".join(fallas)}'
        return informe
    finally:
        informe['sin_borrar'] = sorted(_borrar(x1, propias))
        if not informe['sin_borrar']:
            ARCHIVO_TICKETS.unlink(missing_ok=True)


def diagnosticar_liberacion(x1, valor: str, n: int = 5) -> dict:
    """Prueba corta de `liberar_orden_lejana` sin llenar la cuenta: pone `n` OE de prueba, pide liberar una para una
    soporte nuevo más cerca del precio y deja en el informe qué ve X1 y qué responde el bróker a cada envío."""
    mt5 = x1.mt5
    informe = {'valor': valor, 'modo': 'diagnostico', 'hora': datetime.now().isoformat(timespec='seconds')}
    propias, envios = set(), []
    order_send = mt5.order_send

    def registrar(request):
        resultado = order_send(request)
        envios.append({'request': {k: v for k, v in request.items() if k != 'comment'},
                       'retcode': getattr(resultado, 'retcode', None),
                       'comment': resultado._asdict().get('comment') if resultado is not None else None,
                       'last_error': str(mt5.last_error())})
        return resultado

    try:
        informe['valor_en_LOTAJES'] = valor in x1.LOTAJES
        informe['mercado_abierto'] = x1.mercado_abierto(valor)
        if not informe['mercado_abierto']:
            informe['veredicto'] = f'NO OK: el mercado de {valor} está cerrado, no se puede probar'
            return informe
        p0 = x1.obtener_precio_actual(valor, modo='B')
        informe['precio'] = p0
        for k in range(n):
            antes = set(_ordenes(mt5))
            precio = round(p0 * (FRACCION_PRIMERA - FRACCION_PASO * k), 2)
            request = x1.generate_request_buy_limit(valor, mt5.ORDER_TYPE_BUY_LIMIT, x1.LOTAJES[valor], precio, precio)
            if order_send(request).retcode != mt5.TRADE_RETCODE_DONE:
                informe['veredicto'] = 'NO OK: el bróker rechazó una OE de prueba al armar el diagnóstico'
                return informe
            propias |= set(_ordenes(mt5)) - antes
        _guardar_tickets(propias)

        soporte_nuevo = round(p0 * FRACCION_NUEVA_CERCA, 2)
        lotaje, units = x1.LOTAJES[valor], x1.UNITS[valor]
        informe['soporte_nuevo'] = soporte_nuevo
        informe['distancia_nueva'] = x1.distancia_usd(p0, soporte_nuevo, lotaje, units)
        informe['distancias_de_las_OE'] = {t: x1.distancia_usd(p0, o.price_open, lotaje, units)
                                           for t, o in _ordenes(mt5).items() if t in propias}
        informe['ordenes_buy_limit_en_cuenta'] = sum(1 for o in _ordenes(mt5).values()
                                                      if o.type == mt5.ORDER_TYPE_BUY_LIMIT)
        mt5.order_send = registrar
        informe['liberada'] = x1.liberar_orden_lejana({}, informe['distancia_nueva'])
        informe['envios_de_liberacion'] = envios
        informe['veredicto'] = ('OK' if informe['liberada'] is not None
                                else 'NO OK: liberar_orden_lejana no liberó nada pese a haber OE más lejanas')
        return informe
    finally:
        mt5.order_send = order_send
        informe['sin_borrar'] = sorted(_borrar(x1, propias))
        if not informe['sin_borrar']:
            ARCHIVO_TICKETS.unlink(missing_ok=True)


def _guardar_informe(informe: dict) -> Path:
    ruta = CARPETA_LOGS_X1 / f'prueba_f5_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(informe, indent=2, ensure_ascii=False))
    return ruta


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[1].strip())
    parser.add_argument('--valor', default='BTCUSD')
    parser.add_argument('--tope', type=int, default=1000, help='máximo de OE de prueba antes de darse por vencido')
    parser.add_argument('--limpiar', action='store_true')
    parser.add_argument('--eliminar-previas', action='store_true')
    parser.add_argument('--diagnostico', action='store_true',
                        help='prueba corta (segundos): pone 5 OE de prueba y mira solo si X1 libera una; no llena la cuenta')
    args = parser.parse_args()

    import X1_trading as x1
    mt5 = x1.mt5
    if not mt5.initialize():
        sys.exit(f'MT5 initialize() falló: {mt5.last_error()}')
    if mt5.account_info().trade_mode != mt5.ACCOUNT_TRADE_MODE_DEMO:
        sys.exit('La cuenta no es demo: esta prueba llena la cuenta de órdenes y solo corre en demo.')
    mt5.symbol_select(args.valor, True)

    if args.limpiar:
        if not ARCHIVO_TICKETS.exists():
            sys.exit('No hay órdenes de prueba registradas.')
        sin_borrar = _borrar(x1, set(json.loads(ARCHIVO_TICKETS.read_text())))
        if not sin_borrar:
            ARCHIVO_TICKETS.unlink()
        sys.exit(f'Sin borrar: {sorted(sin_borrar)}' if sin_borrar else 'Órdenes de prueba borradas.')

    if input('¿X1 está detenido? Llenará la cuenta demo de OE de prueba y las borrará al final. Escribe SI: ').strip() != 'SI':
        sys.exit('Cancelado.')
    previas = _ordenes(mt5)
    if previas:
        ajenas = [o for o in previas.values() if o.type != mt5.ORDER_TYPE_BUY_LIMIT]
        if ajenas or not args.eliminar_previas:
            sys.exit(f'La cuenta ya tiene {len(previas)} órdenes pendientes (las que deja X1 al detenerse son OE). '
                     f'Con --eliminar-previas se borran las buy limit; X1 las repone al arrancar.'
                     + (f' Hay {len(ajenas)} que no son buy limit: bórralas a mano.' if ajenas else ''))
        sin_borrar = _borrar(x1, set(previas))
        if sin_borrar:
            sys.exit(f'No se pudieron borrar las OE previas: {sorted(sin_borrar)}')

    informe = diagnosticar_liberacion(x1, args.valor) if args.diagnostico else correr_prueba(x1, args.valor, args.tope)
    ruta = _guardar_informe(informe)
    print(json.dumps(informe, indent=2, ensure_ascii=False))
    print(f'\nVeredicto: {informe["veredicto"]}\nInforme: {ruta}\nEntrégaselo a Claude.')
    if informe.get('sin_borrar'):
        print(f'Quedaron OE de prueba sin borrar: corre `python scripts/X1_prueba_f5.py --limpiar`.')


if __name__ == '__main__':
    main()
