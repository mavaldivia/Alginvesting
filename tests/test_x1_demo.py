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


def test_chequear_cuenta_los_cuatro_criterios():
    salida = X1_demo.chequear(CONSOLA_COMPLETA, [], ['BTCUSD'])
    texto = '\n'.join(salida)
    assert '1. Línea periódica del tope: 2 veces' in texto
    assert 'BTCUSD: máximo 9 OA; cupo entre 10 y 10; veces con OA sobre el cupo: 0' in texto
    assert '2. Cupo lleno con OE eliminadas: 1 veces' in texto
    assert '3. Cierres de OA después del primer tope: 1' in texto
    assert 'Criterios vistos: 4 de 4' in texto


def test_chequear_dice_cuales_faltan():
    consola = 'Iteración 0 | Tiempo: 0.0 min\n  Tope de OA 0.85 (OA/cupo; equity 3,000.00): ₿ BTCUSD 2/10\n'
    texto = '\n'.join(X1_demo.chequear(consola, ['[2026-12-05 10:00:00] Error en BTCUSD'], ['BTCUSD']))
    assert 'Criterios vistos: 1 de 4 (faltan: 2, 3, 4)' in texto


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
