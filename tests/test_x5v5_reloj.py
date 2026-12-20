"""
[X5V5-A6] El reloj `Δ` del motor de X5 v5 (`Reloj` en scripts/X5V5_motor.py): cada cuánto se regeneran los niveles,
separado de la resolución del motor.

Pruebas, en orden: la cuenta del reloj (primer recálculo, hora prevista contra efectiva, velas que faltan, `Δ` que no es
múltiplo de una hora, `Δ` menor a una hora); lo que hace el motor con él (solo valen los niveles de la hora que toca,
N nuevo rige al regenerar, `A` y `PERDIDA_MAX` siguen sin reloj); y PA3: con `Δ` de 24 horas y de 7 días el motor baja
a minutos en las mismas horas y, con niveles constantes, da el mismo resultado que sin reloj.

    conda run -n revenAI python -m pytest tests -q
"""

import math
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5V5_motor as m  # noqa: E402
from test_x4_v4_recolector import TS, horas_con_minutos  # noqa: E402
from test_x5v5_motor import SOPORTES, hora, params, parecidos  # noqa: E402


def en(horas: float) -> pd.Timestamp:
    return TS + pd.Timedelta(hours=horas)


def motor(politica, delta_h=24.0, soportes=(), **kw):
    return m.Motor(list(soportes), params(), None, politica, reloj=m.Reloj(delta_h), **kw)


def plana(sim, n):
    hora(sim, n, 10400, 10420, 10390, 10400)


def horas_de(sim, campo='ts_efectiva'):
    return [(a[campo] - TS) / pd.Timedelta(hours=1) for a in sim.actualizaciones]


# ─── La cuenta del reloj ─────────────────────────────────────────────────────────────────────────

def test_el_primer_recalculo_es_la_primera_hora_y_despues_cada_delta():
    reloj = m.Reloj(24)
    assert reloj.toca(en(0))
    assert reloj.actualizar(en(0)) == en(0)
    assert [reloj.toca(en(h)) for h in (1, 23, 24, 30)] == [False, False, True, True]
    assert reloj.actualizar(en(24)) == en(24) and reloj.prevista == en(48)


def test_si_falta_la_vela_se_actualiza_en_la_primera_que_exista_y_la_prevista_no_se_corre():
    reloj = m.Reloj(24)
    reloj.actualizar(en(0))
    assert reloj.actualizar(en(25)) == en(24)   # la de las 24 no existe: se hace a las 25
    assert reloj.prevista == en(48)             # y la siguiente sigue donde estaba, no a las 49


def test_varios_dias_sin_velas_cuentan_como_una_sola_actualizacion():
    reloj = m.Reloj(24)
    reloj.actualizar(en(0))
    assert reloj.actualizar(en(51)) == en(24)
    assert reloj.prevista == en(72)             # las de las 48 quedaron dentro del hueco


def test_un_delta_que_no_es_multiplo_de_una_hora_actualiza_en_la_primera_vela_desde_la_prevista():
    sim = motor(lambda e: m.Ajuste(niveles=[9000.0 + (e.ts - TS) / pd.Timedelta(hours=1)]) if e.actualiza else None,
                delta_h=1.5)
    for n in range(8):
        plana(sim, n)
    assert horas_de(sim) == [0, 2, 3, 5, 6]
    assert horas_de(sim, 'ts_prevista') == [0, 1.5, 3, 4.5, 6]


def test_la_politica_puede_cambiar_el_delta_al_actualizar():
    sim = motor(lambda e: m.Ajuste(niveles=[nivel_de_la_hora(e)], delta_h=48 if e.ts == en(0) else 24)
                if e.actualiza else None)
    for n in range(100):
        plana(sim, n)
    assert horas_de(sim) == [0, 48, 72, 96]   # la primera actualización pone 48 h; la segunda vuelve a 24
    assert [a['delta_h'] for a in sim.actualizaciones] == [48, 24, 24, 24]


@pytest.mark.parametrize('delta_h', [0.5, 0.99, 0, -3, math.nan])
def test_un_delta_menor_a_una_hora_se_rechaza(delta_h):
    with pytest.raises(ValueError, match='mínimo es 1 hora'):
        m.Reloj(delta_h)


def test_un_delta_menor_a_una_hora_que_llega_desde_la_politica_se_rechaza_antes_de_tocar_la_cuenta():
    sim = motor(lambda e: m.Ajuste(niveles=[10000.0], delta_h=0.25))
    with pytest.raises(ValueError, match='mínimo es 1 hora'):
        plana(sim, 0)
    assert sim.soportes == [] and sim.actualizaciones == [] and sim.cambios == []


def test_una_hora_es_el_delta_mas_chico_y_actualiza_en_cada_vela():
    sim = motor(lambda e: m.Ajuste(niveles=[10000.0]) if e.actualiza else None, delta_h=1)
    for n in range(5):
        plana(sim, n)
    assert horas_de(sim) == [0, 1, 2, 3, 4]


# ─── Lo que hace el motor con el reloj ───────────────────────────────────────────────────────────

def nivel_de_la_hora(e):
    return 9000.0 + (e.ts - TS) // pd.Timedelta(hours=1)


def test_los_niveles_solo_cambian_cuando_el_reloj_lo_dice():
    sim = motor(lambda e: m.Ajuste(niveles=[nivel_de_la_hora(e)]))   # la política regenera cada hora
    vistos = []
    for n in range(50):
        plana(sim, n)
        vistos.append(sim.soportes[0])
    assert horas_de(sim) == [0, 24, 48]
    assert vistos[:24] == [9000.0] * 24 and vistos[24:48] == [9024.0] * 24 and vistos[48:] == [9048.0] * 2
    assert [c['ts'] for c in sim.cambios] == [en(0), en(24), en(48)]


def test_la_politica_ve_actualiza_solo_en_las_horas_que_tocan():
    vistos = []
    sim = motor(lambda e: vistos.append((e.ts, e.actualiza)) or m.Ajuste(niveles=[nivel_de_la_hora(e)]))
    for n in range(26):
        plana(sim, n)
    assert [ts for ts, toca in vistos if toca] == [en(0), en(24)]
    assert len(vistos) == 26


def test_el_primer_recalculo_espera_a_que_la_politica_pueda_entregar_niveles():
    sim = motor(lambda e: None if e.precio is None else m.Ajuste(niveles=[nivel_de_la_hora(e)]))
    for n in range(27):
        plana(sim, n)
    assert horas_de(sim) == [1, 25]                      # la hora 0 no tenía historia
    assert horas_de(sim, 'ts_prevista') == [1, 25]


def test_una_actualizacion_que_no_cambia_los_niveles_queda_anotada_y_no_decide_nada():
    sim = motor(lambda e: m.Ajuste(niveles=[10000.0]) if e.actualiza else None, soportes=[10000.0])
    for n in range(50):
        plana(sim, n)
    assert [a['cambio'] for a in sim.actualizaciones] == [False, False, False]
    assert sim.cambios == []


def test_la_actualizacion_anota_prevista_efectiva_y_cuantos_niveles():
    sim = motor(lambda e: m.Ajuste(niveles=[nivel_de_la_hora(e), nivel_de_la_hora(e) + 100]) if e.actualiza else None)
    for n in range(26):
        if n != 24:   # falta la vela de las 24
            plana(sim, n)
    assert sim.actualizaciones == [
        {'ts_prevista': en(0), 'ts_efectiva': en(0), 'delta_h': 24.0, 'cambio': True, 'niveles': 2},
        {'ts_prevista': en(24), 'ts_efectiva': en(25), 'delta_h': 24.0, 'cambio': True, 'niveles': 2}]


def test_un_n_nuevo_rige_recien_al_regenerar():
    def politica(e):
        n = 10 if e.ts < en(30) else 20   # la regla de N cambia a la hora 30
        return m.Ajuste(niveles=[9000.0 + i for i in range(n)]) if e.actualiza else None

    sim = motor(politica)
    cuantos = []
    for n in range(50):
        plana(sim, n)
        cuantos.append(len(sim.soportes))
    assert cuantos[:48] == [10] * 48 and cuantos[48:] == [20, 20]   # sigue en 10 hasta la actualización de la hora 48
    assert horas_de(sim) == [0, 24, 48]


def test_a_factor_b_y_perdida_max_siguen_cambiando_en_cualquier_hora():
    sim = motor(lambda e: m.Ajuste(a=6.0) if e.ts == en(5) else None)
    for n in range(8):
        plana(sim, n)
    assert sim.p.a == 6.0 and sim.cambios == [{'ts': en(5), 'a': 6.0, 'factor_b': 0.5, 'perdida_max': 200.0}]
    assert sim.actualizaciones == []


def test_un_ajuste_sin_niveles_en_la_hora_que_toca_no_corre_el_reloj():
    sim = motor(lambda e: m.Ajuste(a=6.0) if e.actualiza else None)
    for n in range(3):
        plana(sim, n)
    assert sim.actualizaciones == [] and sim.reloj.toca(en(3))


def test_sin_reloj_la_politica_decide_cuando_cambia_los_niveles():
    sim = m.Motor([], params(), None, lambda e: m.Ajuste(niveles=[nivel_de_la_hora(e)]))
    for n in range(5):
        plana(sim, n)
    assert sim.soportes == [9004.0] and len(sim.cambios) == 5 and sim.actualizaciones == []


# ─── PA3: cambiar la frecuencia no cambia el recorrido del motor ─────────────────────────────────

class MotorQueAnotaLasHorasConMinutos(m.Motor):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.con_minutos = []

    def vela(self, ts, *args, **kwargs):
        antes = self.velas_con_minutos
        super().vela(ts, *args, **kwargs)
        if self.velas_con_minutos > antes:
            self.con_minutos.append(ts)


def correr(velas, m1, delta_h=None):
    """Los niveles de siempre, entregados por la política en cada actualización (o sin reloj, puestos de entrada)."""
    politica = None if delta_h is None else (lambda e: m.Ajuste(niveles=SOPORTES) if e.actualiza else None)
    reloj = None if delta_h is None else m.Reloj(delta_h)
    sim = MotorQueAnotaLasHorasConMinutos(SOPORTES, params(0.3), m1, politica, reloj=reloj)
    return sim, sim.correr(velas)


@pytest.mark.parametrize('semilla', range(4))
def test_pa3_con_delta_de_24_horas_y_de_7_dias_baja_a_minutos_en_las_mismas_horas(semilla):
    velas, m1 = horas_con_minutos(semilla, n=400)
    sin_reloj, base = correr(velas, m1)
    assert base['velas_con_minutos'] > 0 and not base['operaciones'].empty
    for delta_h in (24, 7 * 24):
        con_reloj, res = correr(velas, m1, delta_h)
        assert con_reloj.con_minutos == sin_reloj.con_minutos
        parecidos(base, res)
        assert all(not a['cambio'] for a in con_reloj.actualizaciones)
    assert len(correr(velas, m1, 24)[0].actualizaciones) == 17    # 400 horas: a las 0, 24, …, 384
    assert len(correr(velas, m1, 7 * 24)[0].actualizaciones) == 3  # a las 0, 168 y 336


def test_pa3_con_niveles_que_cambian_el_delta_cambia_el_resultado_pero_no_la_regla_para_los_minutos():
    # Distintos niveles son distintas hipótesis: el resultado puede diferir. Lo que no depende de Δ es cómo decide el
    # motor bajar a minutos: cada hora con minutos es una hora en la que `necesita_minutos` dio True sobre su estado.
    velas, m1 = horas_con_minutos(1, n=400)

    def politica(e):
        if not e.actualiza or e.precio is None:
            return None
        return m.Ajuste(niveles=[e.minimo + (e.maximo - e.minimo) * i / 24 for i in range(25)])

    corridas = {}
    for delta_h in (24, 7 * 24):
        sim = MotorQueAnotaLasHorasConMinutos([], params(0.3), m1, politica, reloj=m.Reloj(delta_h))
        sim.correr(velas)
        corridas[delta_h] = sim
        assert sim.velas_con_minutos == len(sim.con_minutos) > 0
    assert len(corridas[24].actualizaciones) > len(corridas[7 * 24].actualizaciones) > 1
    assert corridas[24].con_minutos != corridas[7 * 24].con_minutos   # los estados difieren, no la regla
