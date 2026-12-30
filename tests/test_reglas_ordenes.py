"""
Receta de órdenes (scripts/reglas_ordenes.py) contra X1.

La prueba central corre el loop principal real de X1_trading.py sobre un MetaTrader5 simulado y, aparte, un loop mínimo
que decide solo con la receta, sobre los mismos precios y soportes: deben enviar lo mismo en cada ciclo.

    conda run -n revenAI python -m pytest tests -q
"""

import contextlib
import io
import json
import random
import runpy
import sys
import time
from collections import Counter
from pathlib import Path

SCRIPTS = Path(__file__).parent.parent / 'scripts'
sys.path.insert(0, str(SCRIPTS))

import config  # noqa: E402
import reglas_ordenes as reglas  # noqa: E402
from config import soporte_de_orden  # noqa: E402
from mt5_simulado import MT5Simulado  # noqa: E402

# activo: (precio inicial, paso máximo por ciclo, MIN_LOTAJES, UNITS)
ACTIVOS = {'BTCUSD': (60000.0, 250.0, 0.01, 1), 'ETHUSD': (3000.0, 12.0, 0.1, 1)}
CICLOS = 400
SEMILLAS = range(40)


# ─── Reglas con el ejemplo del documento (A=3, B=1,5, pérdida máxima 200, lote 0,01) ─────────────

def decidir(soportes, oe, oa, precio, **extra):
    return reglas.decidir_ordenes(soportes, oe, oa, precio, 3, 0.01, 1, 180, **extra)


def test_o0_a_oe_recien_con_la_distancia_a():
    assert decidir([60000.0], [], [], 60299).poner == ()
    assert decidir([60000.0], [], [], 60300).poner == (60000.0,)


def test_mientras_es_oa_no_hay_oe_en_el_soporte():
    assert decidir([60000.0], [], [60000.0], 61000).poner == ()


def test_trailing_stop():
    stop = lambda precio, previo: reglas.nuevo_stop(precio, 60000, previo, 0.01, 3, 1.5, 0.01, 1)
    assert stop(60299, 0) is None
    assert stop(60300, 0) == 60150
    assert stop(60500, 60150) == 60350
    assert stop(60400, 60350) is None


def test_perdida_maxima_estricta_y_escalada_por_lote():
    assert not reglas.perdida_max_alcanzada(40000, 60000, 0.01, 200, 0.01, 1)
    assert reglas.perdida_max_alcanzada(39999, 60000, 0.01, 200, 0.01, 1)
    assert reglas.perdida_max_alcanzada(39999, 60000, 0.02, 200, 0.01, 1)
    assert not reglas.perdida_max_alcanzada(40001, 60000, 0.02, 200, 0.01, 1)


def test_reemplazo():
    assert decidir([49600.0], [49000.0], [], 50000) == reglas.Decision()
    assert decidir([49600.0], [49000.0], [], 50300) == reglas.Decision((49600.0,), (49000.0,))
    assert decidir([49940.0], [49900.0], [], 50000) == reglas.Decision((49940.0,), (49900.0,))
    assert decidir([49940.0], [49900.0], [], 50000, pausa=True) == reglas.Decision()


def test_pausa_por_stop():
    assert not reglas.pausa_por_stop(60225, 60150, 1.5, 0.01, 1)
    assert reglas.pausa_por_stop(60226, 60150, 1.5, 0.01, 1)
    assert not reglas.pausa_por_stop(60226, 0, 1.5, 0.01, 1)


def test_tope_de_oa():
    assert reglas.cupo_oa(0.5, 3000, 200, 0.01, 0.01) == 7
    assert reglas.cupo_oa(0.5, 3000, 200, 0.02, 0.01) == 3
    assert decidir([59000.0, 58000.0], [59000.0], [60000.0], 61000, cupo=1) == reglas.Decision(cancelar=(59000.0,))


def test_limite_de_ordenes_deja_las_mas_cercanas():
    precio, limite, oe = 60000, 5, set()
    for _ in range(3):
        for s in sorted((float(p) for p in range(50000, 60000, 1000)), reverse=True):
            if s in oe:
                continue
            if len(oe) >= limite:
                lejana = reglas.oe_a_liberar(
                    reglas.distancia_usd(precio, s, 0.01, 1),
                    {o: reglas.distancia_usd(precio, o, 0.01, 1) for o in oe})
                if lejana is None:
                    continue
                oe.remove(lejana)
            oe.add(s)
    assert sorted(oe, reverse=True) == [59000, 58000, 57000, 56000, 55000]


def test_limitar_oe_saca_las_mas_lejanas_y_cancela_las_que_ya_estaban_puestas():
    d = reglas.limitar_oe(reglas.Decision(poner=(105.0, 104.0)), {100.0, 101.0, 102.0}, 4)
    assert d.poner == (105.0, 104.0) and d.cancelar == (100.0,)


def test_limitar_oe_no_pone_la_nueva_si_es_la_mas_lejana():
    """Como `oe_a_liberar` en X1: si la nueva es la más lejana, no se toca nada y se queda en O0."""
    d = reglas.limitar_oe(reglas.Decision(poner=(90.0,)), {100.0, 101.0, 102.0}, 3)
    assert d.poner == () and d.cancelar == ()


def test_limitar_oe_cuenta_lo_que_ya_se_cancela_y_no_toca_lo_que_cabe():
    d = reglas.Decision(poner=(104.0, 103.0), cancelar=(90.0,))
    assert reglas.limitar_oe(d, {90.0, 100.0, 101.0}, 4) == d      # quedan 4: 100, 101, 103 y 104


def test_tope_no_deja_mas_oe_que_el_cupo_libre():
    niveles = [59000.0, 58000.0, 57000.0]
    assert decidir(niveles, [], [], 61000, cupo=2).poner == (59000.0, 58000.0)
    assert decidir(niveles, [], [60000.0], 61000, cupo=2).poner == (59000.0,)
    assert decidir(niveles, [57000.0], [], 61000, cupo=1) == reglas.Decision((59000.0,), (57000.0,))


# ─── Receta contra el loop real de X1 ────────────────────────────────────────────────────────────

def crear_escenario(semilla: int) -> dict:
    """Precios al azar con saltos, y soportes que cambian cada tanto (con decimales de más y casi repetidos)."""
    rng = random.Random(semilla)
    valores = ['BTCUSD', 'ETHUSD'] if semilla % 2 else ['BTCUSD']
    params, ciclos = {}, {}
    for v in valores:
        precio, paso, min_lotaje, units = ACTIVOS[v]
        a = rng.uniform(1, 6)
        n = rng.randint(6, 14)
        params[v] = {'A': a, 'B': a * rng.uniform(0.2, 0.7), 'PM': rng.uniform(10, 40), 'MIN': min_lotaje,
                     'UNITS': units, 'LOTE': min_lotaje * rng.choice([1, 2]), 'N': n}
        # Algunas listas traen más soportes que N para que la poda actúe.
        largo = n + rng.choice([0, 0, 4])

        def nuevo():
            return precio - rng.uniform(-3, 20) * paso

        soportes = [nuevo() for _ in range(largo)]
        ciclos[v] = []
        for _ in range(CICLOS):
            precio += rng.uniform(-paso, paso)
            if rng.random() < 0.03:
                precio += rng.choice([-1, 1]) * paso * rng.uniform(4, 12)
            if rng.random() < 0.06:
                soportes = [s if rng.random() < 0.6 else nuevo() for s in soportes]
                soportes[0] += 0.37
                soportes[1] = soportes[2] + 0.001
            ciclos[v].append((round(precio, 2), list(soportes)))
    return {'valores': valores, 'params': params, 'ciclos': ciclos}


def correr_x1(esc: dict, carpeta: Path, monkeypatch, tope: float | None = None, con_errores: bool = False) -> MT5Simulado:
    valores, params, ciclos = esc['valores'], esc['params'], esc['ciclos']
    broker = MT5Simulado()
    escritas = {}

    def iniciar_ciclo():
        if broker.ciclo + 1 == CICLOS:
            raise KeyboardInterrupt  # la forma de detener X1
        broker.ciclo += 1
        for v in valores:
            precio, soportes = ciclos[v][broker.ciclo]
            if escritas.get(v) != soportes:
                (carpeta / f'{v}_{params[v]["N"]}.json').write_text(json.dumps(soportes))
                escritas[v] = soportes
            broker.mover(v, precio)

    broker.al_iniciar_ciclo = iniciar_ciclo
    por_valor = lambda clave: {v: params[v][clave] for v in valores}
    for nombre, nuevo in {
        'CARPETA_N_PROD': carpeta, 'CARPETA_LOGS_X1': carpeta / 'logs', 'VALORES': valores,
        'A': por_valor('A'), 'B': por_valor('B'), 'PERDIDA_MAX': por_valor('PM'),
        'LOTAJES': por_valor('LOTE'), 'MIN_LOTAJES': por_valor('MIN'), 'UNITS': por_valor('UNITS'),
        'OFFSET_TRAILING': {v: params[v]['B'] / (params[v]['MIN'] * params[v]['UNITS']) for v in valores},
        'n_sizes_ejecucion': por_valor('N'), 'TOPE_OA_FRACCION': tope, 'TOPE_OA_FRACCION_ACTIVO': {},
    }.items():
        monkeypatch.setattr(config, nombre, nuevo)
    monkeypatch.setitem(sys.modules, 'MetaTrader5', broker)
    monkeypatch.setattr(time, 'sleep', lambda s: None)

    with contextlib.redirect_stdout(io.StringIO()):
        runpy.run_path(str(SCRIPTS / 'X1_trading.py'), run_name='__main__')

    errores = carpeta / 'logs' / 'errores.log'
    assert con_errores or not errores.exists(), errores.read_text()
    return broker


def correr_receta(esc: dict, cobertura: Counter, tope: float | None = None) -> MT5Simulado:
    valores, params, ciclos = esc['valores'], esc['params'], esc['ciclos']
    broker = MT5Simulado()
    for i in range(CICLOS):
        broker.ciclo = i
        for v in valores:
            broker.mover(v, ciclos[v][i][0])
        pausa = any(
            reglas.pausa_por_stop(p.price_current, p.sl, params[p.symbol]['B'], params[p.symbol]['MIN'],
                                  params[p.symbol]['UNITS'])
            for p in broker.positions_get()
        )
        for v in valores:
            p = params[v]
            precio, lista = ciclos[v][i]
            soportes = reglas.normalizar_soportes(lista)
            oa = broker.positions_get(symbol=v)
            oe = {soporte_de_orden(o): o for o in broker.orders_get(symbol=v)}
            cupo = None if tope is None else reglas.cupo_oa(tope, broker.account_info().equity, p['PM'], p['LOTE'],
                                                             p['MIN'])
            d = reglas.decidir_ordenes(soportes, list(oe), [soporte_de_orden(x) for x in oa], precio, p['A'],
                                       p['MIN'], p['UNITS'], p['N'], pausa, cupo=cupo)
            if cupo is not None and len(oa) < cupo:
                quedan = len(set(oe) - set(d.cancelar)) + len(d.poner)
                if d != reglas.Decision():
                    assert quedan <= cupo - len(oa)
                sin_tope = reglas.decidir_ordenes(soportes, list(oe), [soporte_de_orden(x) for x in oa], precio,
                                                  p['A'], p['MIN'], p['UNITS'], p['N'], pausa)
                if d != sin_tope:
                    cobertura['tope recorta en reemplazo' if set(oe) - set(soportes) else 'tope recorta'] += 1
            if set(oe) - set(soportes):
                cobertura['pausa con OE salientes' if pausa else
                          'reemplazo' if d != reglas.Decision() else 'reemplazo sin cambios'] += 1
            elif d.cancelar:
                cobertura['poda'] += 1
            for s in d.cancelar:
                broker.order_send({'action': broker.TRADE_ACTION_REMOVE, 'order': oe[s].ticket})
            for s in d.poner:
                broker.order_send({'action': broker.TRADE_ACTION_PENDING, 'symbol': v, 'price': s,
                                   'volume': p['LOTE'], 'comment': f'P0={s}', 'type': broker.ORDER_TYPE_BUY_LIMIT})
            for x in oa:
                stop = reglas.nuevo_stop(precio, x.price_open, x.sl, x.volume, p['A'], p['B'], p['MIN'], p['UNITS'])
                if stop is not None:
                    broker.order_send({'action': broker.TRADE_ACTION_SLTP, 'position': x.ticket, 'sl': stop})
                    pausa = True
            for x in oa:
                if reglas.perdida_max_alcanzada(precio, x.price_open, x.volume, p['PM'], p['MIN'], p['UNITS']):
                    broker.order_send({'action': broker.TRADE_ACTION_DEAL, 'symbol': v, 'position': x.ticket})
    cobertura.update(accion for _, accion, *_ in broker.registro)
    cobertura['compra a otro precio que el soporte'] += sum(accion == 'compra' and dato != s
                                         for _, accion, _, s, dato in broker.registro)
    return broker


def test_la_receta_envia_lo_mismo_que_x1(tmp_path, monkeypatch):
    cobertura = Counter()
    for semilla in SEMILLAS:
        esc = crear_escenario(semilla)
        carpeta = tmp_path / str(semilla)
        carpeta.mkdir()
        with monkeypatch.context() as m:
            x1 = correr_x1(esc, carpeta, m)
        receta = correr_receta(esc, cobertura)
        # Dentro de un ciclo no se compara el orden de envío: sin límite de órdenes no cambia el resultado.
        en_x1, en_receta = sorted(x1.registro), sorted(receta.registro)
        distintos = sorted((Counter(en_x1) - Counter(en_receta)).items())[:3]
        sobrantes = sorted((Counter(en_receta) - Counter(en_x1)).items())[:3]
        assert en_x1 == en_receta, f'semilla {semilla}: solo X1 {distintos} | solo receta {sobrantes}'

    print(dict(cobertura))
    # Sin esto la igualdad podría cumplirse sin haber pasado por alguna regla.
    for caso in ('poner', 'cancelar', 'compra', 'compra a otro precio que el soporte', 'stop', 'stop_tocado', 'cerrar', 'reemplazo',
                 'reemplazo sin cambios', 'pausa con OE salientes', 'poda'):
        assert cobertura[caso] > 0, f'ningún escenario pasó por: {caso}'


def test_la_receta_envia_lo_mismo_que_x1_con_tope(tmp_path, monkeypatch):
    cobertura = Counter()
    for semilla in SEMILLAS:
        esc = crear_escenario(semilla)
        carpeta = tmp_path / str(semilla)
        carpeta.mkdir()
        tope = (0.03, 0.06, 0.12)[semilla % 3]
        with monkeypatch.context() as m:
            x1 = correr_x1(esc, carpeta, m, tope=tope)
        receta = correr_receta(esc, cobertura, tope=tope)
        en_x1, en_receta = sorted(x1.registro), sorted(receta.registro)
        distintos = sorted((Counter(en_x1) - Counter(en_receta)).items())[:3]
        sobrantes = sorted((Counter(en_receta) - Counter(en_x1)).items())[:3]
        assert en_x1 == en_receta, f'semilla {semilla}: solo X1 {distintos} | solo receta {sobrantes}'

    for caso in ('tope recorta', 'tope recorta en reemplazo', 'compra'):
        assert cobertura[caso] > 0, f'ningún escenario pasó por: {caso}'
