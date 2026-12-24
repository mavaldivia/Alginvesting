"""
X5V5_validar.py

Valida la mejor hipótesis de un activo en el tramo reservado, una sola vez (`[X5V5-D6]`).

    python scripts/X5V5_validar.py congelar --activo BTCUSD --candidata H015 --combinacion 0 --referencia H000
    caffeinate -i python scripts/X5V5_validar.py ensayo --activo BTCUSD --candidata H015 --combinacion 0 --semillas 4
    caffeinate -i python scripts/X5V5_validar.py abrir --activo BTCUSD --candidata H015 --combinacion 0
    python scripts/X5V5_validar.py estado --activo BTCUSD --candidata H015 --combinacion 0

ESTE SCRIPT ABRE EL TRAMO RESERVADO (`abrir`). No lo corre la sesión que formula hipótesis ni el loop: ver
`X5V5_panel_reservado.py`. Mirar el tramo para decidir qué probar le quita su valor para validar.

Tres pasos, en este orden:

1. `congelar` escribe el protocolo en `X5/v5/validacion/{ACTIVO}/{H}_c{n}_protocolo.json` (en git): qué se compara, con
   qué criterio, cómo se calcula cada cuenta, cuándo queda validada, y la huella del código y de los datos del
   aprendizaje (y la de la ficha, si el activo la tiene como archivo `X5/v5/fichas/{ACTIVO}.json`: la de BTCUSD vive en
   `X5V5_activos.py`, que ya es parte del código). Lo sella (sha256) y anota la hora. Se puede volver a congelar mientras
   el tramo no se haya abierto.
2. `ensayo` corre el mismo código sobre un tramo del aprendizaje (por defecto desde el 2026-01-01): nunca pasa velas
   desde el 2026-06-19. Sirve para encontrar errores antes del paso 3. No guarda nada.
3. `abrir` comprueba el sello y que ni el código ni los datos del aprendizaje hayan cambiado desde que se congeló, rehace
   las corridas, comprueba que la parte de aprendizaje de cada una dé lo mismo que la corrida guardada (si no calza, corta
   sin mostrar nada del tramo), calcula las dos cuentas, decide con la regla congelada y guarda el resultado en
   `resources/x5/v5/{ACTIVO}/validacion/{H}_c{n}.json` con el conteo de aperturas. Una candidata se abre una sola vez:
   la segunda vez se niega, salvo con `--otra-vez`, que queda anotada como apertura 2 (el tramo ya no es limpio).

Las dos cuentas (ambas con la política de cada semilla de la candidata, y la referencia H_0 en una sola corrida):
  - `venia`: la corrida de todo el periodo, mirada desde el corte. Parte del valor que tenía en la última vela antes del
    corte (`V0`) y sigue con lo que tenía abierto. F1 = valor final / V0; F2 = la peor caída del tramo, con el máximo
    partiendo en V0.
  - `nueva`: una cuenta de 3.000 USD que parte en el corte, sin nada abierto y con el mínimo y el máximo vistos hasta
    la víspera (`Motor.sembrar`). F1 = valor final / 3.000; F2 = la peor caída del tramo.
Con F1 y F2 de cada semilla se calcula el puntaje del criterio vigente (`X5V5_metricas.objetivos`, pesos de la ficha).
"""

import os

# Antes de cargar numpy: ver `X5V5_correr.py` (segmentation fault con `fork` y la Accelerate de Apple).
os.environ.setdefault('VECLIB_MAXIMUM_THREADS', '1')

import argparse
import hashlib
import json
import multiprocessing
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

import config as gc
import X5V4_recolectar as recolector
import X5V5_activos as activos
import X5V5_correr as cr
import X5V5_hipotesis as hip
import X5V5_metricas as mt

CUENTAS = ('venia', 'nueva')
CODIGO = ('X5V5_validar.py', 'X5V5_correr.py', 'X5V5_metricas.py', 'X5V5_motor.py', 'X5V5_activos.py', 'X5V5_niveles.py',
          'X5V5_hipotesis.py', 'X5V5_estado.py', 'X5V5_sesion.py', 'X4_v4_recolector.py', 'reglas_ordenes.py')
TOL_VALOR = 1e-6    # USD: cuánto puede separarse el valor final de una corrida rehecha de la guardada (como `realinear`)
TOL_CAIDA = 1e-9
ENSAYO_DESDE = '2026-01-01'
CARPETA_SCRIPTS = Path(__file__).resolve().parent


class ProtocoloRoto(Exception):
    """El protocolo no está, cambió después de sellarlo, o lo que sella ya no es lo mismo."""


# ─── Rutas, sello y huellas ──────────────────────────────────────────────────────────────────────

def ruta_protocolo(activo: str, candidata: str, combinacion: int, base: Path = gc.CARPETA_X5_V5_VALIDACION) -> Path:
    return Path(base) / activo / f'{candidata}_c{combinacion}_protocolo.json'


def ruta_registro(activo: str, candidata: str, combinacion: int, destino: Path = gc.CARPETA_X5_V5) -> Path:
    return Path(destino) / activo / 'validacion' / f'{candidata}_c{combinacion}.json'


def _json(obj) -> str:
    return json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True, default=str) + '\n'


def _escribir(ruta: Path, obj) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_name(f'.{ruta.name}.tmp')
    tmp.write_text(_json(obj), encoding='utf-8')
    os.replace(tmp, ruta)


def sello_de(protocolo: dict) -> str:
    return hashlib.sha256(json.dumps(protocolo, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()[:16]


def huellas_codigo() -> dict:
    return {n: cr._huella_archivo(CARPETA_SCRIPTS / n) for n in CODIGO}


def _datos_aprendizaje(huella: dict) -> dict:
    return {'h1': huella['h1']['aprendizaje'], 'm1': huella['m1']['aprendizaje']}


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


# ─── Protocolo ───────────────────────────────────────────────────────────────────────────────────

def _opciones(valores) -> dict:
    return {k: v for k, v in asdict(valores).items() if k != 'semilla'}


def armar_protocolo(activo: str, candidata: str, combinacion: int, referencia: str,
                    destino: Path = gc.CARPETA_X5_V5, carpeta_hipotesis: Path = gc.CARPETA_X5_V5_HIPOTESIS,
                    huella_datos: dict | None = None) -> dict:
    ficha = activos.ficha_de(activo)
    if ficha.propuesta:   # el tramo reservado se abre una sola vez por candidata: no con parámetros que nadie revisó
        raise ProtocoloRoto(f'la ficha de {activo} es propuesta (pesos y rangos sin revisar): revisarla y poner `propuesta` en '
                            f'`false` en su archivo antes de congelar')
    cand = hip.cargar(activo, candidata, carpeta_hipotesis)
    ref = hip.cargar(activo, referencia, carpeta_hipotesis)
    plan = hip.plan_de(cand.declaracion)
    semillas = [c for c in plan if c.combinacion == combinacion]
    if not semillas:
        raise ProtocoloRoto(f'{candidata} no tiene la combinación {combinacion} (tiene 0 a {max(c.combinacion for c in plan)})')
    if len(hip.plan_de(ref.declaracion)) != 1:
        raise ProtocoloRoto(f'{referencia} tiene variantes: la referencia tiene que ser una sola corrida')
    corrida_c = json.loads((Path(destino) / activo / candidata / 'corrida.json').read_text(encoding='utf-8'))
    corrida_r = json.loads((Path(destino) / activo / referencia / 'corrida.json').read_text(encoding='utf-8'))
    huella = huella_datos if huella_datos is not None else activos.huella_datos(activo)
    # La ficha de un activo en `FICHAS` está en `X5V5_activos.py` y ya entra con el código; la de un JSON no.
    ficha_json = {} if activo in activos.FICHAS else {'ficha_json': cr._huella_archivo(activos.ruta_ficha(activo))}
    for nombre, corrida in ((candidata, corrida_c), (referencia, corrida_r)):
        if _datos_aprendizaje(corrida['datos']) != _datos_aprendizaje(huella):
            raise ProtocoloRoto(f'los datos del aprendizaje de hoy no son los de la corrida de {nombre}: la comprobación '
                                f'previa no podría calzar')

    guardada = pd.read_parquet(Path(destino) / activo / candidata / 'corridas.parquet')
    guardada = guardada[guardada['combinacion'] == combinacion]
    o = mt.objetivos(guardada['valor_final'], guardada['peor_caida'], mt.CAPITAL, ficha.peso_valor, ficha.peso_caida,
                     ficha.peso_error)
    m_ref = mt.de_corrida(Path(destino) / activo / referencia)
    return {
        'activo': activo,
        'candidata': {'id': candidata, 'combinacion': combinacion, 'opciones': _opciones(semillas[0].valores),
                      'indices': [c.indice for c in semillas], 'semillas': [c.valores.semilla for c in semillas],
                      'huella_hipotesis': cand.huella,
                      'aprendizaje': {'puntaje': o['puntaje'], 'f1': o['f1'], 'f2': o['f2'], 'f3': o['f3'],
                                      'valor_final_promedio': float(guardada['valor_final'].mean())}},
        'referencia': {'id': referencia, 'huella_hipotesis': ref.huella,
                       'aprendizaje': {'puntaje': m_ref['puntaje'], 'valor_final': m_ref['valor_final'],
                                       'peor_caida': m_ref['peor_caida']}},
        'tramo': {'desde': ficha.reservado_desde, 'hasta': 'la última vela que haya al abrir'},
        'cuentas': {
            'venia': 'La cuenta que ya venía: la corrida de todo el periodo, mirada desde el corte. Parte del valor que '
                     'tenía en la última vela antes del corte (V0) y sigue con lo que tenía abierto. F1 = valor final / V0; '
                     'F2 = peor caída del tramo, con el máximo partiendo en V0.',
            'nueva': 'Una cuenta nueva de 3.000 USD que parte en el corte, sin nada abierto y con el mínimo y el máximo '
                     'vistos hasta la víspera. F1 = valor final / 3.000; F2 = peor caída del tramo.'},
        'criterio': {'version': mt.VERSION_CRITERIO, 'formula': 'w1 · F1 − w2 · F2 − w3 · F3',
                     'f3': 'error estándar del puntaje entre las semillas (0 para la referencia, que es una sola corrida)',
                     'pesos': {'w1': ficha.peso_valor, 'w2': ficha.peso_caida, 'w3': ficha.peso_error}},
        'regla': {'texto': 'La candidata queda validada si en las dos cuentas su puntaje es mayor que el de la referencia '
                           'y ninguna de sus semillas quema la cuenta. Si no, queda no validada. Con un empate no valida.',
                  'gana_en': list(CUENTAS), 'quemadas_max': 0},
        'comprobacion_previa': 'Con cada semilla, el aprendizaje de la corrida rehecha tiene que dar el mismo valor final '
                               f'(±{TOL_VALOR} USD) y la misma peor caída (±{TOL_CAIDA}) que la corrida guardada. Si no '
                               'calza, no se muestra nada del tramo.',
        'conteo_maximo': 1,
        'datos_aprendizaje': _datos_aprendizaje(huella),
        'codigo': huellas_codigo(),
        **ficha_json,
        'notas': ['La candidata es la ganadora de `[X5V5-D5]`, elegida con datos hasta el 2026-06-18.',
                  'No es un tramo 100 % nuevo: X5_V4 ya miró datos posteriores al 2026-06-19 en sus análisis. `[X5V5-D4]` '
                  'comparó contra ticks solo hasta el 2026-06-18.',
                  'Las 30 semillas son desfases de la primera regeneración de niveles, no azar en el mercado: son 30 '
                  'maneras de partir sobre el mismo tramo, no 30 tramos distintos. La validación es un solo camino de precios.',
                  'El `review` de egm del protocolo lo corre Mauricio; si se abre sin él, queda anotado como pendiente.']}


def congelar(activo: str, candidata: str, combinacion: int, referencia: str, destino: Path = gc.CARPETA_X5_V5,
             carpeta_hipotesis: Path = gc.CARPETA_X5_V5_HIPOTESIS, base: Path = gc.CARPETA_X5_V5_VALIDACION,
             huella_datos: dict | None = None) -> Path:
    registro = ruta_registro(activo, candidata, combinacion, destino)
    if registro.exists() and json.loads(registro.read_text(encoding='utf-8')).get('aperturas'):
        raise ProtocoloRoto(f'{candidata} comb {combinacion} ya se abrió: sus reglas no se vuelven a congelar')
    protocolo = armar_protocolo(activo, candidata, combinacion, referencia, destino, carpeta_hipotesis, huella_datos)
    ruta = ruta_protocolo(activo, candidata, combinacion, base)
    _escribir(ruta, {'protocolo': protocolo, 'sello': sello_de(protocolo), 'sellado_en': _ahora()})
    return ruta


def cargar_protocolo(activo: str, candidata: str, combinacion: int, base: Path = gc.CARPETA_X5_V5_VALIDACION) -> dict:
    ruta = ruta_protocolo(activo, candidata, combinacion, base)
    if not ruta.exists():
        raise ProtocoloRoto(f'no hay protocolo congelado en {ruta}: primero `congelar`')
    sellado = json.loads(ruta.read_text(encoding='utf-8'))
    if sello_de(sellado['protocolo']) != sellado['sello']:
        raise ProtocoloRoto('el protocolo no calza con su sello: se tocó después de congelarlo')
    return sellado


def verificar(sellado: dict, destino: Path = gc.CARPETA_X5_V5, carpeta_hipotesis: Path = gc.CARPETA_X5_V5_HIPOTESIS,
              huella_datos: dict | None = None) -> None:
    """Lo congelado sigue siendo lo que se va a correr: código, hipótesis, pesos de la ficha y datos del aprendizaje. Si el
    protocolo trae `ficha_json`, el archivo de la ficha tampoco puede haber cambiado (ni sus notas ni `propuesta`)."""
    p = sellado['protocolo']
    activo, problemas = p['activo'], []
    for nombre, huella in huellas_codigo().items():
        if p['codigo'].get(nombre) != huella:
            problemas.append(f'cambió el código {nombre}')
    if 'ficha_json' in p:
        ruta = activos.ruta_ficha(activo)
        if not ruta.exists():
            raise ProtocoloRoto(f'lo congelado ya no es lo que se va a correr: falta la ficha {ruta}')
        if cr._huella_archivo(ruta) != p['ficha_json']:
            problemas.append(f'cambió la ficha {ruta.name}')
    for clave in ('candidata', 'referencia'):
        try:
            cambio = hip.cargar(activo, p[clave]['id'], carpeta_hipotesis).huella != p[clave]['huella_hipotesis']
        except hip.HipotesisInvalida:   # su propio sello: el archivo cambió después de sellarla
            cambio = True
        if cambio:
            problemas.append(f'cambió el archivo de {p[clave]["id"]}')
    ficha = activos.ficha_de(activo)
    pesos = {'w1': ficha.peso_valor, 'w2': ficha.peso_caida, 'w3': ficha.peso_error}
    if pesos != p['criterio']['pesos'] or mt.VERSION_CRITERIO != p['criterio']['version']:
        problemas.append('cambió el criterio o sus pesos')
    if ficha.reservado_desde != p['tramo']['desde']:
        problemas.append('cambió la fecha en que parte el tramo reservado')
    huella = huella_datos if huella_datos is not None else activos.huella_datos(activo)
    if _datos_aprendizaje(huella) != p['datos_aprendizaje']:
        problemas.append('cambiaron los datos del aprendizaje')
    if problemas:
        raise ProtocoloRoto('lo congelado ya no es lo que se va a correr: ' + '; '.join(problemas) + '. Hay que volver a '
                            'congelar (y a revisar) antes de abrir.')


# ─── Las dos cuentas ─────────────────────────────────────────────────────────────────────────────

def _fila(m: dict, base: float) -> dict:
    return {'rel': m['valor_final'] / base, 'valor_final': m['valor_final'], 'base': base, 'resultado': m['valor_final'] - base,
            'peor_caida': m['peor_caida'], 'compras': m['compras'], 'max_oa': m['max_oa'], 'quemada': m['quemada']}


def _fila_quemada(base: float) -> dict:
    """Cuenta que ya estaba quemada al partir el tramo: vale 0 y su caída es total."""
    return {'rel': 0.0, 'valor_final': 0.0, 'base': base, 'resultado': -base, 'peor_caida': 1.0, 'compras': 0, 'max_oa': 0,
            'quemada': True}


def cuentas_de_una_corrida(activo: str, cargada: hip.Cargada, valores, datos: tuple, corte_real: pd.Timestamp,
                           corte_tramo: pd.Timestamp, fin: pd.Timestamp | None) -> dict:
    """Corre una semilla (o la referencia) y devuelve su `aprendizaje` (para la comprobación previa) y sus dos cuentas.
    `fin`: no se pasan velas desde ahí (el ensayo lo pone en el corte real, así nunca ve el tramo reservado)."""
    velas, minutos, mercado = datos
    if fin is not None:
        velas = velas[velas.index < fin]

    sim, params, decl = cr._armar(cargada, valores, datos)
    res = sim.correr(velas)
    aprendizaje, reservado = cr._tablas(sim, res, corte_real)
    comprobacion = cr._metricas(activo, aprendizaje, res, corte_real, params, decl)
    curva = pd.concat([aprendizaje['curva'], reservado['curva']], ignore_index=True)
    eventos = pd.concat([aprendizaje['eventos'], reservado['eventos']], ignore_index=True)
    antes = curva[curva['ts'] < corte_tramo]
    tramo = curva[curva['ts'] >= corte_tramo].reset_index(drop=True)
    quemado = res['ts_quemado']
    base = float(antes['valor'].iloc[-1])
    if (quemado is not None and quemado < corte_tramo) or tramo.empty or base <= 0:
        venia = _fila_quemada(max(base, 0.0))
    else:
        m = mt.de_tablas(activo, tramo, eventos[eventos['ts'] >= corte_tramo].reset_index(drop=True), capital=base,
                         nivel_riesgo=decl['nivel_riesgo'], quemada=quemado is not None)
        venia = _fila(m, base)

    previo = velas[velas.index < corte_tramo]
    nueva_velas = velas[velas.index >= corte_tramo]
    sim2, params2, decl2 = cr._armar(cargada, valores, datos)
    sim2.sembrar(float(previo['Close'].iloc[-1]), float(previo['Low'].min()), float(previo['High'].max()))
    res2 = sim2.correr(nueva_velas)
    m2 = mt.de_tablas(activo, cr.tabla_curva(sim2.horas), cr.tabla_eventos(res2['operaciones'], sim2.L),
                      capital=params2.capital, nivel_riesgo=decl2['nivel_riesgo'], quemada=res2['ts_quemado'] is not None)
    return {'aprendizaje': {'valor_final': comprobacion['valor_final'], 'peor_caida': comprobacion['peor_caida']},
            'venia': venia, 'nueva': _fila(m2, params2.capital)}


_CTX: dict = {}   # lo que heredan los procesos de la pool (fork)


def _una_semilla(i: int) -> dict:
    c = _CTX
    return cuentas_de_una_corrida(c['activo'], c['cand'], c['plan'][i].valores, c['datos'], c['corte_real'],
                                  c['corte_tramo'], c['fin'])


def _correr_semillas(indices: list, procesos: int) -> list:
    if procesos <= 1 or len(indices) <= 1:
        return [_una_semilla(i) for i in indices]
    t0 = ultimo = time.time()
    salida = {}
    with ProcessPoolExecutor(max_workers=min(procesos, len(indices)), mp_context=multiprocessing.get_context('fork')) as pool:
        futuros = {pool.submit(_una_semilla, i): i for i in indices}
        try:
            for f in as_completed(futuros):
                salida[futuros[f]] = f.result()
                ahora = time.time()
                if len(salida) == len(indices) or ahora - ultimo >= 10:
                    ultimo = ahora
                    faltan = (ahora - t0) / len(salida) * (len(indices) - len(salida))
                    print(f'  {len(salida)}/{len(indices)} semillas, faltan unos {faltan / 60:.0f} min', flush=True)
        except BaseException:
            for f in futuros:
                f.cancel()
            raise
    return [salida[i] for i in indices]


# ─── Comprobación, resumen y regla ───────────────────────────────────────────────────────────────

def comprobar(protocolo: dict, semillas: list, referencia: dict, destino: Path = gc.CARPETA_X5_V5) -> dict:
    """La parte de aprendizaje de cada corrida rehecha contra la guardada. Levanta `ProtocoloRoto` si alguna no calza;
    el mensaje no trae nada del tramo."""
    activo = protocolo['activo']
    guardadas = pd.read_parquet(Path(destino) / activo / protocolo['candidata']['id'] / 'corridas.parquet').set_index('indice')
    esperadas = [(f'{protocolo["candidata"]["id"]} semilla {s}', guardadas.loc[i, 'valor_final'], guardadas.loc[i, 'peor_caida'])
                 for i, s in zip(protocolo['candidata']['indices'], protocolo['candidata']['semillas'])]
    m = mt.de_corrida(Path(destino) / activo / protocolo['referencia']['id'])
    esperadas.append((protocolo['referencia']['id'], m['valor_final'], m['peor_caida']))
    rehechas = [s['aprendizaje'] for s in semillas] + [referencia['aprendizaje']]
    dif_v = dif_c = 0.0
    malas = []
    for (nombre, v, c), r in zip(esperadas, rehechas):
        dv, dc = abs(r['valor_final'] - v), abs(r['peor_caida'] - c)
        dif_v, dif_c = max(dif_v, dv), max(dif_c, dc)
        if dv > TOL_VALOR or dc > TOL_CAIDA:
            malas.append(nombre)
    if malas:
        raise ProtocoloRoto('la corrida rehecha no calza con la guardada en el aprendizaje (' + ', '.join(malas) + '): ¿cambió '
                            'el código o los datos? No se mostró nada del tramo ni se contó la apertura.')
    return {'corridas': len(esperadas), 'max_diferencia_valor': dif_v, 'max_diferencia_caida': dif_c}


def resumen(filas: list, ficha) -> dict:
    """Las filas (una por semilla) de una cuenta, con el puntaje del criterio vigente sobre F1 = valor final / base."""
    o = mt.objetivos([f['rel'] for f in filas], [f['peor_caida'] for f in filas], 1.0, ficha.peso_valor, ficha.peso_caida,
                     ficha.peso_error)
    resultado = [f['resultado'] for f in filas]
    return {'n': len(filas), **o, 'resultado_promedio': float(np.mean(resultado)), 'resultado_min': float(np.min(resultado)),
            'resultado_max': float(np.max(resultado)), 'valor_final_promedio': float(np.mean([f['valor_final'] for f in filas])),
            'base_promedio': float(np.mean([f['base'] for f in filas])), 'peor_caida_max': float(max(f['peor_caida'] for f in filas)),
            'quemadas': int(sum(f['quemada'] for f in filas)), 'compras_promedio': float(np.mean([f['compras'] for f in filas])),
            'max_oa': int(max(f['max_oa'] for f in filas))}


def decidir(regla: dict, cuentas: dict) -> dict:
    detalle = {}
    for c in regla['gana_en']:
        cand, ref = cuentas[c]['candidata'], cuentas[c]['referencia']
        detalle[c] = {'puntaje_candidata': cand['puntaje'], 'puntaje_referencia': ref['puntaje'],
                      'gana': bool(cand['puntaje'] > ref['puntaje']), 'quemadas': cand['quemadas'],
                      'sin_quemadas': bool(cand['quemadas'] <= regla['quemadas_max'])}
    return {'validada': all(d['gana'] and d['sin_quemadas'] for d in detalle.values()), 'detalle': detalle}


def ejecutar(protocolo: dict, datos: tuple, corte_tramo: pd.Timestamp, fin: pd.Timestamp | None, procesos: int,
             semillas: int | None = None, destino: Path = gc.CARPETA_X5_V5,
             carpeta_hipotesis: Path = gc.CARPETA_X5_V5_HIPOTESIS) -> dict:
    """Corre la candidata (todas sus semillas, o las primeras `semillas`) y la referencia, comprueba el aprendizaje y arma
    el resumen de cada cuenta y el veredicto. Es lo mismo en el ensayo y en la apertura: cambian `corte_tramo` y `fin`."""
    activo = protocolo['activo']
    ficha = activos.ficha_de(activo)
    cand = hip.cargar(activo, protocolo['candidata']['id'], carpeta_hipotesis)
    ref = hip.cargar(activo, protocolo['referencia']['id'], carpeta_hipotesis)
    plan = hip.plan_de(cand.declaracion)
    indices = protocolo['candidata']['indices'][:semillas] if semillas else protocolo['candidata']['indices']
    corte_real = pd.Timestamp(ficha.reservado_desde)
    _CTX.update(activo=activo, cand=cand, plan=plan, datos=datos, corte_real=corte_real, corte_tramo=corte_tramo, fin=fin)

    print(f'{activo} {cand.id} comb {protocolo["candidata"]["combinacion"]}: {len(indices)} semillas + {ref.id}; '
          f'tramo desde {corte_tramo:%Y-%m-%d}; procesos {procesos}', flush=True)
    filas = _correr_semillas(indices, procesos)
    valores_ref = hip.plan_de(ref.declaracion)[0].valores
    fila_ref = cuentas_de_una_corrida(activo, ref, valores_ref, datos, corte_real, corte_tramo, fin)

    proto = dict(protocolo, candidata=dict(protocolo['candidata'], indices=indices,
                                           semillas=protocolo['candidata']['semillas'][:len(indices)]))
    comprobacion = comprobar(proto, filas, fila_ref, destino)
    cuentas = {c: {'candidata': resumen([f[c] for f in filas], ficha), 'referencia': resumen([fila_ref[c]], ficha)}
               for c in CUENTAS}
    return {'comprobacion': comprobacion, 'cuentas': cuentas, 'veredicto': decidir(protocolo['regla'], cuentas),
            'por_semilla': [{'semilla': s, **{c: f[c] for c in CUENTAS}} for s, f in zip(proto['candidata']['semillas'], filas)],
            'referencia': {c: fila_ref[c] for c in CUENTAS}}


# ─── Salida ──────────────────────────────────────────────────────────────────────────────────────

def _tabla(r: dict, protocolo: dict) -> str:
    cand, ref = protocolo['candidata']['id'], protocolo['referencia']['id']
    lineas = [f'Comprobación previa: {r["comprobacion"]["corridas"]} corridas calzan con las guardadas '
              f'(diferencia máxima {r["comprobacion"]["max_diferencia_valor"]:.2e} USD y {r["comprobacion"]["max_diferencia_caida"]:.2e} de caída).']
    for c in CUENTAS:
        lineas.append(f'\nCuenta {c}:')
        lineas.append(f'  {"":6} {"puntaje":>8} {"F1":>7} {"F2":>7} {"F3":>7} {"resultado USD":>14} {"mín":>9} {"máx":>9} {"quemadas":>9}')
        for nombre, k in ((cand, 'candidata'), (ref, 'referencia')):
            x = r['cuentas'][c][k]
            lineas.append(f'  {nombre:6} {x["puntaje"]:8.3f} {x["f1"]:7.3f} {x["f2"]:7.3f} {x["f3"]:7.3f} '
                          f'{x["resultado_promedio"]:14,.0f} {x["resultado_min"]:9,.0f} {x["resultado_max"]:9,.0f} {x["quemadas"]:>5}/{x["n"]}')
        d = r['veredicto']['detalle'][c]
        lineas.append(f'  {"gana la candidata" if d["gana"] else "no gana la candidata"}'
                      + ('' if d['sin_quemadas'] else f' y quema {d["quemadas"]} cuentas'))
    lineas.append('\nVeredicto: ' + ('VALIDADA' if r['veredicto']['validada'] else 'NO VALIDADA'))
    return '\n'.join(lineas)


# ─── Pasos ───────────────────────────────────────────────────────────────────────────────────────

def ensayo(activo: str, candidata: str, combinacion: int, desde: str = ENSAYO_DESDE, semillas: int | None = 4,
           procesos: int = 1, destino: Path = gc.CARPETA_X5_V5, base: Path = gc.CARPETA_X5_V5_VALIDACION,
           datos: tuple | None = None, carpeta_hipotesis: Path = gc.CARPETA_X5_V5_HIPOTESIS) -> dict:
    """El mismo código sobre un tramo del aprendizaje: desde `desde` hasta el corte real, sin pasarle velas del reservado.
    No guarda nada y no toca el conteo."""
    ficha = activos.ficha_de(activo)
    corte_real = pd.Timestamp(ficha.reservado_desde)
    if pd.Timestamp(desde) >= corte_real:
        raise ProtocoloRoto(f'el ensayo tiene que partir antes del {ficha.reservado_desde}')
    protocolo = cargar_protocolo(activo, candidata, combinacion, base)['protocolo']
    datos = datos if datos is not None else cr._cargar(activo, ficha.inicio)
    r = ejecutar(protocolo, datos, pd.Timestamp(desde), corte_real, procesos, semillas, destino, carpeta_hipotesis)
    print(f'\nENSAYO sobre el aprendizaje, desde {desde} hasta {ficha.reservado_desde} (no es el tramo reservado):\n' + _tabla(r, protocolo))
    return r


def abrir(activo: str, candidata: str, combinacion: int, procesos: int | None = None, otra_vez: bool = False,
          destino: Path = gc.CARPETA_X5_V5, carpeta_hipotesis: Path = gc.CARPETA_X5_V5_HIPOTESIS,
          base: Path = gc.CARPETA_X5_V5_VALIDACION, datos: tuple | None = None, huella: dict | None = None) -> dict:
    """Abre el tramo reservado: la única función que le pasa velas desde el corte. Guarda el resultado y cuenta la apertura."""
    sellado = cargar_protocolo(activo, candidata, combinacion, base)
    huella = huella if huella is not None else activos.huella_datos(activo)
    verificar(sellado, destino, carpeta_hipotesis, huella)
    ruta = ruta_registro(activo, candidata, combinacion, destino)
    registro = json.loads(ruta.read_text(encoding='utf-8')) if ruta.exists() else {'aperturas': []}
    if registro['aperturas'] and not otra_vez:
        a = registro['aperturas'][0]
        raise ProtocoloRoto(f'{candidata} comb {combinacion} ya se abrió ({a["abierto_en"]}): se abre una sola vez. '
                            f'Otra mirada gasta el tramo; si de verdad hace falta, `--otra-vez` la anota como apertura '
                            f'{len(registro["aperturas"]) + 1}.')
    protocolo = sellado['protocolo']
    ficha = activos.ficha_de(activo)
    t0 = time.time()
    datos = datos if datos is not None else cr._cargar(activo, ficha.inicio)
    r = ejecutar(protocolo, datos, pd.Timestamp(ficha.reservado_desde), None, procesos or os.cpu_count() or 1, None, destino,
                 carpeta_hipotesis)
    apertura = {'n': len(registro['aperturas']) + 1, 'abierto_en': _ahora(), 'segundos': round(time.time() - t0, 1),
                'datos': {'corte': huella['corte'], 'h1': huella['h1'], 'm1': huella['m1']},
                'version_codigo': recolector.version_codigo(), **r}
    registro.update(activo=activo, candidata=candidata, combinacion=combinacion, referencia=protocolo['referencia']['id'],
                    regla=protocolo['regla']['texto'], sello=sellado['sello'], sellado_en=sellado['sellado_en'])
    registro['aperturas'].append(apertura)
    _escribir(ruta, registro)
    print(_tabla(r, protocolo) + f'\n\nApertura {apertura["n"]} guardada en {ruta}')
    return registro


def estado(activo: str, candidata: str, combinacion: int, destino: Path = gc.CARPETA_X5_V5,
           base: Path = gc.CARPETA_X5_V5_VALIDACION) -> str:
    """Si está congelada y cuántas veces se abrió. No muestra cifras del tramo."""
    ruta = ruta_protocolo(activo, candidata, combinacion, base)
    if not ruta.exists():
        return f'{candidata} comb {combinacion}: sin protocolo congelado.'
    sellado = json.loads(ruta.read_text(encoding='utf-8'))
    registro = ruta_registro(activo, candidata, combinacion, destino)
    aperturas = json.loads(registro.read_text(encoding='utf-8'))['aperturas'] if registro.exists() else []
    texto = f'{candidata} comb {combinacion}: congelada el {sellado["sellado_en"]} (sello {sellado["sello"]}); '
    if not aperturas:
        return texto + 'sin abrir (conteo 0).'
    return texto + f'abierta {len(aperturas)} vez/veces, la primera el {aperturas[0]["abierto_en"]}.'


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Valida la mejor hipótesis en el tramo reservado (abre el tramo con `abrir`).')
    ap.add_argument('paso', choices=['congelar', 'ensayo', 'abrir', 'estado'])
    ap.add_argument('--activo', default='BTCUSD')
    ap.add_argument('--candidata', required=True, help='por ejemplo H015')
    ap.add_argument('--combinacion', type=int, default=0)
    ap.add_argument('--referencia', default='H000')
    ap.add_argument('--procesos', type=int, default=None)
    ap.add_argument('--semillas', type=int, default=4, help='solo en el ensayo: cuántas semillas correr')
    ap.add_argument('--desde', default=ENSAYO_DESDE, help='solo en el ensayo: donde parte el tramo de prueba')
    ap.add_argument('--otra-vez', action='store_true', help='abrir una candidata que ya se abrió (queda anotado)')
    a = ap.parse_args(argv)
    try:
        if a.paso == 'congelar':
            print(f'Congelado en {congelar(a.activo, a.candidata, a.combinacion, a.referencia)}')
        elif a.paso == 'ensayo':
            ensayo(a.activo, a.candidata, a.combinacion, a.desde, a.semillas, a.procesos or os.cpu_count() or 1)
        elif a.paso == 'abrir':
            abrir(a.activo, a.candidata, a.combinacion, a.procesos, a.otra_vez)
        else:
            print(estado(a.activo, a.candidata, a.combinacion))
    except (ProtocoloRoto, KeyError, FileNotFoundError) as e:
        print(f'Error: {e.args[0] if isinstance(e, KeyError) else e}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
