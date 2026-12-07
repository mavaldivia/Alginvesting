"""
[X5V4-F5] La prueba de Windows (`scripts/X1_prueba_f5.py`) contra el bróker simulado con límite, antes de llevarla a
la cuenta demo: debe dar OK con X1 corregido, fallar si X1 vuelve a cancelar para poner una OE más lejana, avisar si el
bróker rechaza con otro retcode o no rechaza nunca, y dejar la cuenta limpia en todos los casos.

    conda run -n revenAI python -m pytest tests -q
"""

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

SCRIPTS = Path(__file__).parent.parent / 'scripts'
sys.path.insert(0, str(SCRIPTS))

import X1_prueba_f5 as prueba  # noqa: E402
from test_x1_cierre_perdida_max import cargar_x1  # noqa: E402
from test_x1_limite_ordenes import LIMITE, PRECIO, BrokerConLimite  # noqa: E402

VALOR = 'BTCUSD'


class BrokerConOtroRetcode(BrokerConLimite):
    def order_send(self, request):
        if request['action'] == self.TRADE_ACTION_PENDING and len(self.ordenes) + len(self.posiciones) >= LIMITE:
            return SimpleNamespace(retcode=10033, _asdict=lambda: {'comment': 'Too many pending orders'})
        return super().order_send(request)


def correr(broker_cls, monkeypatch, tmp_path, tope=50):
    broker = broker_cls()
    broker.precios[VALOR] = PRECIO
    x1 = cargar_x1(broker, monkeypatch)
    monkeypatch.setattr(prueba, 'ARCHIVO_TICKETS', tmp_path / 'tickets.json')
    return broker, x1, prueba.correr_prueba(x1, VALOR, tope)


def test_con_f5_los_dos_casos_pasan_y_la_cuenta_queda_limpia(monkeypatch, tmp_path):
    broker, _, informe = correr(BrokerConLimite, monkeypatch, tmp_path)
    assert informe['veredicto'] == 'OK', informe
    assert informe['llenado']['retcode'] == 10040 and informe['llenado']['puestas'] == LIMITE
    assert informe['caso_1_nueva_mas_cerca']['ordenes_despues'] == LIMITE
    assert not broker.ordenes and not informe['sin_borrar']
    assert not (tmp_path / 'tickets.json').exists()


def test_si_x1_vuelve_a_cancelar_para_poner_una_mas_lejana_la_prueba_falla(monkeypatch, tmp_path):
    broker = BrokerConLimite()
    broker.precios[VALOR] = PRECIO
    x1 = cargar_x1(broker, monkeypatch)
    monkeypatch.setattr(prueba, 'ARCHIVO_TICKETS', tmp_path / 'tickets.json')
    # Comportamiento de antes de F5: libera siempre la más lejana, sin comparar con la nueva.
    monkeypatch.setattr(x1, 'oe_a_liberar', lambda nueva, oe: max(oe, key=oe.get) if oe else None)

    informe = prueba.correr_prueba(x1, VALOR, 50)

    assert informe['veredicto'] == 'NO OK: fallan caso 2', informe
    assert informe['caso_1_nueva_mas_cerca']['ok'] and not informe['caso_2_nueva_mas_lejos']['ok']
    assert not broker.ordenes


def test_si_el_broker_rechaza_con_otro_retcode_lo_dice_y_no_corre_los_casos(monkeypatch, tmp_path):
    broker, _, informe = correr(BrokerConOtroRetcode, monkeypatch, tmp_path)
    assert informe['veredicto'].startswith('NO OK: el bróker rechaza con retcode 10033, no 10040')
    assert 'caso_1_nueva_mas_cerca' not in informe
    assert not broker.ordenes


def test_si_el_broker_no_rechaza_nunca_lo_dice_y_borra_lo_puesto(monkeypatch, tmp_path):
    broker, _, informe = correr(BrokerConLimite, monkeypatch, tmp_path, tope=LIMITE - 1)
    assert informe['veredicto'].startswith('NO OK: el bróker no rechazó ninguna OE nueva')
    assert not broker.ordenes


def test_el_mercado_cerrado_no_pone_nada(monkeypatch, tmp_path):
    broker = BrokerConLimite()  # sin precio: el simulador responde sin tick
    x1 = cargar_x1(broker, monkeypatch)
    monkeypatch.setattr(prueba, 'ARCHIVO_TICKETS', tmp_path / 'tickets.json')
    informe = prueba.correr_prueba(x1, VALOR, 50)
    assert 'cerrado' in informe['veredicto'] and not broker.ordenes


def test_diagnostico_libera_una_oe_y_deja_la_cuenta_limpia(monkeypatch, tmp_path):
    broker = BrokerConLimite()
    broker.precios[VALOR] = PRECIO
    x1 = cargar_x1(broker, monkeypatch)
    monkeypatch.setattr(prueba, 'ARCHIVO_TICKETS', tmp_path / 'tickets.json')

    informe = prueba.diagnosticar_liberacion(x1, VALOR, n=5)

    assert informe['veredicto'] == 'OK', informe
    assert informe['liberada'][0] == VALOR and len(informe['distancias_de_las_OE']) == 5
    assert informe['envios_de_liberacion'][0]['retcode'] == broker.TRADE_RETCODE_DONE
    assert not broker.ordenes and not informe['sin_borrar']
    assert broker.order_send.__func__ is BrokerConLimite.order_send  # el registro del envío no queda puesto


def test_diagnostico_dice_que_no_libero_nada_si_x1_no_libera(monkeypatch, tmp_path):
    broker = BrokerConLimite()
    broker.precios[VALOR] = PRECIO
    x1 = cargar_x1(broker, monkeypatch)
    monkeypatch.setattr(prueba, 'ARCHIVO_TICKETS', tmp_path / 'tickets.json')
    monkeypatch.setattr(x1, 'oe_a_liberar', lambda nueva, oe: None)

    informe = prueba.diagnosticar_liberacion(x1, VALOR, n=5)

    assert informe['veredicto'].startswith('NO OK: liberar_orden_lejana no liberó nada')
    assert informe['liberada'] is None and informe['envios_de_liberacion'] == []
    assert not broker.ordenes
