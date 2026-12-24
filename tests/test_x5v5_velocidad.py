"""
[X5V5-R6] Acelerar el simulador: cada atajo da lo mismo que la versión lenta.

Lo acelerado cambia cómo se calcula, no qué se decide, así que cada prueba compara contra la forma anterior (copiada aquí
como referencia) con estados al azar. Además, el simulador completo se comparó antes y después sobre 19 corridas reales
de 9 activos (curva, eventos, niveles, soportes y operaciones: huellas iguales); eso no se puede repetir aquí porque
depende de los datos de `Data/`.

    conda run -n revenAI python -m pytest tests -q
"""

import math
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import reglas_ordenes as reglas  # noqa: E402
import X4_backtester as x4  # noqa: E402
import X4_v4_recolector as r  # noqa: E402
import X5V5_motor as motor  # noqa: E402
import X5V5_niveles as niv  # noqa: E402

TS = pd.Timestamp('2025-01-01')
CASOS = 400


# ─── reglas_ordenes ──────────────────────────────────────────────────────────────────────────────

def estado_al_azar(rng):
    soportes = sorted({round(rng.uniform(59000, 61000), 2) for _ in range(rng.randint(1, 60))})
    oe = {s for s in soportes if rng.random() < 0.4}
    if rng.random() < 0.3:
        oe |= {round(rng.uniform(59000, 61000), 2) for _ in range(rng.randint(1, 4))}   # una OE fuera de la lista
    oa = {s for s in soportes if s not in oe and rng.random() < 0.3} | {round(rng.uniform(59000, 61000), 2) for _ in range(rng.randint(0, 2))}
    return soportes, oe, oa


def test_decidir_ordenes_con_la_lista_armada_da_lo_mismo_que_sin_ella():
    rng = random.Random(1)
    for _ in range(CASOS * 2):
        soportes, oe, oa = estado_al_azar(rng)
        precio = rng.uniform(59000, 61500)
        extra = dict(pausa=rng.random() < 0.2, cupo=rng.choice([None, 2, 10, 100]),
                     bloqueados=tuple(rng.sample(soportes, min(2, len(soportes)))) if rng.random() < 0.3 else ())
        args = (soportes, oe, oa, precio, rng.choice([1.0, 3.0, 20.0]), 0.01, 1, rng.choice([5, 30, len(soportes)]))
        esperado = reglas.decidir_ordenes(*args, **extra)
        assert reglas.decidir_ordenes(*args, **extra, lista=frozenset(soportes)) == esperado


def test_limitar_oe_con_el_atajo_da_lo_mismo_que_la_cuenta_completa():
    rng = random.Random(2)
    for _ in range(CASOS):
        soportes, oe, _ = estado_al_azar(rng)
        d = reglas.Decision(tuple(rng.sample(soportes, min(rng.randint(0, 5), len(soportes)))),
                            tuple(rng.sample(sorted(oe), min(rng.randint(0, 3), len(oe)))))
        limite = rng.randint(1, 40)
        quedan = (set(oe) - set(d.cancelar)) | set(d.poner)
        exceso = len(quedan) - limite
        if exceso <= 0:
            esperado = d
        else:
            sobran = set(sorted(quedan)[:exceso])
            esperado = reglas.Decision(tuple(s for s in d.poner if s not in sobran),
                                       tuple(sorted(set(d.cancelar) | (sobran & set(oe)))))
        assert reglas.limitar_oe(d, oe, limite) == esperado


def test_las_constantes_dan_el_mismo_stop_la_misma_perdida_y_la_misma_pausa_que_las_cuentas_de_antes():
    rng = random.Random(3)
    for _ in range(CASOS * 3):
        volumen, min_lotaje, units = rng.choice([(0.01, 0.01, 1), (0.02, 0.01, 1), (0.1, 0.1, 1), (1.0, 1.0, 1), (0.5, 0.01, 10)])
        a, b, pm = rng.uniform(0.5, 30), rng.uniform(0.1, 30), rng.uniform(50, 2000)
        precio, apertura, stop = rng.uniform(100, 70000), rng.uniform(100, 70000), rng.choice([0.0, rng.uniform(100, 70000)])
        # La cuenta de antes, tal cual.
        m, L = volumen / min_lotaje, volumen * units
        candidato = precio - b * m / L
        if stop == 0:
            esperado = None if (precio - apertura) * L < a * m else float(round(candidato, 2))
        else:
            esperado = None if candidato <= stop else float(round(candidato, 2))
        assert reglas.nuevo_stop(precio, apertura, stop, volumen, a, b, min_lotaje, units) == esperado
        assert reglas.perdida_max_alcanzada(precio, apertura, volumen, pm, min_lotaje, units) == \
            ((apertura - precio) * (volumen * units) > pm * (volumen / min_lotaje))
        assert reglas.pausa_por_stop(precio, stop, b, min_lotaje, units) == (stop != 0 and (precio - stop) > b / (min_lotaje * units) / 2)


# ─── Simulador ───────────────────────────────────────────────────────────────────────────────────

def simulador_al_azar(rng, tope=None, motor_v5=False):
    params = r.Params('BTCUSD', rng.choice([1.0, 3.0, 8.0]), rng.choice([0.5, 1.5, 4.0]), rng.choice([1.0, 2.0, 5.0]), tope,
                      0.01, 0.01, 1, 400, 3000.0)
    soportes, oe, _ = estado_al_azar(rng)
    sim = (motor.Motor if motor_v5 else r.Simulador)(soportes, params, None)
    sim.oe = {s for s in oe if s in soportes}
    for s in soportes:
        if s not in sim.oe and rng.random() < 0.35:
            pos = r._OA(round(s + rng.uniform(-200, 600), 2), TS, False)
            pos.stop = rng.choice([0.0, 0.0, round(pos.precio + rng.uniform(-400, 400), 2)])
            sim.oa[s] = pos
    sim.balance = rng.uniform(1500, 4000)
    return sim


def vela_al_azar(rng, sim):
    centro = rng.uniform(59500, 61200)
    maximo = centro + rng.uniform(0, 700)
    minimo = centro - rng.uniform(0, 700)
    return rng.uniform(minimo, maximo), maximo, minimo, rng.uniform(minimo - 50, maximo + 50)


def llenar_oe_de_antes(sim, ts, apertura, minimo):
    """`Simulador._llenar_oe` antes de `[X5V5-R6]`: sin mirar primero si alguna OE está a la altura de la vela."""
    if not sim._operable:
        return
    salto = [s for s in sim.oe if s >= apertura]
    if salto:
        precio = min(salto)
        multiple = len(salto) > 1
        if multiple:
            sim.compras_en_salto_multiple += len(salto)
        for s in sorted(salto):
            sim._abrir(s, precio, ts, multiple)
    for s in sorted(s for s in sim.oe if minimo <= s):
        sim._abrir(s, s, ts, False)


def tramo_de_antes(sim, ts, apertura, maximo, minimo, cierre, mirar_perdida_max=True):
    """`Simulador._tramo` antes de `[X5V5-R6]`: tres recorridos de las OA, uno por cada llamada a la receta."""
    maximo, minimo = max(maximo, cierre), min(minimo, cierre)
    llenar_oe_de_antes(sim, ts, apertura, minimo)
    sim.max_oa = max(sim.max_oa, len(sim.oa))
    for pos in sim.oa.values():
        stop = sim._nuevo_stop(maximo, pos)
        if stop is not None:
            pos.stop = stop
    for s, pos in list(sim.oa.items()):
        if not pos.stop:
            if mirar_perdida_max and sim._perdida_max(minimo, pos.precio):
                sim._cerrar(s, minimo, ts, 'perdida_max')
        elif minimo <= pos.stop:
            sim._cerrar(s, pos.stop, ts, 'trailing_stop')
    for s, pos in sim.oa.items():
        dato = sim.por_soporte[s]
        dato['peor_flotante_usd'] = min(dato['peor_flotante_usd'], (minimo - pos.precio) * sim.L)
    sim._decidir(maximo, cierre)
    if sim._operable:
        for s in sorted((s for s in sim.oe if s >= cierre), reverse=True):
            sim._abrir(s, s, ts, False)
    sim.max_oa = max(sim.max_oa, len(sim.oa))


def necesita_minutos_de_antes(sim, maximo, minimo, cierre):
    """`Simulador.necesita_minutos` antes de `[X5V5-R6]`."""
    for s in sim.soportes[r.bisect_left(sim.soportes, minimo):]:
        if not sim._distancia_ok(s, maximo):
            break
        if s not in sim.oa:
            return True
    for s, pos in sim.oa.items():
        stop = sim._nuevo_stop(maximo, pos)
        if stop is not None and minimo <= stop:
            return True
        if not pos.stop:
            if sim._perdida_max(minimo, pos.precio):
                return True
        elif (minimo <= pos.stop and sim._distancia_ok(s, maximo)
              and (minimo <= s or not sim._distancia_ok(s, cierre))):
            return True
    if any(minimo <= s and sim._perdida_max(minimo, s) for s in sim.oe):
        return True
    if sim.p.tope is None:
        return False
    llenables = [s for s in sim.oe if minimo <= s]
    valor_bajo = sim.valor_cuenta(minimo) + sum(minimo - s for s in llenables) * sim.L
    if len(sim.oa) + len(llenables) < sim._cupo(valor_bajo):
        return False
    fijo = (len(sim.oa) >= sim._cupo(sim.valor_cuenta(maximo)) and not sim.oe
            and not any(pos.stop and minimo <= pos.stop for pos in sim.oa.values()))
    return not fijo


def copia(sim):
    otro = type(sim)(sim.soportes, sim.p, None)
    otro.oe = set(sim.oe)
    otro.balance = sim.balance
    for s, pos in sim.oa.items():
        nuevo = r._OA(pos.precio, pos.ts, pos.en_salto)
        nuevo.stop = pos.stop
        otro.oa[s] = nuevo
    return otro


def huella(sim):
    return ({s: (p.precio, p.stop) for s, p in sim.oa.items()}, sorted(sim.oe), sim.balance, sim.operaciones,
            sim.por_soporte, sim.max_oa, sim.tope_activado, sim.compras_en_salto_multiple)


@pytest.mark.parametrize('tope', [None, 0.5, 2.0])
@pytest.mark.parametrize('motor_v5', [False, True])
def test_un_tramo_da_lo_mismo_que_con_los_tres_recorridos_de_antes(tope, motor_v5):
    rng = random.Random(4)
    for _ in range(CASOS):
        sim = simulador_al_azar(rng, tope, motor_v5)
        ref = copia(sim)
        apertura, maximo, minimo, cierre = vela_al_azar(rng, sim)
        mirar = rng.random() < 0.8
        sim._tramo(TS, apertura, maximo, minimo, cierre, mirar)
        tramo_de_antes(ref, TS, apertura, maximo, minimo, cierre, mirar)
        assert huella(sim) == huella(ref)


@pytest.mark.parametrize('tope', [None, 0.5, 2.0])
def test_necesita_minutos_da_lo_mismo_que_antes(tope):
    rng = random.Random(5)
    pidieron = 0
    for _ in range(CASOS * 2):
        sim = simulador_al_azar(rng, tope)
        _, maximo, minimo, cierre = vela_al_azar(rng, sim)
        esperado = necesita_minutos_de_antes(sim, maximo, minimo, cierre)
        pidieron += esperado
        assert sim.necesita_minutos(maximo, minimo, cierre) == esperado
    assert 20 < pidieron < CASOS * 2 - 20, 'el azar debe dar casos de las dos clases'


def test_valor_cuenta_suma_igual_que_antes():
    rng = random.Random(6)
    for _ in range(CASOS):
        sim = simulador_al_azar(rng)
        precio = rng.uniform(59000, 61000)
        assert sim.valor_cuenta(precio) == sim.balance + sum(precio - pos.precio for pos in sim.oa.values()) * sim.L
    assert simulador_al_azar(random.Random(0)).valor_cuenta(60000) > 0
    vacio = r.Simulador([60000.0], r.Params('BTCUSD', 3.0, 1.5, 200.0, None, 0.01, 0.01, 1, 400, 3000.0), None)
    assert vacio.valor_cuenta(60000) == 3000.0


def test_la_pausa_de_x1_da_lo_mismo_que_la_receta_por_cada_oa():
    rng = random.Random(7)
    for _ in range(CASOS):
        sim = simulador_al_azar(rng, motor_v5=True)
        precio = rng.uniform(59500, 61200)
        p = sim.p
        esperado = any(reglas.pausa_por_stop(precio, pos.stop, p.b, p.min_lotaje, p.units) for pos in sim.oa.values())
        assert sim._pausa(precio) == esperado
        sim.p = p._replace(b=p.b * 3)   # el umbral se recalcula cuando cambia `B`
        esperado = any(reglas.pausa_por_stop(precio, pos.stop, sim.p.b, p.min_lotaje, p.units) for pos in sim.oa.values())
        assert sim._pausa(precio) == esperado


def test_las_constantes_se_recalculan_cuando_cambian_los_parametros():
    sim = simulador_al_azar(random.Random(8))
    antes = sim._constantes()
    sim.p = sim.p._replace(a=sim.p.a + 1, b=sim.p.b + 1, perdida_max=sim.p.perdida_max + 100)
    assert sim._constantes() != antes
    assert sim._constantes() == (*reglas.constantes_stop(sim.p.lote, sim.p.a, sim.p.b, sim.p.min_lotaje, sim.p.units)[:3],
                                 reglas.umbral_perdida_max(sim.p.lote, sim.p.perdida_max, sim.p.min_lotaje, sim.p.units)[1])


def test_una_lista_de_soportes_sin_ordenar_no_usa_el_camino_rapido_y_decide_igual():
    sim = simulador_al_azar(random.Random(9))
    sim.soportes = [60100.0, 59000.0, 60500.0]
    assert sim._lista is None
    sim.oe = set()
    sim._decidir(61000.0, 61000.0)
    assert sim.oe == {59000.0, 60100.0, 60500.0}
    sim.soportes = [59000.0, 60100.0]
    assert sim._lista == frozenset({59000.0, 60100.0})


# ─── Minutos ─────────────────────────────────────────────────────────────────────────────────────

def escalar_con_pandas(bloque_raw, candle_h1):
    """`_escalar_bloque_m1` antes de `[X5V5-R6]`."""
    bloque = bloque_raw[['Open', 'High', 'Low', 'Close']].copy().reset_index(drop=True)
    orig_high = bloque['High'].max()
    orig_low = bloque['Low'].min()
    orig_rango = orig_high - orig_low
    h1_rango = candle_h1['High'] - candle_h1['Low']
    if orig_rango == 0 or h1_rango == 0:
        for col in ['Open', 'High', 'Low', 'Close']:
            bloque[col] = candle_h1['Close']
        return bloque
    scale = h1_rango / orig_rango
    for col in ['Open', 'High', 'Low', 'Close']:
        bloque[col] = candle_h1['Low'] + (bloque[col] - orig_low) * scale
    bloque.loc[0, 'Open'] = candle_h1['Open']
    bloque.loc[len(bloque) - 1, 'Close'] = candle_h1['Close']
    return bloque


def test_escalar_los_minutos_sin_pandas_da_los_mismos_numeros():
    rng = random.Random(10)
    for i in range(CASOS):
        n = rng.choice([1, 2, 17, 60])
        precio, filas = 60000.0, []
        for _ in range(n):
            ap, precio = precio, precio + rng.uniform(-60, 60)
            filas.append((ap, max(ap, precio) + rng.uniform(0, 30), min(ap, precio) - rng.uniform(0, 30), precio))
        if i % 25 == 0:
            filas = [(60000.0,) * 4] * n   # minutos sin rango
        m1 = pd.DataFrame(filas, columns=['Open', 'High', 'Low', 'Close'])
        bajo = rng.uniform(59000, 61000)
        vela = {'Open': bajo + 5, 'High': bajo + (0 if i % 30 == 0 else 100), 'Low': bajo, 'Close': bajo + 40}
        pd.testing.assert_frame_equal(x4._escalar_bloque_m1(m1, vela), escalar_con_pandas(m1, vela), check_exact=True)
        assert np.array_equal(x4._escalar_valores_m1(m1.to_numpy(dtype=float), vela), escalar_con_pandas(m1, vela).to_numpy())


def test_minutos_filas_es_lo_mismo_que_bloque():
    from test_x4_v4_recolector import horas_con_minutos
    velas, minutos = horas_con_minutos(3, n=20)
    for ts, v in velas.iterrows():
        h1 = {'Open': v.Open, 'High': v.High, 'Low': v.Low, 'Close': v.Close}
        assert np.array_equal(minutos.filas(h1, ts), minutos.bloque(h1, ts).to_numpy())
    assert minutos.filas(h1, pd.Timestamp('1999-01-01')) is None and minutos.bloque(h1, pd.Timestamp('1999-01-01')) is None


# ─── Generador de niveles ────────────────────────────────────────────────────────────────────────

def cuantiles_de_antes(u, forma, desde, hasta):
    """`_cuantiles` antes de `[X5V5-R6]`: con `np.unique` y la rejilla armada en cada llamada."""
    p = np.linspace(desde, hasta, niv.PUNTOS)
    w = np.asarray(forma(p), dtype=float)
    cdf = np.concatenate(([0.0], np.cumsum((w[1:] + w[:-1]) / 2 * np.diff(p))))
    cdf /= cdf[-1]
    sube = np.flatnonzero(np.diff(cdf) > 0)
    usar = np.unique(np.concatenate((sube, sube + 1)))
    return np.interp(u, cdf[usar], p[usar])


@pytest.mark.parametrize('forma', [niv.uniforme, niv.tramo(60200, 60700), niv.normal(60300, 150), niv.mezcla((0.7, niv.normal(59900, 80)), (0.3, niv.uniforme)),
                                   lambda p: 1 / p])
def test_los_cuantiles_con_la_rejilla_recordada_son_los_de_antes(forma):
    rng = np.random.default_rng(0)
    for _ in range(30):
        desde = float(rng.integers(59000, 60000))
        hasta = 61000.0 + float(rng.integers(0, 1500))   # el rango siempre incluye el tramo y las campanas de las formas
        u = np.sort(rng.uniform(0, 1, int(rng.integers(5, 300))))
        assert np.array_equal(niv._cuantiles(u, forma, desde, hasta), cuantiles_de_antes(u, forma, desde, hasta))
        assert np.array_equal(niv._cuantiles(u, forma, desde, hasta), cuantiles_de_antes(u, forma, desde, hasta))   # ya recordada


def test_el_reparto_uniforme_recordado_sale_igual_y_quien_lo_cambia_no_afecta_al_siguiente():
    for modo, semilla in (('regular', None), ('azar', 3)):
        directo = niv._reparto(120, modo, semilla, niv.uniforme, 6000000, 6100000, 60000.0, 61000.0, niv.TICK)
        a = niv.generar(120, 60000.0, 61000.0, modo=modo, semilla=semilla, oa=(60500.0,))
        b = niv.generar(120, 60000.0, 61000.0, modo=modo, semilla=semilla, oa=(60500.0,))
        assert a == b
        assert 60500.0 in a.niveles and len(a.niveles) == 120 - directo[1]
        sin_oa = niv.generar(120, 60000.0, 61000.0, modo=modo, semilla=semilla)
        assert sin_oa.niveles == tuple(directo[0])
    assert niv.generar(50, 100, 200, modo='azar', semilla=[7, 24]) == niv.generar(50, 100, 200, modo='azar', semilla=[7, 24])


def test_una_grilla_que_no_cambia_no_se_vuelve_a_normalizar_pero_una_que_cambia_si():
    rng = random.Random(11)
    sim = simulador_al_azar(rng, 1.0, motor_v5=True)
    primero = niv.generar(40, 59000.0, 61000.0).niveles
    sim._aplicar(motor.Ajuste(niveles=primero), TS, 60000.0)
    assert sim.soportes == reglas.normalizar_soportes(primero)
    normalizada = sim._niveles_normalizados
    sim._aplicar(motor.Ajuste(niveles=primero), TS, 60000.0)
    assert sim._niveles_normalizados is normalizada and sim.soportes is not normalizada
    segundo = niv.generar(40, 59000.0, 61500.0).niveles
    sim._aplicar(motor.Ajuste(niveles=segundo), TS, 60000.0)
    assert sim.soportes == reglas.normalizar_soportes(segundo) and sim._lista == frozenset(sim.soportes)
