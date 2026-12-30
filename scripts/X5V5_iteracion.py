"""
X5V5_iteracion.py

Todo lo de una iteración del loop de X5 v5 que no es pensar una hipótesis (`[X5V5-D3]`). Solo gasta computador: ningún paso de
aquí necesita que Claude lea, razone ni escriba. Lo único que gasta tokens es formular la hipótesis siguiente (con sus
combinaciones), y eso lo hace la sesión del loop.

    caffeinate -i python scripts/X5V5_iteracion.py --activo BTCUSD

Cierra lo que haya abierto, según lo que diga la memoria (`X5V5_memoria.reanudar`):
  1. `correr`: revisa, sella y corre la hipótesis (`X5V5_correr`), con todas sus combinaciones y semillas.
  2. `analizar`: anota el análisis con los números de lo guardado (`analisis_automatico`): contra H000, contra la hipótesis
     con la que se compara, contra la mejor de antes, por año y, si había variantes, qué decisión mueve el puntaje y cuánta
     confianza tiene el promedio. La lectura de por qué pasó va en el `mecanismo` de la hipótesis siguiente y, si sirve
     fuera de ella, como lección (`X5V5_memoria.py leccion`), no aquí. Justo después, en este orden: retira las repetidas de la
     hipótesis nueva (`[X5V5-F12]`) y deja fuera las que no quedan entre las 8 mejores, borrándoles la carpeta de corrida
     (`[X5V5-F13]`; queda su `H###.py` y su línea en la memoria).
  3. Arma los datos del panel (`X5V5_panel`) y dice qué falta publicar.
  4. Reescribe `resumen.md` y dice qué avisar (`X5V5_resumen`).
Si no hay nada abierto, salta a 3 y 4 y dice que toca formular. Un error técnico o una hipótesis que no pasa la revisión
termina con código 1 y deja el motivo en el informe; no se anota análisis de una corrida que no existe.

Si hay algún aviso (la sesión va a mandar una notificación al celular), guarda en git las hipótesis del activo (`H*.py` y
`sellos.json`) con un commit local, sin push y solo esos archivos (`guardar_en_git`; `--sin-commit` lo apaga). Es lo único
que toca git: el resto de lo que haya cambiado lo guarda Mauricio con `/guardar`.

Lo que este script no puede hacer: publicar en claude.ai (`publish_files`) y mandar el aviso al celular. Son llamadas de la
sesión de Claude; el informe dice cuáles y con qué archivos. No leen ni escriben nada más.
"""

import os

# Antes de cargar numpy. Con `fork`, un hijo que usa álgebra lineal pesada (ajustar una RLM sobre 40.000 filas, por
# ejemplo) se cae con un segmentation fault en la Accelerate de Apple si ésta puede usar varios hilos (`[X5V5-D7]`).
os.environ.setdefault('VECLIB_MAXIMUM_THREADS', '1')

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import NamedTuple

import config as gc
import X5V5_correr as corr
import X5V5_hipotesis as hip
import X5V5_memoria as mem
import X5V5_metricas as mt
import X5V5_panel as panel
import X5V5_resumen as rs


TRAILER = 'Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>'


class Informe(NamedTuple):
    codigo: int       # 0 bien, 1 error técnico o hipótesis inválida
    lineas: list      # lo que se imprime
    avisos: tuple = ()   # los de `X5V5_resumen`: si hay alguno, la sesión manda la notificación y se guardan las hipótesis en git


# ─── Análisis con los números ───────────────────────────────────────────────────────────────────

def _usd(x: float) -> str:
    return rs._usd(x)


def _con_signo(x: float) -> str:
    return ('+' if x >= 0 else '-') + _usd(abs(x))


def _contra(x: dict, base: dict | None, nombre: str) -> str | None:
    if base is None:
        return None
    caida = (x['peor_caida'] - base['peor_caida']) * 100
    return (f'contra {nombre} ({_usd(base["valor_final"])} y caída de {rs._pct(base["peor_caida"])}): '
            f'{_con_signo(x["valor_final"] - base["valor_final"])} de valor final y '
            f'{rs._num(abs(caida), 1)} puntos {"menos" if caida <= 0 else "más"} de caída')


def analisis_automatico(m: dict, id_: str, mejor_antes: str | None, analisis_variantes: dict | None = None) -> tuple:
    """(que_paso, aprendizaje) de la hipótesis `id_`, solo con lo que dice la memoria y sin interpretar
    el mecanismo. `m` es la memoria; `mejor_antes` la mejor que había antes de esta corrida."""
    e = m['hipotesis'][id_]
    x = e['corrida']['metricas']
    partes = [f'{id_}: {e["cambio"]}',
              f'Valor final {_usd(x["valor_final"])}, peor caída {rs._pct(x["peor_caida"])} (dura {rs._num(x["caida_dias"])} días'
              f'{", recuperada" if x["recuperada"] else ", sin recuperar"}), puntaje {rs._num(x["puntaje"], 3)}.']
    if x['quemada']:
        partes.append('La cuenta se quemó.')
    vistos = {id_}
    for h in (e.get('compara_con'), 'H000', mejor_antes):
        if h and h not in vistos and rs._metricas(m, h):
            vistos.add(h)
            t = _contra(x, rs._metricas(m, h), h)
            partes.append(t[0].upper() + t[1:] + '.')
    partes.append(f'Compras {rs._num(x["compras"])}, máximo de {rs._num(x["max_oa"])} OA a la vez, costo de spread estimado '
                  f'{_usd(x["costo_spread_usd"])}.')
    partes.append('Resultado por año (USD): ' + ', '.join(f'{a} {"+" if v >= 0 else "-"}{rs._num(abs(v))}'
                                                           for a, v in sorted(x['por_anio'].items())) + '.')
    if analisis_variantes:
        partes.append('Variantes: ' + corr.resumen_analisis(analisis_variantes).replace('\n', ' '))
    cortada = mem.pendientes_de(e)
    if cortada:   # `[X5V5-R5]`: lo anota el sistema solo; la hipótesis siguiente lo ve en la memoria
        partes.append(f'Cortada por el tope de tiempo: corrieron {rs._num(cortada["hechas"])} de {rs._num(cortada["programadas"])} '
                      f'backtestings ({rs._num(cortada["completas"])} de {rs._num(cortada["combinaciones"])} combinaciones completas); '
                      f'lo que faltó está en {cortada["archivo"]}.')

    actual = m['mejor']['hipotesis'] if m['mejor'] else None
    if actual == id_ and mejor_antes != id_:
        antes = rs._metricas(m, mejor_antes) if mejor_antes else None
        veredicto = (f'Pasa a ser la mejor (puntaje {rs._num(x["puntaje"], 3)}'
                     + (f', antes {mejor_antes} con {rs._num(antes["puntaje"], 3)}' if antes else '') + ').')
    elif id_ in m['frontera']:
        veredicto = f'Entra a la frontera de valor final y peor caída, pero la mejor sigue siendo {actual}.'
    elif x['quemada']:
        veredicto = 'Queda al fondo del historial por quemar la cuenta.'
    elif actual:
        veredicto = f'No supera a la mejor ({actual}, puntaje {rs._num(rs._metricas(m, actual)["puntaje"], 3)}) ni entra a la frontera.'
    else:
        veredicto = 'Todavía no hay mejor con que compararla.'
    aprendizaje = [veredicto]
    c = (analisis_variantes or {}).get('confiabilidad')
    if c:
        g = c['ganadora']
        aprendizaje.append(f'El promedio de sus {g["n"]} semillas tiene {g["confiabilidad"]:.0%} de confiabilidad; para llegar al '
                           f'{mt.NIVEL_CONFIABLE:.0%} harían falta unas {g["semillas_para_confiable"]}.')
    aprendizaje.append('Lectura de por qué pasó: pendiente, va en el mecanismo de la hipótesis siguiente.')
    return ' '.join(partes), ' '.join(aprendizaje)


# ─── Una iteración ───────────────────────────────────────────────────────────────────────────────

def _leer_analisis(destino: Path, activo: str, id_: str) -> dict | None:
    ruta = Path(destino) / activo / id_ / 'analisis.json'
    return json.loads(ruta.read_text(encoding='utf-8')) if ruta.exists() else None


def _panel(activo: str, destino: Path) -> list:
    try:
        panel.armar(destino)
    except Exception as e:   # noqa: BLE001 -- el panel no frena el loop: queda con lo anterior y se reintenta en la próxima
        return [f'Panel: no se pudo armar ({type(e).__name__}: {e}); queda con lo anterior.']
    viejos = panel.activos_conservados()
    avisos = [f'Panel: {", ".join(viejos)} muestra lo de la vuelta anterior (no se pudo armar su panel); no está al día.'] if viejos else []
    archivos = panel.archivos_panel()
    pend = panel.pendientes(archivos, panel.SALIDA / 'publicacion.json')
    if not pend:
        return avisos or ['Panel: al día.']
    return avisos + [f'Panel: falta publicar {len(pend)} archivo(s) en {panel.SLUG_PANEL}. publish_files, modo patch, estos files:',
                     json.dumps([{'as': a, 'path': str(archivos[a])} for a in pend], ensure_ascii=False),
                     'Después: python scripts/X5V5_panel.py publicado --version <la que devuelva>']


def _exportar(activo: str, destino: Path) -> list:
    """Deja la mejor en `X5/v5/mejores/` para X1 (`[X5V5-W2]`). Solo con la carpeta de corridas de verdad; una falla se
    informa y no corta el loop."""
    if Path(destino) != Path(gc.CARPETA_X5_V5):
        return []
    try:
        import X5V5_exportar as exp
        return [f'Exportada la nueva mejor a X5/v5/mejores/{activo}.json.'] if exp.exportar(activo, destino) else []
    except Exception as e:   # noqa: BLE001 -- el export no es parte de la iteración
        return [f'No se pudo exportar la mejor de {activo}: {type(e).__name__}: {e}']


def cerrar(activo: str, destino: Path = gc.CARPETA_X5_V5, carpeta_hipotesis: Path = gc.CARPETA_X5_V5_HIPOTESIS,
           procesos: int | None = None) -> Informe:
    t0 = time.time()
    lineas = []
    r = mem.reanudar(activo, destino, carpeta_hipotesis)
    lineas += [f'Aviso de la memoria: {a}' for a in r.avisos]
    id_ = r.hipotesis
    if r.siguiente == 'correr':
        antes = mem.abrir(activo, destino)['mejor']
        mejor_antes = antes['hipotesis'] if antes else None
        try:
            corr.correr(activo, id_, destino, carpeta_hipotesis, procesos=procesos or os.cpu_count() or 1)
        except hip.HipotesisInvalida as e:
            return Informe(1, lineas + [f'{activo} {id_}: no pasa la revisión.'] + [f'  - {p}' for p in e.problemas])
        except Exception as e:   # noqa: BLE001 -- el error queda anotado por `correr` en errores/; aquí se informa y se corta
            return Informe(1, lineas + [f'{activo} {id_}: error técnico ({type(e).__name__}: {e}); '
                                        f'queda en {Path(destino) / activo / "errores"}.'])
        r = mem.reanudar(activo, destino, carpeta_hipotesis)
        lineas += [f'Aviso de la memoria: {a}' for a in r.avisos]
    else:
        mejor_antes = None
    if r.siguiente == 'analizar':
        m = mem.abrir(activo, destino)
        if r.hipotesis != id_ or m['hipotesis'][id_]['corrida'] is None:
            return Informe(1, lineas + [f'{activo} {id_}: la corrida no quedó registrada; no se anota análisis.'])
        if mejor_antes is None and m['mejores']:   # se retomó un análisis pendiente: la mejor de antes es la anterior a esta
            previas = [x['hipotesis'] for x in m['mejores'] if x['hipotesis'] != id_]
            mejor_antes = previas[-1] if previas else None
        que_paso, aprendizaje = analisis_automatico(m, id_, mejor_antes, _leer_analisis(destino, activo, id_))
        mem.registrar_analisis(activo, id_, que_paso, aprendizaje, None, destino)
        lineas += [f'{activo} {id_}: corrida y análisis listos ({time.time() - t0:,.0f} s).', que_paso, aprendizaje]
        # Siempre antes de elegir las mejores (`[X5V5-F13]`): primero se retiran las repetidas de la nueva, después se elige.
        repetidas = mem.retirar_repetidas(activo, destino, solo=id_)
        if repetidas:
            lineas.append('Repetidas retiradas: ' + ', '.join(f'{h} (queda {q})' for h, q in sorted(repetidas.items(), key=lambda x: int(x[0][1:]))) + '.')
        fuera = mem.descartar_fuera_de_las_8(activo, destino)   # y recién después, las 8 mejores de las que quedan
        if fuera:
            lineas.append(f'Fuera de las {mem.MEJORES_EN_DISCO} mejores, con la corrida borrada (queda su .py y su línea en la memoria): '
                          + ', '.join(f'{h} (puesto {p})' for h, p in sorted(fuera.items(), key=lambda x: int(x[0][1:]))) + '.')
        r = mem.reanudar(activo, destino, carpeta_hipotesis)
    elif r.siguiente == 'formular':
        lineas.append(f'{activo}: nada abierto.')
    lineas += _panel(activo, destino)
    lineas += _exportar(activo, destino)
    res = rs.armar(activo, destino, f'{r.siguiente} {r.hipotesis}')
    lineas += [f'AVISO [{a.tipo}]: {a.texto}' for a in res.avisos] or ['Avisos: ninguno.']
    lineas.append(f'Resumen: {Path(destino) / activo / rs.NOMBRE_RESUMEN}')
    lineas.append(f'Sigue: {r.siguiente} {r.hipotesis}')
    return Informe(0, lineas, res.avisos)


def guardar_en_git(activo: str, carpeta_hipotesis: Path = gc.CARPETA_X5_V5_HIPOTESIS, repo: Path = gc.BASE_DIR) -> str:
    """Commit local de las hipótesis del activo que aún no están en git (`H*.py` y `sellos.json`), sin push. Solo esos
    archivos, por nombre: no entra nada más que haya en el índice. Una falla se informa y no corta el loop."""
    carpeta = Path(carpeta_hipotesis) / activo
    mejor = Path(repo) / 'X5' / 'v5' / 'mejores' / f'{activo}.json'   # apunta a una de estas hipótesis: viajan juntas
    archivos = [str(p) for p in sorted(carpeta.glob('H*.py')) + [carpeta / 'sellos.json', mejor] if p.exists()]
    git = lambda *a: subprocess.run(['git', '-C', str(repo), *a], capture_output=True, text=True)   # noqa: E731
    try:
        estado = git('status', '--porcelain', '--', *archivos)
        if estado.returncode != 0:
            return f'No se pudo mirar git: {estado.stderr.strip()}'
        cambios = [l[3:].strip() for l in estado.stdout.splitlines()]
        if not cambios:
            return 'Git: no hay hipótesis nuevas que guardar.'
        ids = sorted({m.group(0) for c in cambios if (m := re.search(r'H\d+', Path(c).name))})
        mensaje = (f'feat(x5-v5): hipótesis {", ".join(ids) or "y sellos"} de {activo}, guardadas por el loop\n\n'
                   f'Commit del loop al mandar un aviso al celular (`[X5V5-D3]`): solo archivos de hipótesis y sellos.json, sin push.\n\n{TRAILER}')
        for paso in (('add', '--', *archivos), ('commit', '-m', mensaje, '--', *archivos)):
            r = git(*paso)
            if r.returncode != 0:
                return f'No se pudo guardar en git ({paso[0]}): {(r.stderr or r.stdout).strip()}'
    except OSError as e:
        return f'No se pudo guardar en git: {e}'
    return f'Git: commit local con {", ".join(ids) or "los sellos"} (sin push).'


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Cierra la iteración abierta de un activo sin gastar tokens: corre, analiza, panel y resumen.')
    ap.add_argument('--activo', default='BTCUSD')
    ap.add_argument('--destino', type=Path, default=gc.CARPETA_X5_V5)
    ap.add_argument('--hipotesis', type=Path, default=gc.CARPETA_X5_V5_HIPOTESIS, help='carpeta de los archivos de hipótesis')
    ap.add_argument('--procesos', type=int, default=None, help='procesos en paralelo para las variantes (por defecto, los núcleos)')
    ap.add_argument('--sin-commit', action='store_true', help='no guardar las hipótesis en git aunque haya aviso')
    a = ap.parse_args(argv)
    try:
        inf = cerrar(a.activo, a.destino, a.hipotesis, a.procesos)
    except (mem.MemoriaCorrupta, KeyError, FileNotFoundError) as e:
        print(f'{a.activo}: no se pudo cerrar la iteración: {e}', file=sys.stderr)
        return 1
    print('\n'.join(inf.lineas))
    if inf.avisos and not a.sin_commit:
        print(guardar_en_git(a.activo, a.hipotesis))
    return inf.codigo


if __name__ == '__main__':
    sys.exit(main())
