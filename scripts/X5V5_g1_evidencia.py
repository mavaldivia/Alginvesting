"""
X5V5_g1_evidencia.py

Evidencia de la prueba de extremo a extremo de X5 v5 (`[X5V5-G1]`): BTCUSD y ETHUSD con su loop corriendo a la vez durante
un día. Procedimiento completo en `docs/plans/x5v5_g1_prueba.md`.

    python scripts/X5V5_g1_evidencia.py inicio                    # foto de partida, antes de lanzar los dos loops
    python scripts/X5V5_g1_evidencia.py corte --cortado ETHUSD    # foto justo después de cortarse una sesión, antes de relanzarla
    caffeinate -i python scripts/X5V5_g1_evidencia.py informe     # junta la evidencia y dice qué se cumplió
    caffeinate -i python scripts/X5V5_g1_evidencia.py informe --pruebas --repetir ETHUSD H000

No escribe en la memoria, el panel ni las corridas: solo lee. Lo que escribe es `resources/x5/v5/g1/{prueba}/` (el
`inicio`, un `corte_N` por cada vez que se corta una sesión y `evidencia.md`). `--repetir` corre una hipótesis de nuevo
en una carpeta temporal para comparar los archivos. Sale con código 1 si alguna comprobación falla; las que no se pudieron probar no cuentan como falla, quedan dichas.

Lo que el disco no puede decir y se declara en la lista final: que no hubo intervención mientras corría y que los avisos
quedaron sin leer. Lo primero lo dice Mauricio; lo segundo se ve por el efecto (los loops siguieron cerrando iteraciones
después del primer aviso).
"""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import NamedTuple

import pandas as pd

import config as gc
import X5V5_metricas as mt
import X5V5_panel as pn

ACTIVOS = ('BTCUSD', 'ETHUSD')
OK, FALLA, SIN = 'ok', 'falla', 'no probado'
COBERTURA_MINIMA = 0.8   # fracción del tiempo de la prueba en que los dos loops tuvieron actividad a la vez
ESPERA_FIN_H = 1.0       # un loop que se paró más de esto antes que el último en cerrar iteraciones se dio por detenido

# Qué pruebas del repositorio respaldan cada prueba de aceptación del apartado 8 del encargo.
PRUEBAS_PA = {
    'PA1': ['tests/test_x5v5_niveles.py', '-k', '101_niveles or ocho_elegibles'],
    'PA2': ['tests/test_x5v5_estado.py', 'tests/test_x5v5_niveles.py', 'tests/test_x5v5_correr.py'],
    'PA3': ['tests/test_x5v5_reloj.py'],
    'PA4': ['tests/test_x5v5_memoria.py', 'tests/test_x5v5_iteracion.py'],
}


class Ctx(NamedTuple):
    destino: Path = gc.CARPETA_X5_V5
    hipotesis: Path = gc.CARPETA_X5_V5_HIPOTESIS
    panel: Path = pn.SALIDA
    repo: Path = gc.BASE_DIR


class Prueba(NamedTuple):
    pa: str
    nombre: str
    estado: str
    detalle: str


# ─── Lectura ─────────────────────────────────────────────────────────────────────────────────────

def _utc(x) -> pd.Timestamp:
    t = pd.Timestamp(x)
    return t.tz_localize('UTC') if t.tzinfo is None else t.tz_convert('UTC')


def _leer(ruta: Path):
    return json.loads(ruta.read_text(encoding='utf-8')) if ruta.exists() else None


def _sha(ruta: Path) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest()[:16]


def _puntaje(e: dict):
    return ((e.get('corrida') or {}).get('metricas') or {}).get('puntaje')


def _o_menos_infinito(x) -> float:
    return float('-inf') if x is None else x


def _git(ctx: Ctx, *args: str) -> str:
    r = subprocess.run(['git', *args], cwd=ctx.repo, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ''


def _foto_activo(a: str, ctx: Ctx) -> dict:
    mem = _leer(ctx.destino / a / 'memoria.json') or {}
    raiz = ctx.destino / a
    return {
        'hipotesis': {h: {'paso': e['paso'], 'puntaje': _puntaje(e), 'formulada': e.get('formulada'),
                          'analizada': (e.get('analisis') or {}).get('fecha'), 'fallas': e.get('fallas', 0)}
                      for h, e in mem.get('hipotesis', {}).items()},
        'mejor': (mem.get('mejor') or {}).get('hipotesis'),
        'mejor_puntaje': (mem.get('mejor') or {}).get('puntaje'),
        'mejores': mem.get('mejores', []),
        'errores': len(mem.get('errores', [])),
        'corridas': {p.name: _sha(p / 'corrida.json') for p in mt.corridas(a, ctx.destino)},
        'corriendo': sorted(p.name for p in raiz.glob('.H*.corriendo')) if raiz.exists() else [],
        # el archivo de la hipótesis ya existe y la memoria todavía no lo anotó (un corte justo ahí lo deja así)
        'sin_registrar': sorted(p.stem for p in (ctx.hipotesis / a).glob('H*.py') if p.stem not in mem.get('hipotesis', {})),
    }


def _marcas_reservado(activos: list, ctx: Ctx) -> dict:
    """Fecha de modificación de lo que el loop no debe tocar: lo que arma el panel del tramo reservado y las validaciones."""
    def mtime(ruta: Path):
        return ruta.stat().st_mtime if ruta.exists() else None
    marcas = {f'datos/{n}': mtime(ctx.panel / 'datos' / n) for n in ('reservado.json', 'validacion.json')}
    for a in activos:
        archivos = [p for p in (ctx.destino / a / 'validacion').rglob('*') if p.is_file()]
        marcas[f'{a}/validacion'] = max((p.stat().st_mtime for p in archivos), default=None)
    return marcas


def foto(activos: list, ctx: Ctx) -> dict:
    return {'ts': pd.Timestamp.now('UTC').strftime('%Y-%m-%dT%H:%M:%SZ'), 'git': _git(ctx, 'rev-parse', 'HEAD'),
            'activos': {a: _foto_activo(a, ctx) for a in activos}, 'reservado': _marcas_reservado(activos, ctx)}


def _nuevas(a: str, ini: dict, ahora: dict) -> list:
    return [h for h in ahora['activos'][a]['hipotesis'] if h not in ini['activos'][a]['hipotesis']]


# ─── Comprobaciones ──────────────────────────────────────────────────────────────────────────────

def _ejecuciones(a: str, ids: list, ctx: Ctx) -> list:
    """(inicio, fin) del cómputo de cada corrida, de `ejecucion.json`."""
    out = []
    for h in ids:
        j = _leer(ctx.destino / a / h / 'ejecucion.json')
        if j:
            t = _utc(j['inicio'])
            out.append((t, t + pd.Timedelta(seconds=j['segundos'])))
    return out


def _solape(x: tuple, y: tuple) -> pd.Timedelta:
    return max(pd.Timedelta(0), min(x[1], y[1]) - max(x[0], y[0]))


def _simultaneidad(ini: dict, ahora: dict, args, ctx: Ctx) -> list:
    ventanas, nuevas = {}, {a: _nuevas(a, ini, ahora) for a in args.activos}
    for a in args.activos:
        hs = ahora['activos'][a]['hipotesis']
        marcas = [_utc(t) for h in nuevas[a] for t in (hs[h]['formulada'], hs[h]['analizada']) if t]
        ventanas[a] = (min(marcas), max(marcas)) if marcas else None
    sin = [a for a in args.activos if ventanas[a] is None]
    if sin:
        return [Prueba('G1', 'Los dos loops corrieron a la vez', FALLA, f'sin hipótesis nuevas en {", ".join(sin)}')]
    inicio = _utc(ini['ts'])
    fin = max(v[1] for v in ventanas.values())
    duracion = fin - inicio
    pares = [(a, b) for i, a in enumerate(args.activos) for b in args.activos[i + 1:]]
    cobertura = min(_solape(ventanas[a], ventanas[b]) / duracion for a, b in pares) if pares else 1.0
    calculo = sum((_solape(x, y) for a, b in pares for x in _ejecuciones(a, nuevas[a], ctx) for y in _ejecuciones(b, nuevas[b], ctx)),
                  pd.Timedelta(0))
    cierres = sorted((_utc(ahora['activos'][a]['hipotesis'][h]['analizada']), a) for a in args.activos for h in nuevas[a]
                     if ahora['activos'][a]['hipotesis'][h]['analizada'])
    cambios = sum(1 for (_, x), (_, y) in zip(cierres, cierres[1:]) if x != y)
    horas = duracion.total_seconds() / 3600
    detalle = (f'duración {horas:.1f} h (de {inicio:%Y-%m-%d %H:%M} a {fin:%Y-%m-%d %H:%M} UTC); los dos con actividad a la vez '
               f'el {cobertura:.0%} del tiempo; los cierres se alternan {cambios} veces; cálculo en paralelo '
               f'{calculo.total_seconds():.0f} s')
    pruebas = [Prueba('G1', f'Duró al menos {args.horas:g} h', OK if horas >= args.horas else FALLA, f'{horas:.1f} h')]
    pruebas.append(Prueba('G1', 'Los dos loops corrieron a la vez', OK if cobertura >= COBERTURA_MINIMA else FALLA, detalle))
    return pruebas


def _hipotesis_nuevas(ini: dict, ahora: dict, args, ctx: Ctx) -> list:
    problemas, partes = [], []
    for a in args.activos:
        nuevas = _nuevas(a, ini, ahora)
        hs = ahora['activos'][a]['hipotesis']
        partes.append(f'{a} {len(nuevas)}')
        if len(nuevas) < args.minimo:
            problemas.append(f'{a}: {len(nuevas)} hipótesis nuevas, se pedían {args.minimo}')
        abiertas = [h for h in nuevas if hs[h]['paso'] != 'analizada']
        if abiertas:
            problemas.append(f'{a}: sin analizar {", ".join(abiertas)}')
        fallas = [h for h in nuevas if hs[h]['fallas']]
        if fallas:
            problemas.append(f'{a}: fallas al correr en {", ".join(fallas)}')
        errores = ahora['activos'][a]['errores'] - ini['activos'][a]['errores']
        if errores:
            problemas.append(f'{a}: {errores} errores técnicos anotados')
    detalle = '; '.join(problemas) if problemas else f'hipótesis nuevas, todas analizadas y sin errores: {", ".join(partes)}'
    return [Prueba('PA4', 'Hipótesis nuevas, cada una analizada y sin errores', FALLA if problemas else OK, detalle)]


def _cuenta_reiniciada(ini: dict, ahora: dict, args, ctx: Ctx) -> list:
    malas, vistas = [], 0
    for a in args.activos:
        for h in _nuevas(a, ini, ahora):
            carpeta = ctx.destino / a / h
            corrida = _leer(carpeta / 'corrida.json')
            if corrida is None:
                continue
            vistas += 1
            primero = pd.read_parquet(carpeta / 'curva.parquet', columns=['valor']).iloc[0, 0]
            capital = corrida['partida']['capital']
            if abs(primero - capital) > 1e-6:
                malas.append(f'{a} {h}: parte con {primero:,.2f} y no con {capital:,.0f}')
    estado = SIN if not vistas else FALLA if malas else OK
    detalle = '; '.join(malas) if malas else f'{vistas} corridas nuevas parten con su capital intacto'
    return [Prueba('PA4', 'Cada hipótesis parte con la cuenta reiniciada', estado, detalle)]


def _mejor_recuperada(ini: dict, ahora: dict, args, ctx: Ctx) -> list:
    problemas, inferiores, partes = [], 0, []
    for a in args.activos:
        f = ahora['activos'][a]
        mejores = f['mejores']
        nombres = {m['hipotesis'] for m in mejores}
        for x, y in zip(mejores, mejores[1:]):
            if x['criterio'] == y['criterio'] and y['puntaje'] <= x['puntaje']:
                problemas.append(f'{a}: {y["hipotesis"]} reemplazó a {x["hipotesis"]} sin ser mejor')
        if not f['mejor'] or (mejores and mejores[-1]['hipotesis'] != f['mejor']):
            problemas.append(f'{a}: la mejor de la memoria no es la última de su historial de mejores')
            continue
        menores = [h for h in _nuevas(a, ini, ahora) if h not in nombres and f['hipotesis'][h]['puntaje'] is not None]
        inferiores += len(menores)
        sube = [h for h in menores if f['hipotesis'][h]['puntaje'] > f['mejor_puntaje'] + 1e-9]
        if sube:
            problemas.append(f'{a}: {", ".join(sube)} tiene más puntaje que la mejor y no la reemplazó')
        partes.append(f'{a}: mejor {f["mejor"]}, corridas inferiores que no la movieron: {len(menores)}')
    if problemas:
        return [Prueba('PA4', 'La mejor se recupera tras una corrida inferior', FALLA, '; '.join(problemas))]
    if not inferiores:
        return [Prueba('PA4', 'La mejor se recupera tras una corrida inferior', SIN,
                       'ninguna corrida nueva fue inferior a la mejor del momento; ' + '; '.join(partes))]
    return [Prueba('PA4', 'La mejor se recupera tras una corrida inferior', OK, '; '.join(partes))]


def _reinicio(ini: dict, cortes: list, ahora: dict, args, ctx: Ctx) -> list:
    nombre = 'Tras reiniciar el proceso se recupera la memoria, la mejor y lo que estaba abierto'
    if not cortes:
        return [Prueba('PA4', nombre, SIN, 'no se anotó ningún corte (`corte` justo después de cortar una sesión y antes de relanzarla)')]
    problemas, partes = [], []
    for i, corte in enumerate(cortes, 1):
        t_corte = _utc(corte['ts'])
        cortados = corte.get('cortados') or args.activos
        for a in args.activos:
            c, f = corte['activos'][a], ahora['activos'][a]
            donde = f'corte {i}, {a}'
            for h, x in c['hipotesis'].items():
                y = f['hipotesis'].get(h)
                if y is None:
                    problemas.append(f'{donde}: {h} estaba en la memoria al cortar y ya no está')
                elif x['paso'] == 'analizada' and (y['paso'] != 'analizada' or y['puntaje'] != x['puntaje']):
                    problemas.append(f'{donde}: {h} cambió después del corte')
            if f['mejores'][:len(c['mejores'])] != c['mejores']:
                problemas.append(f'{donde}: el historial de mejores no conserva lo que había al cortar')
            if _o_menos_infinito(c['mejor_puntaje']) > _o_menos_infinito(f['mejor_puntaje']) + 1e-9:
                problemas.append(f'{donde}: la mejor de ahora ({f["mejor"]}) tiene menos puntaje que la del corte ({c["mejor"]})')
            if a not in cortados:
                continue
            abiertas = [h for h, x in c['hipotesis'].items() if x['paso'] != 'analizada'] + c['sin_registrar']
            sin_cerrar = [h for h in abiertas if f['hipotesis'].get(h, {}).get('paso') != 'analizada']
            if sin_cerrar:
                problemas.append(f'{donde}: {", ".join(sin_cerrar)} estaba abierta al cortar y no se cerró')
            despues = [h for h, y in f['hipotesis'].items() if y['analizada'] and _utc(y['analizada']) > t_corte]
            if not despues:
                problemas.append(f'{donde}: no cerró ninguna iteración después del corte')
            retomo = f'retomó {", ".join(abiertas)}' if abiertas else 'sin hipótesis abierta al cortar'
            mitad = f' (corrida a medias: {", ".join(c["corriendo"])})' if c['corriendo'] else ''
            partes.append(f'{donde} ({t_corte:%d %H:%M} UTC): {retomo}{mitad}, mejor al cortar {c["mejor"]} y ahora {f["mejor"]}, '
                          f'{len(despues)} iteraciones cerradas después')
    return [Prueba('PA4', nombre, FALLA if problemas else OK, '; '.join(problemas) if problemas else '; '.join(partes))]


def _integridad(ini: dict, ahora: dict, args, ctx: Ctx) -> list:
    alteradas, vistas = [], 0
    for a in args.activos:
        for carpeta in mt.corridas(a, ctx.destino):
            corrida = _leer(carpeta / 'corrida.json')
            for nombre, huella in (corrida.get('archivos') or {}).items():
                if nombre.startswith('reservado/'):
                    continue
                vistas += 1
                ruta = carpeta / nombre
                if not ruta.exists() or _sha(ruta) != huella:
                    alteradas.append(f'{a} {carpeta.name}/{nombre}')
    pruebas = [Prueba('PA2', 'Lo guardado de cada corrida es lo que ella anotó', FALLA if alteradas else OK,
                      f'distintos: {", ".join(alteradas)}' if alteradas else f'{vistas} archivos con la misma huella que anotó su corrida')]
    movidas = [f'{a} {h}' for a in args.activos for h, s in ini['activos'][a]['corridas'].items()
               if ahora['activos'][a]['corridas'].get(h) != s]
    tocadas = [k for k, v in ini['reservado'].items() if ahora['reservado'].get(k) != v]
    problemas = []
    if movidas:
        problemas.append(f'corridas anteriores cambiadas: {", ".join(movidas)}')
    if tocadas:
        problemas.append(f'tocado por el loop: {", ".join(tocadas)}')
    previas = sum(len(ini['activos'][a]['corridas']) for a in args.activos)
    pruebas.append(Prueba('G1', 'Lo anterior y el tramo reservado no cambiaron', FALLA if problemas else OK,
                          '; '.join(problemas) if problemas else f'{previas} corridas anteriores iguales; validación y reservado sin tocar'))
    return pruebas


def _relojes(ini: dict, ahora: dict, args, ctx: Ctx) -> list:
    atrasos, deltas, tarde, n = [], set(), [], 0
    for a in args.activos:
        for h in _nuevas(a, ini, ahora):
            ruta = ctx.destino / a / h / 'actualizaciones.parquet'
            if not ruta.exists():
                continue
            t = pd.read_parquet(ruta, columns=['ts_prevista', 'ts_efectiva', 'delta_h'])
            n += 1
            deltas |= set(t['delta_h'].unique())
            atraso = (t['ts_efectiva'] - t['ts_prevista']).dt.total_seconds() / 3600
            atrasos.append(atraso.max())
            if (atraso < 0).any():
                tarde.append(f'{a} {h}')
    nombre = 'Cada actualización de niveles trae su hora prevista y su hora efectiva'
    if not n:
        return [Prueba('PA3', nombre, SIN, 'ninguna corrida nueva con actualizaciones')]
    detalle = f'{n} corridas; Δ vistos (horas): {", ".join(f"{d:g}" for d in sorted(deltas))}; mayor atraso de una actualización {max(atrasos):.1f} h'
    if len(deltas) < 2:
        detalle += '; con un solo Δ no se vio el cambio de frecuencia (lo respaldan las pruebas de `test_x5v5_reloj.py`)'
    return [Prueba('PA3', nombre, FALLA if tarde else OK, f'actualización efectiva antes de la prevista en {", ".join(tarde)}' if tarde else detalle)]


def _panel_al_dia(ini: dict, ahora: dict, args, ctx: Ctx) -> list:
    meta, filas = _leer(ctx.panel / 'datos' / 'meta.json'), _leer(ctx.panel / 'datos' / 'hipotesis.json')
    if meta is None or filas is None:
        return [Prueba('G1', 'El panel está al día', FALLA, 'no hay datos del panel')]
    problemas = []
    generado = _utc(meta['generado'])
    for a in args.activos:
        m = next((x for x in meta['activos'] if x['activo'] == a), None)
        if m is None:
            problemas.append(f'{a} no está en el panel')
            continue
        en_panel = {h['hipotesis'] for h in filas if h['activo'] == a}
        en_disco = {p.name for p in mt.corridas(a, ctx.destino)}
        if en_disco - en_panel:
            problemas.append(f'{a}: al panel le faltan {sorted(en_disco - en_panel)}')
        if en_panel - en_disco:
            problemas.append(f'{a}: el panel trae {sorted(en_panel - en_disco)} que no están en disco')
        if m['mejor'] != ahora['activos'][a]['mejor']:
            problemas.append(f'{a}: el panel dice mejor {m["mejor"]} y la memoria {ahora["activos"][a]["mejor"]}')
        if m.get('avisos'):
            problemas.append(f'{a}: el panel trae avisos ({len(m["avisos"])})')
        ultimas = [_utc(x['analizada']) for x in ahora['activos'][a]['hipotesis'].values() if x['analizada']]
        if ultimas and generado < max(ultimas):
            problemas.append(f'{a}: el panel se armó antes de su último análisis')
    pendientes = pn.pendientes(pn.archivos_aprendizaje(ctx.panel), ctx.panel / 'publicacion.json')
    if pendientes:
        problemas.append(f'sin publicar: {", ".join(pendientes)}')
    detalle = '; '.join(problemas) if problemas else 'mismas hipótesis y misma mejor que la memoria, sin avisos y todo publicado'
    return [Prueba('G1', 'El panel está al día', FALLA if problemas else OK, detalle)]


def _reporte_sin_leer(ini: dict, ahora: dict, args, ctx: Ctx) -> list:
    nombre = 'Un reporte sin leer no detiene los loops'
    registro = _git(ctx, 'log', f'--since={ini["ts"]}', '--format=%cI\t%s', '--', 'X5/v5/hipotesis')
    avisos = {}
    for linea in registro.splitlines():
        cuando, _, asunto = linea.partition('\t')
        m = re.search(r'de (\w+), guardadas por el loop', asunto)
        if m and m.group(1) in args.activos:
            avisos.setdefault(m.group(1), []).append(_utc(cuando))
    if not avisos:
        return [Prueba('G1', nombre, SIN, 'el loop no dejó ningún aviso (sin aviso no hay commit): no hubo reporte que dejar sin leer')]
    cierres = {a: [_utc(x['analizada']) for x in ahora['activos'][a]['hipotesis'].values() if x['analizada']] for a in args.activos}
    fin = max((t for c in cierres.values() for t in c), default=None)
    partes, sin_prueba, problemas = [], [], []
    for a in args.activos:
        primero = min(avisos.get(a, []), default=None)
        if primero is None:
            continue
        despues = [t for t in cierres[a] if t > primero]
        if despues:
            partes.append(f'{a}: {len(avisos[a])} avisos, {len(despues)} iteraciones cerradas después del primero')
        elif fin - max(cierres[a]) > pd.Timedelta(hours=ESPERA_FIN_H):
            problemas.append(f'{a}: no cerró ninguna iteración después de su primer aviso y se paró {(fin - max(cierres[a])).total_seconds() / 3600:.1f} h antes que el último')
        else:
            sin_prueba.append(f'{a}: su primer aviso fue en su última iteración, no hay qué comparar después')
    if problemas:
        return [Prueba('G1', nombre, FALLA, '; '.join(problemas))]
    if not partes:
        return [Prueba('G1', nombre, SIN, '; '.join(sin_prueba))]
    return [Prueba('G1', nombre, OK, '; '.join(partes + sin_prueba))]


def _limpieza(ini: dict, ahora: dict, args, ctx: Ctx) -> list:
    restos = [f'{a}/{r}' for a in args.activos for r in ahora['activos'][a]['corriendo']]
    restos += [p.name for p in (ctx.panel / 'datos').glob('.*.tmp')]
    candado = (ctx.panel / '.panel.lock').exists()
    detalle = (f'quedaron: {", ".join(restos)}' if restos else
               'sin corridas a medias ni temporales del panel' + ('; el candado del panel se usó' if candado else ''))
    return [Prueba('G1', 'No quedan corridas a medias ni temporales', FALLA if restos else OK, detalle)]


def _pruebas(args, ctx: Ctx) -> list:
    if not args.pruebas:
        return [Prueba(pa, 'Pruebas del repositorio', SIN, 'no se pidió `--pruebas`') for pa in PRUEBAS_PA]
    out = []
    for pa, destino in PRUEBAS_PA.items():
        r = subprocess.run([sys.executable, '-m', 'pytest', '-q', '--no-header', *destino], cwd=ctx.repo, capture_output=True, text=True)
        resumen = (r.stdout.strip().splitlines() or ['sin salida'])[-1]
        out.append(Prueba(pa, 'Pruebas del repositorio', OK if r.returncode == 0 else FALLA, f'{" ".join(destino)}: {resumen}'))
    return out


def _repetir(args, ctx: Ctx) -> list:
    nombre = 'La misma hipótesis y los mismos datos dan los mismos archivos'
    if not args.repetir:
        return [Prueba('PA2', nombre, SIN, 'no se pidió `--repetir ACTIVO H`')]
    import X5V5_correr as co
    activo, id_ = args.repetir
    original = _leer(ctx.destino / activo / id_ / 'corrida.json')
    if original is None:
        return [Prueba('PA2', nombre, FALLA, f'{activo} {id_} no tiene corrida guardada')]
    if original.get('variantes'):
        return [Prueba('PA2', nombre, SIN, f'{activo} {id_} tiene variantes (muchas corridas): elige una hipótesis de una sola corrida, como H000')]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        shutil.copytree(ctx.hipotesis / activo, tmp / 'hipotesis' / activo)
        carpeta = co.correr(activo, id_, destino=tmp / 'runs', carpeta_hipotesis=tmp / 'hipotesis')
        nueva = _leer(carpeta / 'corrida.json')
    if nueva['datos'] != original['datos']:
        return [Prueba('PA2', nombre, SIN, f'los datos cambiaron desde que corrió {activo} {id_} (otra vela al final): no son comparables')]
    sin_reservado = lambda d: {k: v for k, v in d['archivos'].items() if not k.startswith('reservado/')}   # noqa: E731
    distintos = sorted(k for k in set(sin_reservado(original)) | set(sin_reservado(nueva)) if sin_reservado(original).get(k) != sin_reservado(nueva).get(k))
    return [Prueba('PA2', nombre, FALLA if distintos else OK,
                   f'{activo} {id_} distinto en {", ".join(distintos)}' if distintos else f'{activo} {id_}: {len(sin_reservado(nueva))} archivos iguales al rehacer la corrida')]


def comprobar(ini: dict, cortes: list, ahora: dict, args, ctx: Ctx) -> list:
    return [*_pruebas(args, ctx), *_repetir(args, ctx), *_relojes(ini, ahora, args, ctx), *_hipotesis_nuevas(ini, ahora, args, ctx),
            *_cuenta_reiniciada(ini, ahora, args, ctx), *_mejor_recuperada(ini, ahora, args, ctx), *_reinicio(ini, cortes, ahora, args, ctx),
            *_integridad(ini, ahora, args, ctx), *_reporte_sin_leer(ini, ahora, args, ctx), *_simultaneidad(ini, ahora, args, ctx),
            *_panel_al_dia(ini, ahora, args, ctx), *_limpieza(ini, ahora, args, ctx)]


def texto(pruebas: list, ini: dict, ahora: dict, prueba: str) -> str:
    cuentas = {e: sum(1 for p in pruebas if p.estado == e) for e in (OK, FALLA, SIN)}
    filas = '\n'.join(f'| {p.pa} | {p.nombre} | {p.estado} | {p.detalle} |' for p in pruebas)
    return (f'# Evidencia de G1 ({prueba})\n\nDesde {ini["ts"]} (commit {ini["git"][:7] or "?"}) hasta {ahora["ts"]}. '
            f'{cuentas[OK]} cumplidas, {cuentas[FALLA]} falladas, {cuentas[SIN]} sin probar.\n\n'
            f'| Prueba | Qué se comprueba | Estado | Evidencia |\n|---|---|---|---|\n{filas}\n')


# ─── Línea de comandos ───────────────────────────────────────────────────────────────────────────

def main(argv=None, ctx: Ctx = Ctx()) -> int:
    ap = argparse.ArgumentParser(description='Evidencia de la prueba de extremo a extremo de X5 v5 (`[X5V5-G1]`).')
    ap.add_argument('orden', choices=('inicio', 'corte', 'informe'))
    ap.add_argument('--activos', nargs='+', default=list(ACTIVOS))
    ap.add_argument('--prueba', default='dia', help='nombre de esta prueba (carpeta en resources/x5/v5/g1/); `ensayo` para el ensayo corto')
    ap.add_argument('--horas', type=float, default=24.0, help='duración mínima de la prueba (informe)')
    ap.add_argument('--minimo', type=int, default=4, help='hipótesis nuevas mínimas por activo (informe)')
    ap.add_argument('--pruebas', action='store_true', help='correr también las pruebas del repositorio de PA1 a PA4 (informe)')
    ap.add_argument('--repetir', nargs=2, metavar=('ACTIVO', 'HIPOTESIS'), help='rehacer una corrida sin variantes y comparar (informe)')
    ap.add_argument('--cortado', nargs='+', metavar='ACTIVO', help='activos cuya sesión se cortó (corte); por defecto, todos')
    ap.add_argument('--forzar', action='store_true', help='reemplazar el inicio que ya existe')
    args = ap.parse_args(argv)
    carpeta = ctx.destino / 'g1' / args.prueba
    archivo_inicio = carpeta / 'inicio.json'

    if args.orden in ('inicio', 'corte'):
        if args.orden == 'inicio':
            destino = archivo_inicio
            if destino.exists() and not args.forzar:
                print(f'Ya hay un inicio de la prueba "{args.prueba}" ({destino}); usa otra --prueba o --forzar.', file=sys.stderr)
                return 1
        else:
            destino = carpeta / f'corte_{len(list(carpeta.glob("corte_*.json"))) + 1}.json'
        f = foto(args.activos, ctx)
        if args.orden == 'corte':
            f['cortados'] = args.cortado or args.activos
        carpeta.mkdir(parents=True, exist_ok=True)
        destino.write_text(json.dumps(f, indent=1, ensure_ascii=False, sort_keys=True) + '\n', encoding='utf-8')
        for a, x in f['activos'].items():
            abiertas = [h for h, e in x['hipotesis'].items() if e['paso'] != 'analizada'] + x['sin_registrar']
            print(f'{a}: {len(x["hipotesis"])} hipótesis, mejor {x["mejor"]}, abiertas {abiertas or "ninguna"}, corriendo {x["corriendo"] or "ninguna"}')
        print(f'Foto guardada en {destino}')
        return 0

    ini = _leer(archivo_inicio)
    if ini is None:
        print(f'Falta el `inicio` de la prueba "{args.prueba}": python scripts/X5V5_g1_evidencia.py inicio', file=sys.stderr)
        return 1
    ahora = foto(args.activos, ctx)
    cortes = [_leer(p) for p in sorted(carpeta.glob('corte_*.json'), key=lambda p: int(p.stem.split('_')[1]))]
    pruebas = comprobar(ini, cortes, ahora, args, ctx)
    salida = texto(pruebas, ini, ahora, args.prueba)
    (carpeta / 'evidencia.md').write_text(salida, encoding='utf-8')
    print(salida)
    return 1 if any(p.estado == FALLA for p in pruebas) else 0


if __name__ == '__main__':
    sys.exit(main())
