"""
X5V5_brecha.py

La brecha entre el aprendizaje y el tramo final de cada hipótesis (`[X5V5-G4]`).

    python scripts/X5V5_brecha.py --activo BTCUSD
    python scripts/X5V5_brecha.py --activo BTCUSD --hipotesis H015 H023

ESTE SCRIPT ABRE `reservado/` de cada corrida. No lo corre la sesión que formula hipótesis ni el loop: lo corre otra
sesión de Claude, solo cuando Mauricio pide la brecha (igual que `X5V5_panel_reservado.py`). Lo que deja va a
`resources/x5/v5/{ACTIVO}/brecha/brecha.json`, que el loop tampoco lee. Mirar la brecha para decidir qué formular le quita
su valor: sirve para saber cuánto confiar en el criterio, no para elegir la próxima hipótesis.

Qué calcula. Cada hipótesis queda con dos puntajes del criterio vigente (`X5V5_metricas.objetivos`, con los pesos de la
ficha del activo):
  - `puntaje_aprendizaje`: el que ya tiene (lo que elige a la mejor).
  - `puntaje_final`: el mismo criterio sobre el tramo final, con la cuenta que venía (la cuenta `venia` de
    `X5V5_validar.py`): parte en el valor que tenía en la última vela antes del corte, `F1` = valor final / ese valor y
    `F2` = peor caída del tramo con el máximo partiendo ahí. Con semillas, `F1` y `F2` son los promedios de las semillas
    de la combinación ganadora y `F3` su error estándar, como en el aprendizaje.
  - `brecha` = `puntaje_aprendizaje` - `puntaje_final`: positiva si el final salió peor que el aprendizaje.

De dónde sale el tramo final: de `reservado/corridas_reservado.parquet` (todas las semillas de la combinación ganadora)
si la corrida lo trae; si no (corridas anteriores a `[X5V5-G4]`, o hipótesis sin variantes), de la sola corrida guardada
(`fuente` = `guardada`, `n_final` = 1, sin `F3`).

Cómo leerlo. Los dos puntajes no están en la misma escala (el aprendizaje parte de 3.000 USD y dura años; el final es un
tramo corto que parte de lo que la cuenta ya tenía), así que la brecha sola dice poco. Lo que sí dice el resumen: si el
orden por aprendizaje se mantiene en el final (correlación de Spearman entre los dos puntajes) y en qué puesto del final
cae la mejor del aprendizaje. El tramo es corto y de un solo régimen: con pocas hipótesis o un final muy parejo, no concluye.
No incluye la cuenta nueva de 3.000 USD que parte en el corte: esa la calcula `X5V5_validar.py`.
"""

import argparse
import json
import math
import sys
from pathlib import Path

import pandas as pd

import config as gc
import X5V5_activos as activos
import X5V5_metricas as met


def de_hipotesis(carpeta: Path) -> dict | None:
    """La fila de brecha de una corrida guardada, o None si no tiene tramo final guardado."""
    carpeta = Path(carpeta)
    corrida = json.loads((carpeta / 'corrida.json').read_text(encoding='utf-8'))
    ruta_curva = carpeta / 'reservado' / 'curva.parquet'
    if not ruta_curva.exists():
        return None
    ficha = activos.ficha_de(corrida['activo'])
    aprendizaje = met.de_corrida(carpeta)

    por_semilla = carpeta / 'reservado' / 'corridas_reservado.parquet'
    if 'variantes' in corrida and por_semilla.exists():
        tramo = pd.read_parquet(por_semilla)
        tramo = tramo[tramo['combinacion'] == corrida['variantes']['combinacion_ganadora']]
        fuente = 'semillas'
    else:
        base = float(pd.read_parquet(carpeta / 'curva.parquet')['valor'].iloc[-1])
        tramo = pd.DataFrame([met.tramo_final(base, pd.read_parquet(ruta_curva)[['ts', 'valor']])])
        fuente = 'guardada'

    relativo = (tramo['valor_final'] / tramo['base']).where(tramo['base'] > 0, 0.0)
    final = met.objetivos(relativo, tramo['peor_caida'], 1.0, ficha.peso_valor, ficha.peso_caida, ficha.peso_error)
    return {'hipotesis': carpeta.name, 'puntaje_aprendizaje': float(aprendizaje['puntaje']),
            'f1_aprendizaje': float(aprendizaje['f1']), 'f2_aprendizaje': float(aprendizaje['f2']),
            'puntaje_final': final['puntaje'], 'f1_final': final['f1'], 'f2_final': final['f2'], 'f3_final': final['f3'],
            'brecha': float(aprendizaje['puntaje']) - final['puntaje'], 'n_final': int(len(tramo)),
            'quemadas_final': int(tramo['quemada'].sum()), 'fuente': fuente}


def resumen(filas: list) -> dict:
    """Qué tanto se sostiene el orden del aprendizaje en el tramo final."""
    df = pd.DataFrame(filas)
    n = len(df)
    spearman = float(df['puntaje_aprendizaje'].corr(df['puntaje_final'], method='spearman')) if n >= 3 else None
    mejor = df['puntaje_aprendizaje'].idxmax()
    return {'hipotesis': n, 'brecha_promedio': float(df['brecha'].mean()),
            'spearman': None if spearman is None or math.isnan(spearman) else spearman,
            'mejor_aprendizaje': df.loc[mejor, 'hipotesis'],
            'puesto_final_de_la_mejor': int(df['puntaje_final'].rank(ascending=False, method='min')[mejor]),
            'mejor_final': df.loc[df['puntaje_final'].idxmax(), 'hipotesis']}


def armar(activo: str, origen: Path = gc.CARPETA_X5_V5, hipotesis: list | None = None) -> dict:
    """{filas, resumen, criterio, reservado_desde} de las corridas del activo (o solo de `hipotesis`) que tienen tramo final."""
    carpetas = [c for c in met.corridas(activo, origen) if not hipotesis or c.name in hipotesis]
    filas = [f for f in (de_hipotesis(c) for c in carpetas) if f is not None]
    if not filas:
        raise FileNotFoundError(f'{activo}: no hay corridas con tramo final guardado' + (f' entre {hipotesis}' if hipotesis else ''))
    filas.sort(key=lambda f: (-f['puntaje_aprendizaje'], f['hipotesis']))
    desde = json.loads((carpetas[0] / 'corrida.json').read_text(encoding='utf-8'))['reservado_desde']
    return {'activo': activo, 'criterio': met.VERSION_CRITERIO, 'reservado_desde': desde, 'filas': filas,
            'resumen': resumen(filas)}


def escribir(resultado: dict, origen: Path = gc.CARPETA_X5_V5) -> Path:
    ruta = Path(origen) / resultado['activo'] / 'brecha' / 'brecha.json'
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(resultado, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    return ruta


def tabla(resultado: dict) -> str:
    l = [f'{resultado["activo"]}, criterio v{resultado["criterio"]}: aprendizaje contra el tramo final desde {resultado["reservado_desde"]}',
         'hipótesis   aprendizaje    final   brecha   F1 final   caída final   semillas   fuente']
    for f in resultado['filas']:
        l.append(f'{f["hipotesis"]:<10} {f["puntaje_aprendizaje"]:>10.3f} {f["puntaje_final"]:>8.3f} {f["brecha"]:>8.3f} '
                 f'{f["f1_final"]:>10.3f} {f["f2_final"]:>12.1%} {f["n_final"]:>9} {f["fuente"]:>10}')
    r = resultado['resumen']
    sp = 'sin medir (menos de 3 hipótesis)' if r['spearman'] is None else f'{r["spearman"]:.2f}'
    l.append(f'{r["hipotesis"]} hipótesis; brecha promedio {r["brecha_promedio"]:.3f}; Spearman entre los dos puntajes {sp}; '
             f'la mejor del aprendizaje ({r["mejor_aprendizaje"]}) queda en el puesto {r["puesto_final_de_la_mejor"]} del final; '
             f'la mejor del final es {r["mejor_final"]}.')
    return '\n'.join(l)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Brecha entre el aprendizaje y el tramo final de cada hipótesis (abre reservado/).')
    ap.add_argument('--activo', default='BTCUSD')
    ap.add_argument('--hipotesis', nargs='*', help='solo estas (por ejemplo H015 H023); por defecto, todas las del activo')
    ap.add_argument('--origen', type=Path, default=gc.CARPETA_X5_V5)
    args = ap.parse_args(argv)
    try:
        resultado = armar(args.activo, args.origen, args.hipotesis)
    except (FileNotFoundError, KeyError) as e:
        print(f'Error: {e.args[0]}', file=sys.stderr)
        return 1
    print(tabla(resultado))
    print(f'Guardada en {escribir(resultado, args.origen)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
