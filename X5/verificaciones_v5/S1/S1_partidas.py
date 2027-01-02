"""
[X5V5-S1] La mejor exportada de cada activo con una cuenta nueva de 3.000 USD que parte en otra fecha.

La política ve la historia desde el inicio de la ficha, pero no se le aceptan niveles antes de la partida. Si la regla trae
una fecha fija (`...@2022-12-20`), se cambia por el 2022-01-01 para que mande la partida; `original` la deja como está.
Solo lee: no toca la memoria, el panel ni `resources/`.

    caffeinate -i python X5/verificaciones_v5/S1/S1_partidas.py --activo AMZN --fechas original 2025-01-01 2026-01-01
    caffeinate -i python X5/verificaciones_v5/S1/S1_partidas.py --activo AMZN --base       # H000 en vez de la mejor
"""

import argparse
import os
import sys
from dataclasses import replace
from pathlib import Path

os.environ['VECLIB_MAXIMUM_THREADS'] = '1'
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))

import pandas as pd

import X5V5_activos as activos
import X5V5_correr as corr
import X5V5_exportar as exp
import X5V5_hipotesis as hip

FECHAS = ['original', '2022-01-01', '2024-01-01', '2025-01-01', '2025-07-01', '2026-01-01', '2026-07-01']


def una(activo: str, id_: str, cargada, valores, datos, fecha: str) -> dict:
    if fecha != 'original' and isinstance(valores.d, str) and '@' in valores.d:
        valores = replace(valores, d=valores.d.split('@')[0] + '@2022-01-01')
    sim, params, decl = corr._armar(cargada, valores, datos)
    if fecha != 'original':
        desde, politica = pd.Timestamp(fecha), sim.politica

        def con_partida(e):
            ajuste = politica(e)
            return replace(ajuste, niveles=None) if ajuste is not None and e.ts < desde else ajuste
        sim.politica = con_partida
    res = sim.correr(datos[0])
    m = corr._metricas(activo, corr._tablas(sim, res), res, params, decl)
    return {'activo': activo, 'hipotesis': id_, 'partida': fecha, 'semilla': valores.semilla,
            'valor_final': round(m['valor_final'], 1), 'peor_caida': round(m['peor_caida'], 3), 'quemada': m['quemada'],
            'ts_quemado': res['ts_quemado'], 'compras': m['compras']}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--activo', required=True)
    ap.add_argument('--fechas', nargs='+', default=FECHAS)
    ap.add_argument('--base', action='store_true', help='H000 con sus valores iniciales')
    a = ap.parse_args()
    if a.base:
        id_, cargada = 'H000', hip.cargar(a.activo, 'H000')
        q = cargada.declaracion['reglas']
        valores = hip.Combinacion(**{k: q[k]['inicial'] for k in ('n', 'a', 'factor_b', 'perdida_max', 'delta_h')}, d=None, semilla=None)
    else:
        exportado, cargada, valores = exp.cargar(a.activo)
        id_ = exportado['hipotesis']
    datos = corr._cargar(a.activo, activos.ficha_de(a.activo).inicio)
    print(pd.DataFrame([una(a.activo, id_, cargada, valores, datos, f) for f in a.fechas]).to_string(index=False))


if __name__ == '__main__':
    main()
