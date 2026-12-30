"""
X5V5_exportar.py

La mejor hipótesis de cada activo, en un archivo versionado que llega a Windows con `git pull` (`[X5V5-W2]`).

La mejor y su combinación ganadora viven en `resources/x5/v5/` (fuera de git). Este script escribe
`X5/v5/mejores/{ACTIVO}.json` con lo que hace falta para operarla: qué `H###.py` es, su huella, la combinación y la semilla
de la corrida guardada, y el nivel de riesgo. El cierre de cada iteración del loop (`X5V5_iteracion.py`) lo actualiza
cuando cambia la mejor; el archivo solo cambia si cambia su contenido.

    python scripts/X5V5_exportar.py                 # todos los activos con una mejor
    python scripts/X5V5_exportar.py --activo TSLA
    python scripts/X5V5_exportar.py --verificar     # recorre lo exportado y lo compara con la corrida guardada (Mac)
"""

import argparse
import json
import os
import sys
from pathlib import Path

import config as gc
import X5V5_activos as activos
import X5V5_hipotesis as hip
import X5V5_memoria as mem


class SinExportado(RuntimeError):
    pass


def ruta_de(activo: str, carpeta: Path = gc.CARPETA_X5_V5_MEJORES) -> Path:
    return Path(carpeta) / f'{activo}.json'


def armar(activo: str, destino: Path = gc.CARPETA_X5_V5) -> dict:
    """El contenido del archivo del activo, sacado de su memoria y de la corrida guardada de la mejor."""
    mejor = mem.abrir(activo, destino)['mejor']
    if not mejor:
        raise SinExportado(f'{activo}: todavía no tiene una mejor hipótesis')
    id_ = mejor['hipotesis']
    ruta = Path(destino) / activo / id_ / 'corrida.json'
    if not ruta.exists():
        raise SinExportado(f'{activo}: la mejor ({id_}) no tiene su corrida en {ruta.parent}')
    corrida = json.loads(ruta.read_text(encoding='utf-8'))
    partida = corrida['partida']
    variantes = corrida.get('variantes')
    if variantes:
        opciones, semilla = variantes['opciones'], variantes['semilla_guardada']
    else:
        opciones = {'n': corrida['declaracion']['reglas']['n']['inicial'], 'd': None,
                    **{k: partida[k] for k in ('a', 'factor_b', 'perdida_max', 'delta_h')}}
        semilla = corrida['semillas']['d']
    ficha = activos.ficha_de(activo)
    opciones = {**opciones, 'n': int(opciones['n'])}   # `corridas.parquet` lo guarda como decimal y la política exige entero
    return {
        'activo': activo, 'hipotesis': id_, 'archivo': f'X5/v5/hipotesis/{activo}/{id_}.py',
        'huella': corrida['huella_hipotesis'],
        'combinacion': {**{k: opciones[k] for k in hip.DECISIONES}, 'semilla': semilla},
        'nivel_riesgo': partida['nivel_riesgo'],
        'inicio': ficha.inicio,
        'criterio': mejor['criterio'], 'puntaje': mejor['puntaje'], 'datos_hasta': corrida['datos']['corte'],
    }


def exportar(activo: str, destino: Path = gc.CARPETA_X5_V5, carpeta: Path = gc.CARPETA_X5_V5_MEJORES) -> bool:
    """Escribe el archivo del activo si cambió. True si lo escribió."""
    texto = json.dumps(armar(activo, destino), ensure_ascii=False, indent=2) + '\n'
    ruta = ruta_de(activo, carpeta)
    if ruta.exists() and ruta.read_text(encoding='utf-8') == texto:
        return False
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_suffix('.tmp')
    tmp.write_text(texto, encoding='utf-8')
    os.replace(tmp, ruta)
    return True


def cargar(activo: str, carpeta: Path = gc.CARPETA_X5_V5_MEJORES,
           carpeta_hipotesis: Path = gc.CARPETA_X5_V5_HIPOTESIS) -> tuple:
    """(exportado, `Cargada`, `Combinacion`) de lo que hay en git. Falla si el `H###.py` no está o no es el exportado."""
    ruta = ruta_de(activo, carpeta)
    if not ruta.exists():
        raise SinExportado(f'no existe {ruta}')
    exportado = json.loads(ruta.read_text(encoding='utf-8'))
    cargada = hip.cargar(activo, exportado['hipotesis'], carpeta_hipotesis)
    if cargada.huella != exportado['huella']:
        raise SinExportado(f'{activo}: {exportado["hipotesis"]}.py no es el que se exportó '
                           f'(huella {cargada.huella}, se esperaba {exportado["huella"]})')
    return exportado, cargada, hip.Combinacion(**exportado['combinacion'])


def verificar(activo: str, destino: Path = gc.CARPETA_X5_V5) -> str:
    """Recorre lo exportado con los datos de la corrida guardada y compara compras y cierres."""
    import pandas as pd

    import X5V5_correr as corr

    exportado, cargada, valores = cargar(activo)
    guardada = Path(destino) / activo / exportado['hipotesis']
    corte = pd.Timestamp(exportado['datos_hasta'])
    velas, minutos, mercado = corr._cargar(activo, exportado['inicio'])
    velas = velas[velas.index <= corte]
    sim, _, _ = corr._armar(cargada, valores, (velas, minutos, mercado))
    tablas = corr._tablas(sim, sim.correr(velas))
    esperado = pd.read_parquet(guardada / 'eventos.parquet')
    pd.testing.assert_frame_equal(tablas['eventos'].reset_index(drop=True), esperado, check_dtype=False)
    return f'{activo} {exportado["hipotesis"]}: igual a la corrida guardada ({len(esperado)} eventos)'


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--activo', action='append', help='se puede repetir; por defecto, todos los de config.VALORES y los con ficha')
    ap.add_argument('--verificar', action='store_true')
    args = ap.parse_args(argv)
    fallas = 0
    for activo in args.activo or activos.fichas_conocidas():
        try:
            if args.verificar:
                print(verificar(activo))
            else:
                print(f'{activo}: {"actualizado" if exportar(activo) else "sin cambios"}')
        except (SinExportado, hip.HipotesisInvalida, AssertionError) as e:
            fallas += 1
            print(f'{activo}: {e}')
    return 1 if fallas else 0


if __name__ == '__main__':
    sys.exit(main())
