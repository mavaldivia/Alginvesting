"""
[X5V4-P2w] El empaquetado de la demo de X1: el chequeo cuenta los criterios en lo impreso y el zip trae lo que se
le entrega a Claude.

    conda run -n revenAI python -m pytest tests -q
"""

import sys
import zipfile
from datetime import datetime
from pathlib import Path

SCRIPTS = Path(__file__).parent.parent / 'scripts'
sys.path.insert(0, str(SCRIPTS))

import X1_demo  # noqa: E402

CONSOLA_COMPLETA = """Inicio del loop de trading

Iteración 0 | Tiempo: 0.0 min
  Tope de OA 0.85 (OA/cupo; equity 3,000.00): ₿ BTCUSD 2/10

  ₿ BTCUSD: tope de OA (10 OA, cupo 10) — 5 OE eliminadas  lotaje_total=0.05
  [OA > OC] ₿ BTCUSD  ticket=7  lotaje=0.01  @ 90000.00
Iteración 500000 | Tiempo: 83.3 min
  Tope de OA 0.85 (OA/cupo; equity 2,900.50): ₿ BTCUSD 9/10
"""


def test_chequear_con_las_cuatro_pruebas_ok_deja_entregar_el_zip():
    lineas, ok = X1_demo.chequear(CONSOLA_COMPLETA, [], ['BTCUSD'], horas=30.0)
    texto = '\n'.join(lineas)
    assert ok
    assert texto.count(': OK') == 4
    assert 'BTCUSD: máximo 9 OA; cupo entre 10 y 10' in texto
    assert 'Resultado: 4 de 4 pruebas OK. Ya puedes entregarle el zip a Claude.' in texto


def test_chequear_dice_cuales_faltan_y_cuanto_falta():
    consola = 'Iteración 0 | Tiempo: 0.0 min\n  Tope de OA 0.85 (OA/cupo; equity 3,000.00): ₿ BTCUSD 2/10\n'
    lineas, ok = X1_demo.chequear(consola, [], ['BTCUSD'], horas=2.3)
    texto = '\n'.join(lineas)
    assert not ok
    assert 'Prueba 1 (línea periódica del tope con equity y cupo válidos): OK' in texto
    assert 'Prueba 2 (cupo lleno: X1 elimina las OE): No OK aún (tiempo estimado: 45.7 a 93.7 h' in texto
    assert 'Prueba 3 (cupo liberado: cierra una OA después del tope): No OK aún (depende de la prueba 2)' in texto
    assert 'Prueba 4 (sin errores): No OK aún (tiempo estimado: 3.7 h)' in texto
    assert 'Resultado: 1 de 4 pruebas OK. Aún no entregues el zip: faltan las pruebas 2, 3, 4 (hasta 93.7 h más' in texto


def test_chequear_con_errores_avisa():
    consola = CONSOLA_COMPLETA
    lineas, ok = X1_demo.chequear(consola, ['[2026-12-05 10:00:00] Error en BTCUSD'], ['BTCUSD'], horas=30.0)
    assert not ok
    assert 'Prueba 4 (sin errores): No OK aún (hay 1 en errores.log' in '\n'.join(lineas)


def test_chequear_no_cuenta_la_cuenta_sin_sincronizar_como_tope_ni_como_error():
    consola = ('Iteración 0 | Tiempo: 0.0 min\n'
               '  [X1] Error en informacion: MT5 retornó equity 0.0: cuenta sin sincronizar\n'
               '  [X1] Error en ₿ BTCUSD: MT5 retornó equity 0.0: cuenta sin sincronizar — saltando activo este ciclo\n'
               '\n\n  ₿ BTCUSD: tope de OA (0 OA, cupo 0) — 12 OE eliminadas  lotaje_total=0.12\n'
               '[OA > OC] cierre\n')
    errores = ['[2026-12-05 10:00:00] Error en BTCUSD (iteración 0)\nRuntimeError: MT5 retornó equity 0.0: cuenta sin sincronizar']
    lineas, ok = X1_demo.chequear(consola, errores, ['BTCUSD'], horas=30.0)
    texto = '\n'.join(lineas)
    assert 'Prueba 2 (cupo lleno: X1 elimina las OE): No OK aún' in texto
    assert 'Prueba 3 (cupo liberado: cierra una OA después del tope): No OK aún' in texto
    assert 'Prueba 4 (sin errores): OK' in texto
    assert 'Ciclos saltados por cuenta sin sincronizar: 2' in texto


def test_chequear_no_cuenta_el_corte_de_mt5_como_error():
    consola = ('Iteración 0 | Tiempo: 0.0 min\n'
               "  [X1] Error en ₿ BTCUSD: positions_get(BTCUSD) retornó None: (-4, 'Terminal: Not found') — saltando activo este ciclo\n")
    errores = ["[2026-12-06 02:16:50] Error en BTCUSD (iteración 6748568)\nRuntimeError: positions_get(BTCUSD) retornó None: (-4, 'Terminal: Not found')"] * 93
    lineas, _ = X1_demo.chequear(consola, errores, ['BTCUSD'], horas=30.0)
    texto = '\n'.join(lineas)
    assert 'Prueba 4 (sin errores): OK' in texto
    assert 'Avisos de MT5 sin responder: 1' in texto


def test_chequear_ignora_la_linea_periodica_con_equity_cero():
    consola = 'Iteración 0 | Tiempo: 0.0 min\n  Tope de OA 0.85 (OA/cupo; equity 0.00): ₿ BTCUSD 0/0\n'
    lineas, _ = X1_demo.chequear(consola, [], ['BTCUSD'], horas=1.0)
    assert 'Prueba 1 (línea periódica del tope con equity y cupo válidos): No OK aún' in '\n'.join(lineas)


def test_errores_desde_ignora_corridas_anteriores():
    errores = ('\n[2026-11-01 09:00:00] Error viejo\nTraceback\n'
               '\n[2026-12-05 10:00:00] Error nuevo\nTraceback\n')
    nuevos = X1_demo._errores_desde(errores, datetime(2026, 12, 4))
    assert len(nuevos) == 1 and 'Error nuevo' in nuevos[0]


def test_empaquetar_arma_el_zip(tmp_path, monkeypatch):
    logs = tmp_path / 'logs'
    logs.mkdir()
    (logs / 'consola_20261204_100000.log').write_text(CONSOLA_COMPLETA, encoding='utf-8')
    (logs / 'cambios_BTCUSD.jsonl').write_text('{"a": 1}\n')
    monkeypatch.setattr(X1_demo, 'CARPETA_LOGS_X1', logs)
    monkeypatch.setattr(X1_demo, 'CARPETA_ENTREGA', tmp_path / 'entrega')
    monkeypatch.setattr(X1_demo, '_foto_mt5', lambda *a: None)

    X1_demo.empaquetar()

    (ruta,) = (tmp_path / 'entrega').glob('demo_p2_*.zip')
    with zipfile.ZipFile(ruta) as z:
        nombres = set(z.namelist())
        assert {'consola/consola_20261204_100000.log', 'logs/cambios_BTCUSD.jsonl',
                'config.json', 'config.diff', 'chequeo.txt'} <= nombres
        assert 'MT5 no estuvo disponible' in z.read('chequeo.txt').decode()
