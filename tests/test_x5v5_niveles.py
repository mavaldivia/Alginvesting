"""
[X5V5-A5] Generador de niveles de X5 v5 (scripts/X5V5_niveles.py).

Pruebas, en orden: los casos de control del encargo (grilla de 101 niveles y ocho elegibles, PA1); la misma semilla da
los mismos niveles (PA2); los niveles nunca salen del rango ni del tick; la hipótesis puede repartir como quiera
(tramo, normal, mezcla con hueco, función propia); las OA cuentan dentro de N; el recuento de O0, OE y OA con sus
motivos; y el motor entrega las OA a la política y guarda el recuento cada vez que cambian los niveles.

    conda run -n revenAI python -m pytest tests -q
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import reglas_ordenes as reglas  # noqa: E402
import X5V5_motor as m  # noqa: E402
import X5V5_niveles as niv  # noqa: E402
from test_x4_v4_recolector import TS  # noqa: E402
from test_x5v5_motor import hora, motor  # noqa: E402


# ─── Casos de control del encargo ────────────────────────────────────────────────────────────────

def test_grilla_de_101_niveles_entre_100_y_200():
    g = niv.generar(101, 100, 200)
    assert g.niveles == tuple(float(x) for x in range(100, 201))
    assert (g.desde, g.hasta, g.repetidos, g.n_oa) == (100.0, 200.0, 0, 0)


def test_con_precio_110_y_distancia_3_hay_ocho_elegibles_y_el_recuento_calza():
    niveles = niv.generar(101, 100, 200).niveles
    # Activo ficticio: lotaje mínimo y unidades 1, así que A = 3 es una distancia de 3 en precio.
    d = reglas.decidir_ordenes(niveles, (), (), 110.0, 3.0, 1.0, 1.0, max_oe=len(niveles))
    assert sorted(d.poner) == [float(x) for x in range(100, 108)]
    c = niv.contar(niveles, d.poner, (), 110.0, 3.0, 1.0, 1.0)
    assert c == {'niveles': 101, 'oa': 0, 'oe': 8, 'o0': 93,
                 'motivos_o0': {'distancia_menor_a_A': 2, 'sobre_el_precio': 91}}


def test_la_misma_semilla_repite_los_mismos_niveles_y_otra_semilla_no():
    a = niv.generar(50, 100, 200, modo='azar', semilla=7)
    assert a == niv.generar(50, 100, 200, modo='azar', semilla=7)
    assert a.niveles != niv.generar(50, 100, 200, modo='azar', semilla=8).niveles
    assert niv.generar(50, 100, 200, modo='azar', semilla=[7, 24]) == niv.generar(50, 100, 200, modo='azar',
                                                                                  semilla=[7, 24])


def test_el_azar_exige_semilla_y_los_modos_invalidos_se_rechazan():
    with pytest.raises(ValueError, match='semilla'):
        niv.generar(10, 100, 200, modo='azar')
    with pytest.raises(ValueError, match='modo'):
        niv.generar(10, 100, 200, modo='grilla')
    with pytest.raises(ValueError):
        niv.generar(0, 100, 200)


# ─── Rango y tick ────────────────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize('modo', ['regular', 'azar'])
def test_los_niveles_quedan_en_el_rango_y_en_un_tick_aunque_los_extremos_no_lo_sean(modo):
    rng = np.random.default_rng(3)
    for i in range(200):
        minimo = float(rng.uniform(10, 1000))
        maximo = minimo + float(rng.uniform(0.02, 500))
        n = int(rng.integers(1, 120))
        g = niv.generar(n, minimo, maximo, modo=modo, semilla=i)
        assert g.niveles and min(g.niveles) >= minimo and max(g.niveles) <= maximo
        assert all(abs(x * 100 - round(x * 100)) < 1e-6 for x in g.niveles)
        assert len(g.niveles) == n - g.repetidos


def test_rango_con_extremos_fuera_del_tick_usa_los_ticks_de_adentro():
    g = niv.generar(5, 100.004, 100.996)
    assert (g.desde, g.hasta) == (100.01, 100.99)
    assert g.niveles[0] == 100.01 and g.niveles[-1] == 100.99


def test_un_solo_nivel_va_al_centro_y_un_rango_sin_ticks_se_rechaza():
    assert niv.generar(1, 100, 200).niveles == (150.0,)
    with pytest.raises(ValueError, match='ningún múltiplo'):
        niv.generar(5, 100.001, 100.009)
    assert niv.generar(5, 100.0, 100.0).niveles == (100.0,)


def test_si_n_supera_los_ticks_del_rango_se_informa_cuantos_se_repiten():
    g = niv.generar(10, 100.0, 100.03)
    assert g.niveles == (100.0, 100.01, 100.02, 100.03) and g.repetidos == 6


# ─── La hipótesis reparte como quiera ────────────────────────────────────────────────────────────

def test_un_tramo_deja_los_extremos_del_reparto_en_el_tramo_y_no_en_el_borde_del_rango():
    g = niv.generar(11, 100, 200, forma=niv.tramo(150, 200))
    assert g.niveles == tuple(float(x) for x in range(150, 201, 5))
    g = niv.generar(11, 100, 200, forma=niv.tramo(120, 130), modo='azar', semilla=1)
    assert all(120 <= x <= 130 for x in g.niveles)


def test_normal_junta_los_niveles_cerca_del_centro():
    g = niv.generar(101, 100, 200, forma=niv.normal(150, 8))
    cerca = sum(140 <= x <= 160 for x in g.niveles)   # ±1,25 desviaciones: unos 79 de 101
    assert 74 <= cerca <= 84 and g.niveles == tuple(sorted(g.niveles))


def test_una_mezcla_con_hueco_no_pone_niveles_en_el_hueco_y_respeta_los_pesos():
    forma = niv.mezcla((0.25, niv.tramo(100, 110)), (0.75, niv.tramo(190, 200)))
    g = niv.generar(40, 100, 200, forma=forma)
    bajos = [x for x in g.niveles if x <= 110]
    altos = [x for x in g.niveles if x >= 190]
    assert len(bajos) + len(altos) == len(g.niveles)
    assert (len(bajos), len(altos)) == (10, 30)


def test_una_funcion_propia_sirve_de_forma():
    # Parejo en porcentaje: la distancia entre niveles crece con el precio.
    g = niv.generar(30, 100, 200, forma=lambda p: 1 / p)
    pasos = np.diff(g.niveles)
    assert np.all(np.diff(pasos) > 0)
    # Más niveles abajo con un peso que cae hacia arriba.
    g = niv.generar(100, 100, 200, forma=lambda p: (200 - p) ** 2 + 1)
    assert sum(x < 150 for x in g.niveles) > 75


def test_la_forma_azar_sigue_la_forma():
    g = niv.generar(400, 100, 200, forma=niv.tramo(100, 120), modo='azar', semilla=5)
    assert max(g.niveles) <= 120 and len(g.niveles) > 300


def test_el_atajo_de_la_forma_uniforme_da_lo_mismo_que_integrar():
    parejo = lambda p: np.ones_like(p)  # noqa: E731  (otra función, así que pasa por la integración)
    for modo in ('regular', 'azar'):
        for n in (1, 2, 7, 180):
            a = niv.generar(n, 15500.37, 108010.91, modo=modo, semilla=4)
            assert a.niveles == niv.generar(n, 15500.37, 108010.91, forma=parejo, modo=modo, semilla=4).niveles


def test_una_forma_invalida_se_rechaza():
    for mala in (lambda p: -np.ones_like(p), lambda p: np.zeros_like(p), lambda p: np.full_like(p, np.nan),
                 niv.tramo(500, 600)):
        with pytest.raises(ValueError):
            niv.generar(10, 100, 200, forma=mala)


# ─── Las OA cuentan dentro de N ──────────────────────────────────────────────────────────────────

def test_una_oa_ocupa_el_lugar_del_nivel_mas_cercano():
    g = niv.generar(101, 100, 200, oa=[130.4])
    assert 130.0 not in g.niveles and 130.4 in g.niveles
    assert len(g.niveles) == 101 and g.n_oa == 1


def test_una_oa_justo_en_un_nivel_no_lo_duplica():
    g = niv.generar(101, 100, 200, oa=[130.0])
    assert g.niveles == tuple(float(x) for x in range(100, 201))


def test_varias_oa_no_comparten_el_mismo_lugar():
    g = niv.generar(11, 100, 200, oa=[130.1, 130.2, 129.9])
    assert len(g.niveles) == 11
    assert {120.0, 130.0, 140.0}.isdisjoint(g.niveles)


def test_con_mas_oa_que_n_quedan_solo_las_oa():
    g = niv.generar(2, 100, 200, oa=[110.0, 120.0, 130.0])
    assert g.niveles == (110.0, 120.0, 130.0)


# ─── Recuento ────────────────────────────────────────────────────────────────────────────────────

def test_el_recuento_explica_cada_o0_con_las_reglas_de_x1():
    niveles = [100.0, 102.0, 106.0, 108.0, 112.0]
    base = dict(precio=110.0, a=3.0, min_lotaje=1.0, units=1.0)
    c = niv.contar(niveles, {100.0}, {102.0}, **base)
    assert (c['niveles'], c['oa'], c['oe'], c['o0']) == (5, 1, 1, 3)
    assert c['motivos_o0'] == {'distancia_menor_a_A': 1, 'sobre_el_precio': 1, 'otro': 1}
    assert niv.contar(niveles, (), {102.0}, cupo=1, **base)['motivos_o0'] == {'tope_oa': 4}
    lleno = niv.contar(niveles, {101.0}, {102.0}, cupo=2, **base)['motivos_o0']
    assert lleno.get('tope_oa', 0) > 0 and 'otro' not in lleno
    assert niv.contar(niveles, (), (), pausa=True, **base)['motivos_o0'] == {'pausa_x1': 5}


# ─── Con el motor ────────────────────────────────────────────────────────────────────────────────

def test_la_politica_ve_las_oa_y_el_motor_guarda_el_recuento():
    vistos = []

    def politica(e):
        vistos.append((e.ts, e.niveles_oa))
        if e.ts == TS + pd.Timedelta(hours=2):
            g = niv.generar(5, 9000, 10600, oa=e.niveles_oa)
            return m.Ajuste(niveles=g.niveles)
        return None

    sim = motor([10000.0], politica)
    hora(sim, 0, 10400, 10420, 10390, 10400)
    hora(sim, 1, 10100, 10120, 9990, 10050)   # compra la OE de 10000: queda OA
    assert 10000.0 in sim.oa
    hora(sim, 2, 10050, 10060, 10040, 10050)
    assert vistos[1][1] == () and vistos[2][1] == (10000.0,)
    assert 10000.0 in sim.soportes and len(sim.soportes) == 5
    (fila,) = sim.registro_niveles
    assert fila['ts'] == TS + pd.Timedelta(hours=2)
    # Niveles 9000, 9400, 10000 (OA), 10200 y 10600; a 10.050 con A = 3 y lotaje 0,01 la distancia mínima es 300.
    assert (fila['niveles'], fila['oa'], fila['oe'], fila['o0']) == (5, 1, 2, 2)
    assert fila['motivos_o0'] == {'sobre_el_precio': 2}
    assert sim.cambios == [{'ts': TS + pd.Timedelta(hours=2), 'niveles': 5}]
