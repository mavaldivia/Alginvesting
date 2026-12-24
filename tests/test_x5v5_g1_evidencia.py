"""
[X5V5-G1] Evidencia de la prueba de extremo a extremo (scripts/X5V5_g1_evidencia.py).

Un par de activos armados a mano en una carpeta temporal (memoria, corridas, panel) con el resultado conocido: cada
comprobación sale `ok` cuando el disco trae lo esperado, `falla` cuando se rompe una cosa a la vez y `no probado` cuando la
prueba no tuvo cómo ocurrir.

    conda run -n revenAI python -m pytest tests/test_x5v5_g1_evidencia.py -q
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5V5_g1_evidencia as g1  # noqa: E402
import X5V5_panel as pn  # noqa: E402

T0 = pd.Timestamp('2026-12-23 00:00', tz='UTC')
ACTIVOS = ['BTCUSD', 'ETHUSD']


def hora(h: float) -> str:
    return (T0 + pd.Timedelta(hours=h)).strftime('%Y-%m-%dT%H:%M:%S+00:00')


def args(**cambios) -> argparse.Namespace:
    base = dict(activos=ACTIVOS, horas=24.0, minimo=2, pruebas=False, repetir=None)
    return argparse.Namespace(**{**base, **cambios})


class Mundo:
    """Carpetas de un día de prueba: memoria, corridas y panel de cada activo, con los tiempos que se le den."""

    def __init__(self, tmp: Path):
        self.ctx = g1.Ctx(destino=tmp / 'v5', hipotesis=tmp / 'hip', panel=tmp / 'v5' / 'panel', repo=tmp)
        self.mem = {a: {'hipotesis': {}, 'mejor': None, 'mejores': [], 'errores': []} for a in ACTIVOS}
        self.ini = None

    def _guardar_memoria(self, activo: str) -> None:
        ruta = self.ctx.destino / activo / 'memoria.json'
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(json.dumps(self.mem[activo]), encoding='utf-8')

    def corrida(self, activo: str, id_: str, puntaje: float, formulada: float, analizada: float, valor_inicial: float = 3000.0,
                delta: float = 24.0) -> None:
        carpeta = self.ctx.destino / activo / id_
        carpeta.mkdir(parents=True)
        ts = pd.date_range('2022-01-01', periods=3, freq='h')
        pd.DataFrame({'ts': ts, 'valor': [valor_inicial, 3010.0, 3020.0]}).to_parquet(carpeta / 'curva.parquet')
        pd.DataFrame({'ts_prevista': ts, 'ts_efectiva': ts + pd.Timedelta(hours=1), 'delta_h': delta}).to_parquet(carpeta / 'actualizaciones.parquet')
        (carpeta / 'ejecucion.json').write_text(json.dumps({'inicio': hora(formulada), 'segundos': 60 * 60 * (analizada - formulada)}), encoding='utf-8')
        (carpeta / 'corrida.json').write_text(json.dumps({'partida': {'capital': 3000.0}, 'archivos': {'curva.parquet': g1._sha(carpeta / 'curva.parquet')}}),
                                              encoding='utf-8')
        m = self.mem[activo]
        m['hipotesis'][id_] = {'paso': 'analizada', 'fallas': 0, 'formulada': hora(formulada), 'analisis': {'fecha': hora(analizada)},
                               'corrida': {'metricas': {'puntaje': puntaje}}}
        if m['mejor'] is None or puntaje > m['mejor']['puntaje']:
            m['mejor'] = {'hipotesis': id_, 'puntaje': puntaje, 'criterio': 3, 'desde': hora(analizada)}
            m['mejores'].append(dict(m['mejor']))
        self._guardar_memoria(activo)

    def abierta(self, activo: str, id_: str, formulada: float) -> None:
        self.mem[activo]['hipotesis'][id_] = {'paso': 'formulada', 'fallas': 0, 'formulada': hora(formulada), 'analisis': None, 'corrida': None}
        self._guardar_memoria(activo)

    def cerrar(self, activo: str, id_: str, puntaje: float, analizada: float) -> None:
        self.mem[activo]['hipotesis'].pop(id_)
        self.corrida(activo, id_, puntaje, analizada - 0.1, analizada)

    def partida(self) -> None:
        """Foto de inicio con lo que haya hasta ahora."""
        self.ini = {**g1.foto(ACTIVOS, self.ctx), 'ts': hora(0)}

    def panel(self, generado: float, quitar: tuple = (), publicar: bool = True) -> None:
        datos = self.ctx.panel / 'datos'
        datos.mkdir(parents=True, exist_ok=True)
        filas = [{'activo': a, 'hipotesis': p.name} for a in ACTIVOS for p in sorted((self.ctx.destino / a).glob('H*')) if p.name not in quitar]
        meta = {'generado': hora(generado), 'activos': [{'activo': a, 'mejor': (self.mem[a]['mejor'] or {}).get('hipotesis'), 'avisos': []} for a in ACTIVOS]}
        (datos / 'meta.json').write_text(json.dumps(meta), encoding='utf-8')
        (datos / 'hipotesis.json').write_text(json.dumps(filas), encoding='utf-8')
        (datos / 'curvas.json').write_text('[]', encoding='utf-8')
        if publicar:
            pn.marcar_publicado(pn.archivos_panel(self.ctx.panel), self.ctx.panel / 'publicacion.json', 'v1')

    def ahora(self) -> dict:
        return {**g1.foto(ACTIVOS, self.ctx), 'ts': hora(30)}

    def estados(self, comprobacion, **cambios) -> dict:
        return {p.nombre: p for p in comprobacion(self.ini, self.ahora(), args(**cambios), self.ctx)}


@pytest.fixture
def mundo(tmp_path) -> Mundo:
    m = Mundo(tmp_path)
    for a in ACTIVOS:
        m.corrida(a, 'H000', -1.0, -10, -9.9)
    m.partida()
    return m


def dia_completo(m: Mundo) -> None:
    """Los dos activos cierran iteraciones alternadas durante 25 horas, con una corrida inferior en cada uno."""
    m.corrida('BTCUSD', 'H001', 0.5, 1, 1.1)
    m.corrida('ETHUSD', 'H001', 0.4, 2, 2.1)
    m.corrida('BTCUSD', 'H002', 0.1, 13, 13.1)      # inferior a H001
    m.corrida('ETHUSD', 'H002', 0.9, 14, 14.1)
    m.corrida('BTCUSD', 'H003', 0.7, 25, 25.2)
    m.corrida('ETHUSD', 'H003', 0.2, 26, 26.1)      # inferior a H002
    m.panel(generado=27)


def unico(estados: dict, trozo: str):
    (p,) = [p for n, p in estados.items() if trozo in n]
    return p


# ─── A la vez y panel ────────────────────────────────────────────────────────────────────────────

def test_dos_loops_durante_un_dia_con_el_panel_al_dia(mundo):
    dia_completo(mundo)
    e = mundo.estados(g1._simultaneidad)
    assert e['Duró al menos 24 h'].estado == g1.OK and e['Los dos loops corrieron a la vez'].estado == g1.OK
    assert 'se alternan 5 veces' in e['Los dos loops corrieron a la vez'].detalle
    assert unico(mundo.estados(g1._panel_al_dia), 'panel').estado == g1.OK
    assert unico(mundo.estados(g1._hipotesis_nuevas), 'nuevas').estado == g1.OK


def test_si_un_activo_se_para_a_las_pocas_horas_no_cuenta_como_a_la_vez(mundo):
    mundo.corrida('BTCUSD', 'H001', 0.5, 1, 1.1)
    mundo.corrida('ETHUSD', 'H001', 0.4, 2, 2.1)
    mundo.corrida('BTCUSD', 'H002', 0.7, 25, 25.1)
    e = mundo.estados(g1._simultaneidad)
    assert e['Los dos loops corrieron a la vez'].estado == g1.FALLA
    assert e['Duró al menos 24 h'].estado == g1.OK


def test_un_activo_sin_hipotesis_nuevas_falla(mundo):
    mundo.corrida('BTCUSD', 'H001', 0.5, 1, 1.1)
    assert unico(mundo.estados(g1._simultaneidad), 'a la vez').estado == g1.FALLA
    p = unico(mundo.estados(g1._hipotesis_nuevas, minimo=1), 'nuevas')
    assert p.estado == g1.FALLA and 'ETHUSD: 0 hipótesis nuevas' in p.detalle


def test_una_hipotesis_sin_analizar_o_con_error_falla(mundo):
    dia_completo(mundo)
    mundo.abierta('ETHUSD', 'H004', 27)
    assert 'sin analizar H004' in unico(mundo.estados(g1._hipotesis_nuevas), 'nuevas').detalle
    mundo.mem['ETHUSD']['hipotesis'].pop('H004')
    mundo.mem['BTCUSD']['errores'].append({'hipotesis': 'H003'})
    mundo._guardar_memoria('BTCUSD')
    assert '1 errores técnicos' in unico(mundo.estados(g1._hipotesis_nuevas), 'nuevas').detalle


def test_el_panel_con_algo_sin_publicar_o_sin_una_hipotesis_falla(mundo):
    dia_completo(mundo)
    mundo.panel(generado=27, publicar=False)
    mundo.ctx.panel.joinpath('publicacion.json').write_text(json.dumps({'publicado': {}}), encoding='utf-8')
    assert 'sin publicar' in unico(mundo.estados(g1._panel_al_dia), 'panel').detalle
    mundo.panel(generado=27, quitar=('H003',))
    assert 'faltan' in unico(mundo.estados(g1._panel_al_dia), 'panel').detalle
    # `generado` no se mueve cuando el contenido de meta.json no cambia (X5V5_panel.py), así que una hora vieja no es falla
    mundo.panel(generado=20)
    assert unico(mundo.estados(g1._panel_al_dia), 'panel').estado == g1.OK


# ─── Memoria, mejor y reinicio ───────────────────────────────────────────────────────────────────

def test_la_mejor_sigue_siendo_la_misma_tras_una_corrida_inferior(mundo):
    dia_completo(mundo)
    p = unico(mundo.estados(g1._mejor_recuperada), 'inferior')
    assert p.estado == g1.OK and 'BTCUSD: mejor H003' in p.detalle and 'ETHUSD: mejor H002' in p.detalle


def test_sin_corridas_inferiores_la_mejor_no_se_probo(mundo):
    mundo.corrida('BTCUSD', 'H001', 0.5, 1, 1.1)
    mundo.corrida('ETHUSD', 'H001', 0.4, 2, 2.1)
    assert unico(mundo.estados(g1._mejor_recuperada), 'inferior').estado == g1.SIN


def test_una_inferior_que_pasa_a_ser_la_mejor_o_una_mejor_que_no_lo_es_falla(mundo):
    dia_completo(mundo)
    mundo.mem['BTCUSD']['mejor'] = {**mundo.mem['BTCUSD']['mejor'], 'hipotesis': 'H001', 'puntaje': 0.5}
    mundo._guardar_memoria('BTCUSD')
    p = unico(mundo.estados(g1._mejor_recuperada), 'inferior')
    assert p.estado == g1.FALLA and 'no es la última de su historial' in p.detalle


def test_tras_el_corte_se_retoma_lo_abierto_y_la_mejor_se_conserva(mundo):
    mundo.corrida('BTCUSD', 'H001', 0.5, 1, 1.1)
    mundo.corrida('ETHUSD', 'H001', 0.4, 2, 2.1)
    mundo.abierta('BTCUSD', 'H002', 12)
    (mundo.ctx.destino / 'BTCUSD' / '.H002.corriendo').mkdir()
    corte = {**g1.foto(ACTIVOS, mundo.ctx), 'ts': hora(12.5)}
    (mundo.ctx.destino / 'BTCUSD' / '.H002.corriendo').rmdir()
    mundo.cerrar('BTCUSD', 'H002', 0.9, 13)
    mundo.corrida('ETHUSD', 'H002', 0.3, 14, 14.1)
    p = g1._reinicio(mundo.ini, [corte], mundo.ahora(), args(), mundo.ctx)[0]
    assert p.estado == g1.OK and 'retomó H002' in p.detalle and 'corrida a medias' in p.detalle


def test_si_lo_abierto_al_cortar_no_se_cierra_o_el_loop_no_sigue_falla(mundo):
    mundo.corrida('BTCUSD', 'H001', 0.5, 1, 1.1)
    mundo.corrida('ETHUSD', 'H001', 0.4, 2, 2.1)
    mundo.abierta('BTCUSD', 'H002', 12)
    corte = {**g1.foto(ACTIVOS, mundo.ctx), 'ts': hora(12.5)}
    p = g1._reinicio(mundo.ini, [corte], mundo.ahora(), args(), mundo.ctx)[0]
    assert p.estado == g1.FALLA and 'estaba abierta al cortar y no se cerró' in p.detalle and 'no cerró ninguna iteración después del corte' in p.detalle


def test_si_la_memoria_perdio_algo_despues_del_corte_falla(mundo):
    mundo.corrida('BTCUSD', 'H001', 0.5, 1, 1.1)
    mundo.corrida('ETHUSD', 'H001', 0.4, 2, 2.1)
    corte = {**g1.foto(ACTIVOS, mundo.ctx), 'ts': hora(5)}
    mundo.mem['BTCUSD']['hipotesis'].pop('H001')
    mundo.mem['BTCUSD']['mejores'] = mundo.mem['BTCUSD']['mejores'][:1]
    mundo._guardar_memoria('BTCUSD')
    p = g1._reinicio(mundo.ini, [corte], mundo.ahora(), args(), mundo.ctx)[0]
    assert p.estado == g1.FALLA and 'H001 estaba en la memoria al cortar y ya no está' in p.detalle


def test_una_hipotesis_analizada_que_cambia_despues_del_corte_falla(mundo):
    mundo.corrida('BTCUSD', 'H001', 0.5, 1, 1.1)
    mundo.corrida('ETHUSD', 'H001', 0.4, 2, 2.1)
    corte = {**g1.foto(ACTIVOS, mundo.ctx), 'ts': hora(5)}
    mundo.mem['ETHUSD']['hipotesis']['H001']['corrida']['metricas']['puntaje'] = 0.8
    mundo._guardar_memoria('ETHUSD')
    p = g1._reinicio(mundo.ini, [corte], mundo.ahora(), args(), mundo.ctx)[0]
    assert p.estado == g1.FALLA and 'ETHUSD: H001 cambió después del corte' in p.detalle


def test_una_hipotesis_escrita_y_sin_anotar_al_cortar_se_retoma_o_falla(mundo):
    mundo.corrida('BTCUSD', 'H001', 0.5, 1, 1.1)
    mundo.corrida('ETHUSD', 'H001', 0.4, 2, 2.1)
    (mundo.ctx.hipotesis / 'BTCUSD').mkdir(parents=True)
    (mundo.ctx.hipotesis / 'BTCUSD' / 'H002.py').write_text('x', encoding='utf-8')
    corte = {**g1.foto(ACTIVOS, mundo.ctx), 'ts': hora(12.5)}
    assert corte['activos']['BTCUSD']['sin_registrar'] == ['H002']
    mundo.corrida('ETHUSD', 'H002', 0.3, 14, 14.1)
    p = g1._reinicio(mundo.ini, [corte], mundo.ahora(), args(), mundo.ctx)[0]
    assert p.estado == g1.FALLA and 'BTCUSD: H002 estaba abierta al cortar y no se cerró' in p.detalle
    mundo.corrida('BTCUSD', 'H002', 0.9, 13, 13.1)
    p = g1._reinicio(mundo.ini, [corte], mundo.ahora(), args(), mundo.ctx)[0]
    assert p.estado == g1.OK and 'corte 1, BTCUSD' in p.detalle and 'retomó H002' in p.detalle


def test_con_dos_cortes_se_revisa_cada_uno_y_solo_el_activo_cortado_debe_seguir(mundo):
    mundo.corrida('BTCUSD', 'H001', 0.5, 1, 1.1)
    mundo.corrida('ETHUSD', 'H001', 0.4, 2, 2.1)
    corte1 = {**g1.foto(ACTIVOS, mundo.ctx), 'ts': hora(3), 'cortados': ['ETHUSD']}
    mundo.corrida('ETHUSD', 'H002', 0.45, 4, 4.1)           # ETHUSD relanzado: cierra una iteración
    corte2 = {**g1.foto(ACTIVOS, mundo.ctx), 'ts': hora(5), 'cortados': ['BTCUSD']}
    mundo.corrida('BTCUSD', 'H002', 0.6, 6, 6.1)
    p = g1._reinicio(mundo.ini, [corte1, corte2], mundo.ahora(), args(), mundo.ctx)[0]
    assert p.estado == g1.OK and 'corte 1, ETHUSD' in p.detalle and 'corte 2, BTCUSD' in p.detalle
    assert 'corte 1, BTCUSD' not in p.detalle      # BTCUSD no se cortó en el primero: solo se revisa que su memoria siga igual


def test_un_corte_sin_iteraciones_despues_falla_solo_para_el_activo_cortado(mundo):
    mundo.corrida('BTCUSD', 'H001', 0.5, 1, 1.1)
    mundo.corrida('ETHUSD', 'H001', 0.4, 2, 2.1)
    corte = {**g1.foto(ACTIVOS, mundo.ctx), 'ts': hora(3), 'cortados': ['ETHUSD']}
    mundo.corrida('BTCUSD', 'H002', 0.6, 4, 4.1)             # BTCUSD siguió; ETHUSD no volvió
    p = g1._reinicio(mundo.ini, [corte], mundo.ahora(), args(), mundo.ctx)[0]
    assert p.estado == g1.FALLA and p.detalle == 'corte 1, ETHUSD: no cerró ninguna iteración después del corte'


def test_sin_cortes_el_reinicio_no_se_probo(mundo):
    assert g1._reinicio(mundo.ini, [], mundo.ahora(), args(), mundo.ctx)[0].estado == g1.SIN


# ─── Corridas, cuenta y lo que no debe cambiar ───────────────────────────────────────────────────

def test_cada_corrida_nueva_parte_con_el_capital(mundo):
    dia_completo(mundo)
    assert unico(mundo.estados(g1._cuenta_reiniciada), 'reiniciada').estado == g1.OK
    mundo.corrida('BTCUSD', 'H004', 0.1, 27, 27.1, valor_inicial=2500.0)
    p = unico(mundo.estados(g1._cuenta_reiniciada), 'reiniciada')
    assert p.estado == g1.FALLA and 'BTCUSD H004: parte con 2,500.00' in p.detalle


def test_un_archivo_cambiado_despues_de_la_corrida_se_nota(mundo):
    dia_completo(mundo)
    assert unico(mundo.estados(g1._integridad), 'anotó').estado == g1.OK
    pd.DataFrame({'ts': [pd.Timestamp('2022-01-01')], 'valor': [1.0]}).to_parquet(mundo.ctx.destino / 'ETHUSD' / 'H002' / 'curva.parquet')
    p = unico(mundo.estados(g1._integridad), 'anotó')
    assert p.estado == g1.FALLA and 'ETHUSD H002/curva.parquet' in p.detalle


def test_una_corrida_anterior_tocada_falla(mundo):
    dia_completo(mundo)
    p = unico(mundo.estados(g1._integridad), 'anterior')
    assert p.estado == g1.OK and '2 corridas anteriores iguales' in p.detalle
    (mundo.ctx.destino / 'BTCUSD' / 'H000' / 'corrida.json').write_text(json.dumps({'partida': {'capital': 3000.0}, 'archivos': {}, 'otra': 1}), encoding='utf-8')
    p = unico(mundo.estados(g1._integridad), 'anterior')
    assert p.estado == g1.FALLA and 'BTCUSD H000' in p.detalle


def test_una_corrida_anterior_borrada_por_quedar_fuera_de_las_8_no_es_una_alteracion(mundo):
    import shutil
    dia_completo(mundo)
    shutil.rmtree(mundo.ctx.destino / 'BTCUSD' / 'H000')
    p = unico(mundo.estados(g1._integridad), 'anterior')
    assert p.estado == g1.FALLA and 'BTCUSD H000' in p.detalle                      # sin la marca, falta una corrida
    mundo.mem['BTCUSD']['hipotesis']['H000']['descartada'] = {'fecha': hora(20), 'puesto': 9, 'razon': 'fuera de las 8 mejores'}
    mundo._guardar_memoria('BTCUSD')
    p = unico(mundo.estados(g1._integridad), 'anterior')
    assert p.estado == g1.OK
    mundo.mem['BTCUSD']['hipotesis']['H000'].pop('descartada')   # una repetida retirada sin carpeta tampoco lo es
    mundo.mem['BTCUSD']['hipotesis']['H000']['retirada'] = {'razon': 'repetida de H001', 'repetida_de': 'H001', 'carpeta_borrada': True}
    mundo._guardar_memoria('BTCUSD')
    assert unico(mundo.estados(g1._integridad), 'anterior').estado == g1.OK


def test_las_actualizaciones_traen_su_hora_prevista_y_efectiva(mundo):
    mundo.corrida('BTCUSD', 'H001', 0.5, 1, 1.1, delta=24.0)
    mundo.corrida('ETHUSD', 'H001', 0.4, 2, 2.1, delta=168.0)
    p = unico(mundo.estados(g1._relojes), 'prevista')
    assert p.estado == g1.OK and 'Δ vistos (horas): 24, 168' in p.detalle and 'mayor atraso de una actualización 1.0 h' in p.detalle
    assert 'un solo Δ' not in p.detalle


def test_con_un_solo_delta_lo_dice(mundo):
    mundo.corrida('BTCUSD', 'H001', 0.5, 1, 1.1)
    assert 'con un solo Δ no se vio el cambio de frecuencia' in unico(mundo.estados(g1._relojes), 'prevista').detalle


def test_nada_a_medias_ni_temporales_del_panel(mundo):
    dia_completo(mundo)
    assert unico(mundo.estados(g1._limpieza), 'medias').estado == g1.OK
    (mundo.ctx.destino / 'ETHUSD' / '.H004.corriendo').mkdir()
    (mundo.ctx.panel / 'datos' / '.meta.json.x.tmp').write_text('', encoding='utf-8')
    p = unico(mundo.estados(g1._limpieza), 'medias')
    assert p.estado == g1.FALLA and 'ETHUSD/.H004.corriendo' in p.detalle and '.meta.json.x.tmp' in p.detalle


# ─── Avisos sin leer (git de verdad) ─────────────────────────────────────────────────────────────

def _git(carpeta: Path, *a, fecha: str | None = None) -> None:
    env = {**os.environ, 'GIT_AUTHOR_DATE': fecha, 'GIT_COMMITTER_DATE': fecha} if fecha else os.environ
    subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *a], cwd=carpeta, check=True, capture_output=True, env=env)


def test_los_loops_siguen_cerrando_iteraciones_despues_del_primer_aviso(mundo):
    assert unico(mundo.estados(g1._reporte_sin_leer), 'sin leer').estado == g1.SIN
    raiz = mundo.ctx.repo
    _git(raiz, 'init', '-q')
    (raiz / 'X5' / 'v5' / 'hipotesis' / 'BTCUSD').mkdir(parents=True)
    (raiz / 'X5' / 'v5' / 'hipotesis' / 'BTCUSD' / 'H001.py').write_text('x', encoding='utf-8')
    _git(raiz, 'add', 'X5')
    _git(raiz, 'commit', '-q', '-m', 'feat(x5-v5): hipótesis H001 de BTCUSD, guardadas por el loop', fecha=hora(3))
    mundo.corrida('BTCUSD', 'H001', 0.5, 1, 1.1)
    p = unico(mundo.estados(g1._reporte_sin_leer), 'sin leer')
    assert p.estado == g1.SIN and 'su primer aviso fue en su última iteración' in p.detalle   # no hay nada posterior que mirar
    mundo.corrida('BTCUSD', 'H002', 0.6, 4, 4.1)
    p = unico(mundo.estados(g1._reporte_sin_leer), 'sin leer')
    assert p.estado == g1.OK and 'BTCUSD: 1 avisos, 1 iteraciones cerradas después del primero' in p.detalle


def test_un_loop_que_se_para_tras_su_aviso_mientras_el_otro_sigue_falla(mundo):
    raiz = mundo.ctx.repo
    _git(raiz, 'init', '-q')
    (raiz / 'X5' / 'v5' / 'hipotesis' / 'BTCUSD').mkdir(parents=True)
    (raiz / 'X5' / 'v5' / 'hipotesis' / 'BTCUSD' / 'H001.py').write_text('x', encoding='utf-8')
    _git(raiz, 'add', 'X5')
    _git(raiz, 'commit', '-q', '-m', 'feat(x5-v5): hipótesis H001 de BTCUSD, guardadas por el loop', fecha=hora(3))
    mundo.corrida('BTCUSD', 'H001', 0.5, 1, 1.1)
    mundo.corrida('ETHUSD', 'H001', 0.4, 2, 2.1)
    mundo.corrida('ETHUSD', 'H002', 0.4, 6, 6.1)
    p = unico(mundo.estados(g1._reporte_sin_leer), 'sin leer')
    assert p.estado == g1.FALLA and 'BTCUSD: no cerró ninguna iteración después de su primer aviso y se paró 5.0 h antes que el último' in p.detalle


# ─── Línea de comandos ───────────────────────────────────────────────────────────────────────────

def test_inicio_informe_y_el_resultado_en_el_codigo_de_salida(mundo, capsys):
    ctx = mundo.ctx
    assert g1.main(['inicio', '--prueba', 't'], ctx) == 0
    assert g1.main(['inicio', '--prueba', 't'], ctx) == 1          # no pisa la foto de partida
    assert 'Ya hay un inicio' in capsys.readouterr().err
    assert g1.main(['informe', '--prueba', 't', '--horas', '0', '--minimo', '0'], ctx) == 1   # sin simultaneidad: falla
    salida = (ctx.destino / 'g1' / 't' / 'evidencia.md').read_text(encoding='utf-8')
    assert '| G1 | Los dos loops corrieron a la vez | falla |' in salida and 'sin probar' in salida


def test_informe_sin_inicio_avisa(mundo, capsys):
    assert g1.main(['informe', '--prueba', 'nada'], mundo.ctx) == 1
    assert 'Falta el `inicio`' in capsys.readouterr().err


def test_cada_corte_se_guarda_en_su_archivo_y_el_informe_los_usa(mundo, capsys):
    ctx = mundo.ctx
    g1.main(['inicio', '--prueba', 'c'], ctx)
    mundo.corrida('BTCUSD', 'H001', 0.5, 1, 1.1)
    mundo.corrida('ETHUSD', 'H001', 0.4, 2, 2.1)
    assert g1.main(['corte', '--prueba', 'c', '--cortado', 'BTCUSD'], ctx) == 0
    assert g1.main(['corte', '--prueba', 'c'], ctx) == 0
    carpeta = ctx.destino / 'g1' / 'c'
    assert sorted(p.name for p in carpeta.glob('corte_*.json')) == ['corte_1.json', 'corte_2.json']
    assert json.loads((carpeta / 'corte_1.json').read_text(encoding='utf-8'))['cortados'] == ['BTCUSD']
    assert json.loads((carpeta / 'corte_2.json').read_text(encoding='utf-8'))['cortados'] == ACTIVOS
    g1.main(['informe', '--prueba', 'c', '--horas', '0', '--minimo', '0'], ctx)
    assert 'corte 1, BTCUSD' in (carpeta / 'evidencia.md').read_text(encoding='utf-8')
