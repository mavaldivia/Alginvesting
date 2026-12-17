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


# [X5V4-P5] Registro automático de la demo y veredicto de qué hacer con el NIVEL_RIESGO.

def _fila(desde, dias, equity, oa, cupo):
    from datetime import timedelta
    return {'hora': desde + timedelta(days=dias), 'balance': equity, 'equity': equity, 'oa': oa, 'cupo': cupo}


def _estado(desde, nivel=10, capital=3000.0):
    return {'capital_referencia': capital, 'pasos': [{'nivel': nivel, 'desde': desde.isoformat()}]}


DESDE = datetime(2026, 12, 10)
AHORA = datetime(2027, 1, 10)  # 31 días después


def _filas_sanas():
    return [_fila(DESDE, 1, 3000, 2, 10), _fila(DESDE, 10, 2900, 10, 10), _fila(DESDE, 15, 3100, 4, 10),
            _fila(DESDE, 30, 3200, 3, 10)]


def test_evaluar_paso_sube_tras_cuatro_semanas_con_el_cupo_probado():
    lineas, veredicto = X1_demo.evaluar_paso(_filas_sanas(), _estado(DESDE), '', AHORA)
    assert veredicto == 'SUBIR'
    assert 'NIVEL_RIESGO = 14' in lineas[-1]
    assert 'cupo lleno y liberado: sí' in '\n'.join(lineas)


def test_evaluar_paso_espera_si_el_cupo_nunca_se_lleno():
    filas = [_fila(DESDE, 1, 3000, 2, 10), _fila(DESDE, 30, 3200, 3, 10)]
    lineas, veredicto = X1_demo.evaluar_paso(filas, _estado(DESDE), '', AHORA)
    assert veredicto == 'ESPERAR'
    assert 'que el cupo de algún activo se llene y después se libere' in lineas[-1]


def test_evaluar_paso_baja_si_el_equity_cae_bajo_el_colchon():
    filas = _filas_sanas() + [_fila(DESDE, 20, 1400, 8, 10)]
    filas.sort(key=lambda f: f['hora'])
    lineas, veredicto = X1_demo.evaluar_paso(filas, _estado(DESDE, nivel=18), '', AHORA)
    assert veredicto == 'BAJAR'
    assert 'NIVEL_RIESGO = 10' in lineas[-1]


def test_evaluar_paso_reinicia_el_conteo_si_se_acerco_al_colchon():
    filas = _filas_sanas() + [_fila(DESDE, 25, 1700, 8, 10)]  # 57 %: entre 50 % y 60 %
    filas.sort(key=lambda f: f['hora'])
    lineas, veredicto = X1_demo.evaluar_paso(filas, _estado(DESDE), '', AHORA)
    assert veredicto == 'ESPERAR'
    assert '22 días más sin bajar de 60%' in lineas[-1]


def test_evaluar_paso_con_errores_nuevos_no_sube():
    errores = '\n[2026-12-20 10:00:00] Error en BTCUSD\nTraceback\n'
    lineas, veredicto = X1_demo.evaluar_paso(_filas_sanas(), _estado(DESDE), errores, AHORA)
    assert veredicto == 'ESPERAR'
    assert 'revisar los errores nuevos' in lineas[-1]


def test_evaluar_paso_en_el_techo_de_demo_no_sube_mas():
    _, veredicto = X1_demo.evaluar_paso(_filas_sanas(), _estado(DESDE, nivel=21), '', AHORA)
    assert veredicto == 'TECHO'


def test_registrar_nivel_anota_solo_los_cambios(monkeypatch):
    monkeypatch.setattr(X1_demo.cfg, 'NIVEL_RIESGO', 10)
    estado = X1_demo._registrar_nivel({}, DESDE)
    X1_demo._registrar_nivel(estado, AHORA)
    monkeypatch.setattr(X1_demo.cfg, 'NIVEL_RIESGO', 14)
    X1_demo._registrar_nivel(estado, AHORA)
    assert [p['nivel'] for p in estado['pasos']] == [10, 14]
    assert estado['pasos'][1]['desde'].startswith('2027-01-10')


def test_vigilar_anota_la_cuenta_y_arma_el_zip_de_la_semana(tmp_path, monkeypatch):
    import json
    import threading
    logs = tmp_path / 'logs'
    logs.mkdir()
    viejo = datetime.now().replace(microsecond=0) - __import__('datetime').timedelta(days=8)
    (logs / 'p5_estado.json').write_text(json.dumps({'ultima_entrega': viejo.isoformat()}))
    monkeypatch.setattr(X1_demo, 'CARPETA_LOGS_X1', logs)
    monkeypatch.setattr(X1_demo, 'CARPETA_ENTREGA', tmp_path / 'entrega')
    monkeypatch.setattr(X1_demo, '_foto_mt5', lambda *a: None)
    monkeypatch.setattr(X1_demo, 'INTERVALO_MUESTRA_S', 0.01)
    parar = threading.Event()
    llamadas = []

    def muestra(valores):
        llamadas.append(1)
        if len(llamadas) == 2:
            parar.set()
        return {'hora': datetime.now().isoformat(timespec='seconds'), 'balance': 3000.0, 'equity': 3000.0 + len(llamadas),
                'oa': 1, 'cupo': 10}

    monkeypatch.setattr(X1_demo, '_muestra_cuenta', muestra)
    X1_demo._vigilar(['BTCUSD'], parar)

    filas = X1_demo._leer_equity()
    assert len(filas) == 2 and filas[0]['equity'] == 3001.0
    assert json.loads((logs / 'p5_estado.json').read_text())['capital_referencia'] == 3001.0
    (ruta,) = (tmp_path / 'entrega').glob('demo_p5_*.zip')
    with zipfile.ZipFile(ruta) as z:
        assert {'p5/equity_demo.csv', 'p5/p5_estado.json'} <= set(z.namelist())
        assert 'P5 — nivel' in z.read('chequeo.txt').decode()


# [X5V4-P5] Con varios activos, cada uno se mira contra su propio cupo.

def _fila_activos(desde, dias, equity, activos):
    """activos: {'BTCUSD': (OA, cupo), ...}; oa y cupo son las sumas, como las anota `_muestra_cuenta`."""
    from datetime import timedelta
    return {'hora': desde + timedelta(days=dias), 'balance': equity, 'equity': equity,
            'oa': sum(a for a, _ in activos.values()), 'cupo': sum(c for _, c in activos.values()), 'por_activo': activos}


def test_evaluar_paso_mira_cada_activo_con_su_cupo():
    # BTCUSD llena su cupo (10/10) y lo libera; ETHUSD y TSLA no: la suma (10 de 36) nunca llega al cupo total.
    filas = [_fila_activos(DESDE, 1, 3000, {'BTCUSD': (2, 10), 'ETHUSD': (1, 13), 'TSLA': (0, 13)}),
             _fila_activos(DESDE, 10, 2900, {'BTCUSD': (10, 10), 'ETHUSD': (3, 13), 'TSLA': (5, 13)}),
             _fila_activos(DESDE, 15, 3100, {'BTCUSD': (4, 10), 'ETHUSD': (3, 13), 'TSLA': (5, 13)}),
             _fila_activos(DESDE, 30, 3200, {'BTCUSD': (3, 10), 'ETHUSD': (2, 13), 'TSLA': (4, 13)})]
    lineas, veredicto = X1_demo.evaluar_paso(filas, _estado(DESDE), '', AHORA)
    texto = '\n'.join(lineas)
    assert veredicto == 'SUBIR'
    assert 'cupo lleno y liberado en algún activo: sí' in texto
    assert 'ETHUSD: OA promedio' in texto and 'TSLA: OA promedio' in texto


def test_evaluar_paso_con_la_suma_llena_pero_ningun_activo_no_da_si():
    # Solo BTCUSD llenó su cupo y no lo liberó: falta, aunque la suma de OA baje y suba.
    filas = [_fila_activos(DESDE, 1, 3000, {'BTCUSD': (10, 10), 'ETHUSD': (3, 13)}),
             _fila_activos(DESDE, 30, 3200, {'BTCUSD': (10, 10), 'ETHUSD': (0, 13)})]
    lineas, veredicto = X1_demo.evaluar_paso(filas, _estado(DESDE), '', AHORA)
    assert veredicto == 'ESPERAR'
    assert 'cupo lleno y liberado en algún activo: no' in '\n'.join(lineas)


def test_evaluar_paso_ignora_las_filas_sin_detalle_cuando_hay_filas_con_detalle():
    # Filas de antes de `por_activo` (solo suma) mezcladas con las nuevas: la suma 36/36 no cuenta como activo.
    filas = [_fila(DESDE, 1, 3000, 36, 36), _fila(DESDE, 2, 3000, 20, 36),
             _fila_activos(DESDE, 30, 3200, {'BTCUSD': (3, 10), 'ETHUSD': (2, 13)})]
    lineas, veredicto = X1_demo.evaluar_paso(filas, _estado(DESDE), '', AHORA)
    texto = '\n'.join(lineas)
    assert veredicto == 'ESPERAR'
    assert 'todos:' not in texto


def test_agregar_fila_migra_el_csv_anterior_y_se_lee_por_activo(tmp_path, monkeypatch):
    logs = tmp_path / 'logs'
    logs.mkdir()
    (logs / 'equity_demo.csv').write_text('hora,balance,equity,oa,cupo\n2026-12-16T10:00:00,3000.0,3000.0,12,36\n')
    monkeypatch.setattr(X1_demo, 'CARPETA_LOGS_X1', logs)
    X1_demo._agregar_fila({'hora': '2026-12-17T10:00:00', 'balance': 3000.0, 'equity': 3001.0, 'oa': 8, 'cupo': 36,
                           'por_activo': 'BTCUSD:5/10;ETHUSD:3/13;TSLA:0/13'})
    antes, despues = X1_demo._leer_equity()
    assert antes['por_activo'] == {} and antes['oa'] == 12
    assert despues['por_activo'] == {'BTCUSD': (5, 10), 'ETHUSD': (3, 13), 'TSLA': (0, 13)}
    assert not (logs / 'equity_demo.csv.tmp').exists()


def test_chequear_cuenta_cierres_y_aperturas_de_cada_activo():
    consola = ('Iteración 0 | Tiempo: 0.0 min\n'
               '  Tope de OA 0.85 (OA/cupo; equity 3,000.00): ₿ BTCUSD 2/10 | Ξ ETHUSD 1/13 | ? TSLA 0/13\n'
               '  [OE > OA] ₿ BTCUSD  ticket=1\n  [OE > OA] ₿ BTCUSD  ticket=2\n  [OE > OA] ? TSLA  ticket=3\n'
               '  [OA > OC] ₿ BTCUSD  ticket=1\n')
    lineas, _ = X1_demo.chequear(consola, [], ['BTCUSD', 'ETHUSD', 'TSLA'], horas=30.0)
    texto = '\n'.join(lineas)
    assert 'BTCUSD: máximo 2 OA; cupo entre 10 y 10; cierres de OA 1, aperturas 2' in texto
    assert 'ETHUSD: máximo 1 OA; cupo entre 13 y 13; cierres de OA 0, aperturas 0' in texto
    assert 'TSLA: máximo 0 OA; cupo entre 13 y 13; cierres de OA 0, aperturas 1' in texto


def test_chequear_la_prueba_3_pide_el_cierre_en_el_activo_que_llego_al_tope():
    base = ('Iteración 0 | Tiempo: 0.0 min\n  Tope de OA 0.85 (OA/cupo; equity 3,000.00): ₿ BTCUSD 10/10 | ? TSLA 2/13\n'
            '\n\n  ₿ BTCUSD: tope de OA (10 OA, cupo 10) — 5 OE eliminadas  lotaje_total=0.05\n')
    solo_tsla, _ = X1_demo.chequear(base + '  [OA > OC] ? TSLA  ticket=9\n', [], ['BTCUSD', 'TSLA'], horas=30.0)
    con_btc, _ = X1_demo.chequear(base + '  [OA > OC] ₿ BTCUSD  ticket=9\n', [], ['BTCUSD', 'TSLA'], horas=30.0)
    assert 'Prueba 3 (cupo liberado: cierra una OA después del tope): No OK aún' in '\n'.join(solo_tsla)
    assert 'Prueba 3 (cupo liberado: cierra una OA después del tope): OK' in '\n'.join(con_btc)


def test_tope_por_activo_usa_su_nivel_y_el_resto_el_general(monkeypatch):
    monkeypatch.setattr(X1_demo.cfg, 'TOPE_OA_FRACCION', 0.85)
    monkeypatch.setattr(X1_demo.cfg, 'TOPE_OA_FRACCION_ACTIVO', {'ETHUSD': 0.5, 'TSLA': 0.5})
    assert X1_demo.cfg.tope_oa_fraccion('BTCUSD') == 0.85
    assert X1_demo.cfg.tope_oa_fraccion('ETHUSD') == 0.5
    monkeypatch.setattr(X1_demo.cfg, 'TOPE_OA_FRACCION', None)
    assert X1_demo.cfg.tope_oa_fraccion('ETHUSD') is None
