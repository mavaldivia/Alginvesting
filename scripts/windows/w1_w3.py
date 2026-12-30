"""
w1_w3.py (skill mac-to-windows)

Chequeo de la ejecución con la mejor hipótesis (`[X5V5-W4]`): antes de partir `X1 --hipotesis` y después. Deja
`windows_w1_w3.zip` con `info.txt` (commit, entorno, datos al día), `chequeo.txt` (por activo: hipótesis, niveles que
pondría ahora, OA que se cerrarían con la pérdida máxima nueva, OE puestas fuera de los niveles) y los logs de X0 y X1.

No envía ni cancela órdenes y no escribe fuera del zip. Se puede correr con X0 y X1 andando. Toma unos minutos (recorre
la historia de cada activo).

Uso (en Windows, desde cualquier carpeta):
    python scripts/windows/w1_w3.py
    python scripts/windows/w1_w3.py --activos BTCUSD
"""

import argparse
import subprocess
import sys
import tempfile
import time
import traceback
import zipfile
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config as gc  # noqa: E402

NOMBRE_ZIP = 'windows_w1_w3.zip'
LINEAS_LOG = 300


def _git(*args) -> str:
    try:
        r = subprocess.run(['git', *args], cwd=gc.BASE_DIR, capture_output=True, text=True, timeout=30)
        return (r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return f'no se pudo correr git: {e}'


def _cola(ruta: Path, lineas: int = LINEAS_LOG) -> str:
    return '\n'.join(ruta.read_text(encoding='utf-8', errors='replace').splitlines()[-lineas:])


def info() -> str:
    import pandas as pd

    lineas = [f'armado: {datetime.now():%Y-%m-%d %H:%M}', f'commit: {_git("log", "-1", "--format=%h %ad %s")}',
              'git status:', _git('status', '--short') or '(sin cambios)', f'python: {sys.version.split()[0]}', '']
    for valor in gc.VALORES:
        for nombre, carpeta in (('H1', gc.CARPETA_DATA), ('M1', gc.CARPETA_DATA_MINUTO)):
            ruta = carpeta / f'{valor}.parquet'
            try:
                ultima = pd.read_parquet(ruta, columns=['DateTime'])['DateTime'].max()
                modificado = datetime.fromtimestamp(ruta.stat().st_mtime)
                lineas.append(f'{valor} {nombre}: última vela {ultima} (hora del bróker); archivo {modificado:%Y-%m-%d %H:%M}')
            except Exception as e:   # noqa: BLE001 -- se anota y se sigue
                lineas.append(f'{valor} {nombre}: FALLA {type(e).__name__}: {e}')
    return '\n'.join(lineas) + '\n'


def chequear_activo(valor: str, mt5, carpeta_estado: Path, **carpetas) -> str:
    """Lo que `X1 --hipotesis` haría ahora con el activo, sin enviar nada."""
    import reglas_ordenes as reglas
    import X1_hipotesis as x1h
    from config import soporte_de_orden

    avisos = []
    t0 = time.time()
    activo = x1h.Activo(valor, mt5, log=avisos.append, carpeta_estado=carpeta_estado, **carpetas)
    posiciones = mt5.positions_get(symbol=valor) or ()
    ordenes = mt5.orders_get(symbol=valor) or ()
    oa = [soporte_de_orden(p) for p in posiciones]
    oe = [soporte_de_orden(o) for o in ordenes]
    tick = mt5.symbol_info_tick(valor)
    v = activo.vigente(oa, oe, tick.bid)
    lineas = [f'== {valor}'] + [a.strip() for a in avisos]
    if v is None:
        return '\n'.join(lineas + ['SIN HIPÓTESIS CARGADA'])
    listos = [s for s in v.niveles if s not in oa and reglas.distancia_ok(s, tick.bid, v.a, gc.MIN_LOTAJES[valor],
                                                                           gc.UNITS[valor])]
    lineas += [f'hipótesis {activo.exportado["hipotesis"]}; precio {tick.bid}; A={v.a:g} B={v.b:g} '
               f'pérdida máxima={v.perdida_max:g} tope={v.fraccion_tope}; puede poner OE: {v.puede_poner}',
               f'niveles {len(v.niveles)}; OE que pondría {min(len(listos), v.n)}'
               + (f' (entre {min(listos):.2f} y {max(listos):.2f})' if listos else ''),
               f'hoy en MT5: {len(oa)} OA, {len(oe)} OE ({len(set(oe) - set(v.niveles))} fuera de estos niveles)']
    if v.fraccion_tope is not None:
        cupo = reglas.cupo_oa(v.fraccion_tope, mt5.account_info().equity, v.perdida_max, gc.LOTAJES[valor],
                              gc.MIN_LOTAJES[valor])
        libres = max(cupo - len(oa), 0)
        lineas.append(f'cupo {cupo}: {len(oa)} OA, {len(oe)} OE, caben {libres} OE -> '
                      + ('OK' if len(oe) <= libres else f'SOBRAN {len(oe) - libres} OE (mercado cerrado no cancela)'))
    else:
        lineas.append('cupo: sin tope de OA')
    for p in posiciones:
        lotes = p.volume / gc.MIN_LOTAJES[valor]
        perdida = (p.price_open - tick.bid) * p.volume * gc.UNITS[valor]
        cierra = perdida > v.perdida_max * lotes
        lineas.append(f'  OA comprada a {p.price_open:.2f} stop {p.sl:.2f} pérdida {perdida:.2f}'
                      + ('  <-- SE CERRARÍA AL PARTIR (pasa la pérdida máxima nueva)' if cierra else ''))
    guardado = gc.CARPETA_ESTADO_X1_HIP / f'{valor}.json'
    if guardado.exists():
        import json
        niveles = set(json.loads(guardado.read_text(encoding='utf-8'))['niveles'])
        fuera = sorted(set(oe) - niveles)
        lineas.append(f'X1 --hipotesis corriendo: {len(oe) - len(fuera)} OE en sus niveles, {len(fuera)} fuera {fuera[:5]}')
    lineas.append(f'({time.time() - t0:.0f} s)')
    return '\n'.join(lineas)


def empaquetar(destino: Path, activos: list, mt5=None) -> None:
    with zipfile.ZipFile(destino, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('info.txt', info())
        partes = []
        try:
            if mt5 is None:
                import MetaTrader5 as mt5
            if not mt5.initialize():
                raise RuntimeError(f'MT5 initialize() falló: {mt5.last_error()}')
            with tempfile.TemporaryDirectory() as tmp:
                for valor in activos:
                    try:
                        partes.append(chequear_activo(valor, mt5, Path(tmp)))
                    except Exception:   # noqa: BLE001 -- un activo que falla no detiene a los demás
                        partes.append(f'== {valor}\nFALLA\n{traceback.format_exc()}')
                    print(partes[-1], flush=True)
        except Exception:   # noqa: BLE001
            partes.append(f'FALLA general\n{traceback.format_exc()}')
            print(partes[-1])
        z.writestr('chequeo.txt', '\n\n'.join(partes) + '\n')

        logs = [gc.CARPETA_LOGS / 'errores.log', gc.CARPETA_LOGS_X1 / 'errores.log']
        logs += [gc.CARPETA_LOGS_X1 / f'{n}_{v}.jsonl' for v in activos for n in ('cambios', 'eliminadas_broker')]
        logs += [gc.CARPETA_ESTADO_X1_HIP / f'{v}.json' for v in activos]
        for ruta in logs:
            if ruta.exists():
                lineas = 50 if ruta.name.startswith('cambios') else LINEAS_LOG
                z.writestr(ruta.relative_to(gc.BASE_DIR).as_posix(), _cola(ruta, lineas))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--activos', nargs='+', choices=gc.VALORES, default=gc.VALORES)
    args = ap.parse_args(argv)
    destino = gc.BASE_DIR / NOMBRE_ZIP
    empaquetar(destino, args.activos)
    print(f'\nListo: {destino}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
