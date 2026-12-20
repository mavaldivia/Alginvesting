"""
X5V5_panel_reservado.py

Curva del tramo reservado para el panel de X5 v5 (`[X5V5-C2]`).

    caffeinate -i python scripts/X5V5_panel_reservado.py              # arma `datos/reservado.json` y dice qué falta publicar
    python scripts/X5V5_panel_reservado.py publicado --version V      # anota lo que se acaba de publicar

ESTE SCRIPT ABRE `reservado/` de cada corrida. No lo corre la sesión que formula hipótesis ni el loop: lo corre otra
sesión de Claude, solo cuando Mauricio pide "actualiza el reservado". Quien lo corre no tiene que formular hipótesis
después en esa misma sesión, y publica solo `datos/reservado.json` (el aprendizaje lo publica la sesión del loop, con
`X5V5_panel.py`; con `mode: patch` cada una deja intacto lo de la otra).

`datos/reservado.json` trae, por hipótesis y activo, cada componente por día desde el último día del aprendizaje (así la
línea se une a la del aprendizaje) hasta el corte de los datos. El componente se calcula sobre la cuenta completa (el
aprendizaje y el reservado juntos): la caída desde el máximo sigue contando el máximo que la cuenta ya había alcanzado.
La página lo dibuja punteado y avisa que mirarlo para decidir qué probar le quita su valor para validar.
"""

import sys
from pathlib import Path

import pandas as pd

import config as gc
import X5V5_metricas as mt
import X5V5_panel as pn


def armar_activo_reservado(activo: str, origen: Path = gc.CARPETA_X5_V5) -> list:
    """Una fila por hipótesis con tramo reservado guardado; las que no lo tienen (cuenta quemada antes, corrida vieja) se saltan."""
    filas = []
    for c in mt.corridas(activo, origen):
        ruta = c / 'reservado' / 'curva.parquet'
        if not ruta.exists():
            continue
        try:
            corrida, curva = pn._curva(c)
            reservado = pn._leer_curva(ruta)
            if reservado.empty:
                continue
            capital = corrida['partida']['capital']
            completa = pd.concat([curva, reservado], ignore_index=True)
            ultimo = curva['ts'].iloc[-1].normalize()
            series = {clave: pn._serie_diaria(k, completa, capital).loc[ultimo:]
                      for clave, k in mt.COMPONENTES.items() if k.serie is not None}
            filas.append({'activo': activo, 'hipotesis': c.name, 'desde': pn._fecha(ultimo),
                          **{clave: pn._lista(clave, s, ultimo) for clave, s in series.items()}})
        except Exception as e:   # una corrida ilegible no frena a las demás
            print(f'AVISO {activo} {c.name}: {type(e).__name__}: {e}', file=sys.stderr)
    return filas


def armar_reservado(origen: Path = gc.CARPETA_X5_V5, lista: list = None, salida: Path = pn.SALIDA) -> list:
    """Escribe `datos/reservado.json` con los activos pedidos (por defecto, todos los que tienen corridas); devuelve su ruta."""
    origen = Path(origen)
    nombres = lista or [p.name for p in sorted(origen.iterdir()) if p.is_dir() and mt.corridas(p.name, origen)]
    filas = [f for a in nombres for f in armar_activo_reservado(a, origen)]
    if not filas:
        return []
    ruta = Path(salida) / 'datos' / 'reservado.json'
    pn._escribir_si_cambia(ruta, pn._json_lineas(filas))
    return [ruta]


def archivos_reservado(salida: Path = pn.SALIDA) -> dict:
    return {'datos/reservado.json': Path(salida) / 'datos' / 'reservado.json'}


def main(argv=None) -> int:
    return pn.cli('Arma la curva del tramo reservado para el panel de X5 v5 (abre reservado/) y dice qué falta publicar.',
                  lambda a: armar_reservado(a.origen, a.activo, a.salida), archivos_reservado, 'publicacion_reservado.json', argv)


if __name__ == '__main__':
    sys.exit(main())
