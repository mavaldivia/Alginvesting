"""
[X5V5-F2] Acciones por sesión (scripts/X5V5_sesion.py): qué velas H1 (en UTC) tocan la sesión regular de Nueva York, cuál
es la de apertura de cada día, el reloj `Δ` que solo regenera en esa apertura y lo que hace el motor con las velas de
fuera (no llena OE; los stops siguen).

Los días de prueba: 2022-01-04 (invierno, la apertura 9:30 NY es 14:30 UTC), 2022-07-05 (verano, 13:30 UTC) y el cambio
de hora de EE. UU. del 2022-03-13: el viernes 11 abre a las 14:30 UTC y el lunes 14 a las 13:30.

    conda run -n revenAI python -m pytest tests -q
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5V5_motor as m  # noqa: E402
import X5V5_sesion as s_  # noqa: E402
from test_x5v5_motor import params  # noqa: E402

PREMARKET_INVIERNO = (11, 20)    # 6:00 NY a 15:00 NY: la última vela cubre hasta el cierre de las 16:00
PREMARKET_VERANO = (10, 19)


def dia(fecha: str, desde: int, hasta: int) -> list:
    return [pd.Timestamp(fecha) + pd.Timedelta(hours=h) for h in range(desde, hasta + 1)]


def indice(*dias) -> pd.DatetimeIndex:
    return pd.DatetimeIndex([ts for d in dias for ts in d])


def hora_de(ts: str) -> pd.Timestamp:
    return pd.Timestamp(ts)


# ─── Qué velas son de la sesión ──────────────────────────────────────────────────────────────────

def test_en_invierno_la_sesion_va_de_la_vela_de_las_14_a_la_de_las_20_utc():
    velas = indice(dia('2022-01-04', 0, 23))
    en = velas[s_.en_sesion(velas, s_.SESION_USA)]
    assert [t.hour for t in en] == [14, 15, 16, 17, 18, 19, 20]


def test_en_verano_la_sesion_va_de_la_vela_de_las_13_a_la_de_las_19_utc():
    velas = indice(dia('2022-07-05', 0, 23))
    en = velas[s_.en_sesion(velas, s_.SESION_USA)]
    assert [t.hour for t in en] == [13, 14, 15, 16, 17, 18, 19]


def test_la_vela_que_contiene_la_apertura_cuenta_como_sesion_y_la_anterior_no():
    velas = indice(dia('2022-01-04', 13, 14))     # 13:00 UTC = 8:00 NY; 14:00 UTC = 9:00 NY, contiene las 9:30
    assert list(s_.en_sesion(velas, s_.SESION_USA)) == [False, True]


def test_la_vela_del_cierre_ya_no_es_sesion():
    velas = indice(dia('2022-01-04', 20, 21))     # 20:00 UTC = 15:00 NY (la última); 21:00 UTC = 16:00 NY
    assert list(s_.en_sesion(velas, s_.SESION_USA)) == [True, False]


# ─── La apertura de cada día ─────────────────────────────────────────────────────────────────────

def test_la_apertura_es_la_vela_que_contiene_las_9_30_de_nueva_york_en_invierno_y_en_verano():
    velas = indice(dia('2022-01-04', *PREMARKET_INVIERNO), dia('2022-07-05', *PREMARKET_VERANO))
    assert sorted(s_.aperturas(velas, s_.SESION_USA)) == [hora_de('2022-01-04 14:00'), hora_de('2022-07-05 13:00')]


def test_el_cambio_de_hora_corre_la_apertura_una_hora_y_la_zona_horaria_lo_resuelve():
    velas = indice(dia('2022-03-11', *PREMARKET_INVIERNO), dia('2022-03-14', *PREMARKET_VERANO))
    assert sorted(s_.aperturas(velas, s_.SESION_USA)) == [hora_de('2022-03-11 14:00'), hora_de('2022-03-14 13:00')]


def test_un_dia_sin_velas_de_sesion_no_tiene_apertura():
    """El sábado no hay velas; un feriado con cotización de pre-market tampoco tiene sesión."""
    velas = indice(dia('2022-01-04', 14, 20), dia('2022-01-05', 11, 13), dia('2022-01-06', 14, 20))
    assert sorted(s_.aperturas(velas, s_.SESION_USA)) == [hora_de('2022-01-04 14:00'), hora_de('2022-01-06 14:00')]


def test_un_activo_con_solo_velas_de_sesion_abre_en_su_primera_vela():
    velas = indice(dia('2022-07-05', 13, 19), dia('2022-07-06', 13, 19))
    assert sorted(s_.aperturas(velas, s_.SESION_USA)) == [hora_de('2022-07-05 13:00'), hora_de('2022-07-06 13:00')]


def test_las_velas_de_la_noche_no_adelantan_la_apertura_ni_crean_otra():
    """Desde el 2026-12-07 hay velas de las 0 a las 23: la apertura sigue siendo la de las 14:00 UTC y la noche no abre nada."""
    velas = indice(dia('2026-12-08', 0, 23), dia('2026-12-09', 0, 23))
    assert sorted(s_.aperturas(velas, s_.SESION_USA)) == [hora_de('2026-12-08 14:00'), hora_de('2026-12-09 14:00')]


# ─── El reloj Δ por sesión ───────────────────────────────────────────────────────────────────────

SEMANA = indice(dia('2022-03-11', *PREMARKET_INVIERNO),                              # viernes (invierno)
                dia('2022-03-14', *PREMARKET_VERANO), dia('2022-03-15', *PREMARKET_VERANO),
                dia('2022-03-16', *PREMARKET_VERANO), dia('2022-03-17', *PREMARKET_VERANO),
                dia('2022-03-18', *PREMARKET_VERANO),
                dia('2022-03-21', *PREMARKET_VERANO))                                 # lunes siguiente


def actualizaciones(reloj: m.Reloj, velas: pd.DatetimeIndex) -> list:
    hechas = []
    for ts in velas:
        if reloj.toca(ts):
            reloj.actualizar(ts)
            hechas.append(ts)
    return hechas


def test_sin_sesion_el_reloj_actualiza_en_el_pre_market_y_dos_veces_el_lunes():
    """Lo que había que arreglar: con la prevista del sábado y la apertura corrida una hora, el lunes actualiza dos veces
    y casi todas caen en el pre-market, donde X1 no puede colocar órdenes."""
    hechas = actualizaciones(m.Reloj(24), SEMANA)
    assert [t for t in hechas if t.normalize() == hora_de('2022-03-14')] == [hora_de('2022-03-14 10:00'), hora_de('2022-03-14 11:00')]
    en = s_.en_sesion(pd.DatetimeIndex(hechas), s_.SESION_USA)
    assert not en.all()


def test_con_sesion_y_delta_de_24_horas_se_actualiza_una_vez_por_dia_de_mercado_en_la_apertura():
    reloj = m.Reloj(24, s_.aperturas(SEMANA, s_.SESION_USA))
    assert actualizaciones(reloj, SEMANA) == [hora_de('2022-03-11 14:00'), hora_de('2022-03-14 13:00'), hora_de('2022-03-15 13:00'),
                                              hora_de('2022-03-16 13:00'), hora_de('2022-03-17 13:00'), hora_de('2022-03-18 13:00'),
                                              hora_de('2022-03-21 13:00')]


def test_con_sesion_y_delta_de_7_dias_se_actualiza_el_mismo_dia_de_la_semana_siguiente():
    reloj = m.Reloj(168, s_.aperturas(SEMANA, s_.SESION_USA))
    assert actualizaciones(reloj, SEMANA) == [hora_de('2022-03-11 14:00'), hora_de('2022-03-18 13:00')]


def test_un_feriado_corre_la_actualizacion_al_dia_siguiente_y_la_semana_siguiente_vuelve_a_su_dia():
    velas = indice(dia('2022-03-14', *PREMARKET_VERANO), dia('2022-03-15', *PREMARKET_VERANO),    # el lunes 21 es feriado
                   dia('2022-03-22', *PREMARKET_VERANO), dia('2022-03-23', *PREMARKET_VERANO),
                   dia('2022-03-28', *PREMARKET_VERANO), dia('2022-03-29', *PREMARKET_VERANO))
    reloj = m.Reloj(168, s_.aperturas(velas, s_.SESION_USA))
    assert actualizaciones(reloj, velas) == [hora_de('2022-03-14 13:00'), hora_de('2022-03-22 13:00'), hora_de('2022-03-28 13:00')]
    assert reloj.prevista == hora_de('2022-04-04')


def test_la_hora_prevista_es_el_dia_y_la_efectiva_la_apertura_de_ese_dia():
    reloj = m.Reloj(24, s_.aperturas(SEMANA, s_.SESION_USA))
    assert reloj.actualizar(hora_de('2022-03-14 13:00')) == hora_de('2022-03-14')
    assert reloj.prevista == hora_de('2022-03-15')
    assert not reloj.toca(hora_de('2022-03-14 14:00'))    # no es la apertura
    assert not reloj.toca(hora_de('2022-03-15 11:00'))    # pre-market del día en que toca
    assert reloj.toca(hora_de('2022-03-15 13:00'))


@pytest.mark.parametrize('delta_h, dias', [(12, 1), (24, 1), (25, 2), (36, 2), (48, 2), (168, 7)])
def test_delta_se_cuenta_en_dias_redondeado_hacia_arriba_y_con_minimo_de_un_dia(delta_h, dias):
    reloj = m.Reloj(delta_h, s_.aperturas(SEMANA, s_.SESION_USA))
    reloj.actualizar(hora_de('2022-03-14 13:00'))
    assert reloj.prevista == hora_de('2022-03-14') + pd.Timedelta(days=dias)


def test_sin_aperturas_el_reloj_cuenta_horas_como_antes():
    reloj = m.Reloj(24)
    assert reloj.aperturas is None and reloj.toca(hora_de('2022-03-14 11:00'))
    assert reloj.actualizar(hora_de('2022-03-14 11:00')) == hora_de('2022-03-14 11:00')
    assert reloj.prevista == hora_de('2022-03-15 11:00')


# ─── El motor ────────────────────────────────────────────────────────────────────────────────────

def velas_planas(indice_: pd.DatetimeIndex) -> pd.DataFrame:
    return pd.DataFrame({'Open': 100.0, 'High': 101.0, 'Low': 99.0, 'Close': 100.0}, index=indice_)


def test_el_motor_solo_regenera_en_la_apertura_y_la_politica_solo_ve_actualiza_ahi():
    aperturas = s_.aperturas(SEMANA, s_.SESION_USA)
    vistos = []
    sim = m.Motor([], params(), None, lambda e: vistos.append((e.ts, e.actualiza)) or
                  (m.Ajuste(niveles=[90.0 + e.ts.day]) if e.actualiza else None), reloj=m.Reloj(24, aperturas))
    sim.correr(velas_planas(SEMANA))
    assert [ts for ts, toca in vistos if toca] == sorted(aperturas)
    assert [a['ts_efectiva'] for a in sim.actualizaciones] == sorted(aperturas)
    # la prevista que sigue al viernes es el sábado: el lunes es la primera apertura desde ahí
    assert [a['ts_prevista'] for a in sim.actualizaciones][:3] == [hora_de('2022-03-11'), hora_de('2022-03-12'), hora_de('2022-03-15')]


def test_el_motor_no_llena_la_oe_en_el_pre_market_y_la_llena_al_abrir_la_sesion():
    """Una OE en 9.000 que quedó puesta de la sesión anterior. El pre-market baja a 8.900 y la cruza: sin sesión la compra
    ahí; con ella espera y se llena en la vela de apertura (13:00 UTC en verano), que parte bajo ella."""
    filas = {hora: (9400.0, 9400.0, 9400.0, 9400.0) for hora in dia('2022-07-05', 13, 19)}              # sesión: pone la OE
    filas[hora_de('2022-07-06 10:00')] = (9400.0, 9400.0, 8900.0, 8950.0)                                # pre-market: cruza
    filas.update({hora: (8950.0, 8950.0, 8950.0, 8950.0) for hora in dia('2022-07-06', 11, 12)})
    filas[hora_de('2022-07-06 13:00')] = (8950.0, 8960.0, 8900.0, 8920.0)                                # apertura
    velas = pd.DataFrame.from_dict(filas, orient='index', columns=['Open', 'High', 'Low', 'Close'])
    fuera = frozenset(velas.index[~s_.en_sesion(velas.index, s_.SESION_USA)])
    assert fuera == set(dia('2022-07-06', 10, 12))

    con, sin = m.Motor([9000.0], params(), None, fuera_de_sesion=fuera), m.Motor([9000.0], params(), None)
    for sim in (con, sin):
        sim.correr(velas, usar_minutos=False)
    assert sin.oa[9000.0].ts == hora_de('2022-07-06 10:00')
    assert con.oa[9000.0].ts == hora_de('2022-07-06 13:00') and con.oa[9000.0].precio == 9000.0
