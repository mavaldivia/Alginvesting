"""
[X5V5-W7] Rehace completas las corridas guardadas de cada activo con la regla del cupo (`[X5V5-W5]`): mismo `H###.py`,
todas sus combinaciones y sin el tope de 2 horas. Al terminar cada activo decide de nuevo la mejor, exporta a
`X5/v5/mejores/` y arma el panel (publicarlo queda aparte).

Se puede cortar y volver a lanzar: salta las que ya tienen la regla. Lo de antes queda en `antes.csv` y las corridas
viejas en `resources/x5/v5/{ACTIVO}/.previas/`.

    caffeinate -i python X5/verificaciones_v5/W7/W7_rehacer.py --simular
    caffeinate -i python X5/verificaciones_v5/W7/W7_rehacer.py
"""

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

os.environ['VECLIB_MAXIMUM_THREADS'] = '1'
RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / 'scripts'))

import pandas as pd

import X5V4_recolectar as recolector
import X5V5_activos as activos
import X5V5_candado as candado
import X5V5_correr as corr
import X5V5_exportar as exp
import X5V5_hipotesis as hip
import X5V5_memoria as mem
import X5V5_metricas as mt
import X5V5_panel as panel

COMMIT_REGLA = 'e53733e'
ORDEN = ('ANT', 'TSLA', 'ETHUSD', 'MSFT', 'NVDA', 'GOOGL', 'BTCUSD', 'AMZN')   # primero las que más cambian
ANTES = Path(__file__).with_name('antes.csv')


def con_la_regla(carpeta: Path) -> bool:
    version = json.loads((carpeta / 'corrida.json').read_text(encoding='utf-8'))['version_codigo'].split('+')[0]
    return subprocess.run(['git', 'merge-base', '--is-ancestor', COMMIT_REGLA, version], cwd=RAIZ,
                          capture_output=True).returncode == 0


def segundos_antes(carpeta: Path) -> float:
    return json.loads((carpeta / 'ejecucion.json').read_text(encoding='utf-8'))['segundos']


def anotar_antes(activo: str, carpetas: list) -> None:
    previo = pd.read_csv(ANTES) if ANTES.exists() else pd.DataFrame(columns=['activo', 'hipotesis'])
    ya = set(zip(previo['activo'], previo['hipotesis']))
    filas = []
    for c in carpetas:
        if (activo, c.name) not in ya:
            m = mt.de_corrida(c)
            filas.append({'activo': activo, 'hipotesis': c.name,
                          **{k: m[k] for k in ('valor_final', 'peor_caida', 'compras', 'max_oa', 'puntaje')}})
    if filas:
        pd.concat([previo, pd.DataFrame(filas)], ignore_index=True).to_csv(ANTES, index=False)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--activos', nargs='+', choices=ORDEN, default=ORDEN)
    ap.add_argument('--simular', action='store_true', help='solo lista lo que rehacería y revisa que cada hipótesis cargue')
    a = ap.parse_args(argv)

    plan = {x: [c for c in mt.corridas(x) if not con_la_regla(c)] for x in a.activos}
    total = sum(segundos_antes(c) for cs in plan.values() for c in cs)
    for x, cs in plan.items():
        print(f'{x}: {len(cs)} por rehacer ({sum(map(segundos_antes, cs)) / 3600:.1f} h): {" ".join(c.name for c in cs)}')
    print(f'Total: {sum(map(len, plan.values()))} corridas, unas {total / 3600:.1f} h según lo que demoraron.', flush=True)

    if a.simular:
        fallas = 0
        for x, cs in plan.items():
            for c in cs:
                try:
                    hip.plan_de(hip.cargar(x, c.name).declaracion)
                except Exception as e:   # noqa: BLE001 -- se listan todas
                    fallas += 1
                    print(f'  {x} {c.name}: NO CARGA ({type(e).__name__}: {e})')
        print(f'Hipótesis que no cargan: {fallas}')
        return 1 if fallas else 0

    ok, texto = candado.tomar('w7')
    print(texto, flush=True)
    if not ok:
        return 1
    fallas, hecho, t0 = [], 0.0, time.time()
    try:
        for activo, carpetas in plan.items():
            anotar_antes(activo, mt.corridas(activo))
            if carpetas:
                huella = activos.huella_datos(activo)
                datos = corr._cargar(activo, activos.ficha_de(activo).inicio)
            for c in carpetas:
                previsto = segundos_antes(c)
                falta = (total - hecho) / 3600 * ((time.time() - t0) / hecho if hecho else 1)
                print(f'\n=== {activo} {c.name} | quedan unas {falta:.1f} h', flush=True)
                try:
                    corr.correr(activo, c.name, datos=datos, huella=huella, version=recolector.version_codigo(),
                                procesos=os.cpu_count() or 1, rehacer=True, tiempo_max_s=float('inf'))
                except Exception as e:   # noqa: BLE001 -- una que falla no frena a las demás; queda la corrida vieja
                    fallas.append(f'{activo} {c.name}: {type(e).__name__}: {e}')
                    print(f'FALLA {fallas[-1]}', flush=True)
                hecho += previsto
            mejor = mem.recalcular(activo)
            print(f'{activo}: mejor {mejor}; exportada: {exp.exportar(activo)}', flush=True)
            panel.armar()
    finally:
        candado.soltar()
    print(f'\nTerminado en {(time.time() - t0) / 3600:.1f} h. Fallas: {len(fallas)}')
    print('\n'.join(fallas))
    return 1 if fallas else 0


if __name__ == '__main__':
    sys.exit(main())
