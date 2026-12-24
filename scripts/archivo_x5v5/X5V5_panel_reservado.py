"""
X5V5_panel_reservado.py

Curva del tramo reservado para el panel de X5 v5 (`[X5V5-C2]`).

    caffeinate -i python scripts/X5V5_panel_reservado.py              # arma `datos/reservado.json` y dice qué falta publicar
    python scripts/X5V5_panel_reservado.py publicado --version V      # anota lo que se acaba de publicar

ESTE SCRIPT ABRE `reservado/` de cada corrida. No lo corre la sesión que formula hipótesis ni el loop: lo corre otra
sesión de Claude, solo cuando Mauricio pide "actualiza el reservado". Quien lo corre no tiene que formular hipótesis
después en esa misma sesión, y publica solo `datos/reservado.json` (el aprendizaje lo publica la sesión del loop, con
`X5V5_panel.py`; con `mode: patch` cada una deja intacto lo de la otra).

`datos/validacion.json` trae, por candidata ya abierta con `X5V5_validar.py` (`[X5V5-D6]`), si quedó validada, la regla, las
dos cuentas y cuántas veces se abrió el tramo; la página la marca en la tabla y en la ficha. Sale del registro de la
apertura (`resources/x5/v5/{ACTIVO}/validacion/`), no de `reservado/`.

`datos/reservado.json` trae, por hipótesis y activo, cada componente por día desde el último día del aprendizaje (así la
línea se une a la del aprendizaje) hasta el corte de los datos, y el resumen del tramo que usa la tabla: valor al partir
y al final, ganancia (USD y fracción respecto al valor al partir) y drawdown máximo contra el máximo de toda la cuenta.
Todo sale de la corrida guardada de cada hipótesis (una sola semilla), no del promedio de sus semillas. El componente se calcula sobre la cuenta completa (el
aprendizaje y el reservado juntos): la caída desde el máximo sigue contando el máximo que la cuenta ya había alcanzado.
La página lo dibuja punteado y avisa que mirarlo para decidir qué probar le quita su valor para validar.
"""

import json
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
            # Para la tabla: lo que ganó la corrida guardada desde que parte el tramo y su peor caída contra el máximo de toda
            # la cuenta (el del aprendizaje cuenta aunque haya pasado antes del corte).
            caida = mt.COMPONENTES['peor_caida'].serie(completa, capital)
            inicio, fin = float(curva['valor'].iloc[-1]), float(reservado['valor'].iloc[-1])
            resumen = {'valor_inicio': inicio, 'valor_fin': fin, 'ganancia_usd': fin - inicio,
                       'ganancia': fin / inicio - 1 if inicio > 0 else None,
                       'drawdown_max': float(caida[caida.index >= reservado['ts'].iloc[0]].max())}
            filas.append({'activo': activo, 'hipotesis': c.name, 'desde': pn._fecha(ultimo), **resumen,
                          **{clave: pn._lista(clave, s, ultimo) for clave, s in series.items()}})
        except Exception as e:   # una corrida ilegible no frena a las demás
            print(f'AVISO {activo} {c.name}: {type(e).__name__}: {e}', file=sys.stderr)
    return filas


def _fila_validacion(registro: dict) -> dict:
    """La primera apertura es la que vale (las siguientes la dejan como "no limpia"); el conteo va aparte."""
    a = registro['aperturas'][0]
    campos = ('n', 'puntaje', 'f1', 'f2', 'f3', 'resultado_promedio', 'resultado_min', 'resultado_max', 'quemadas')
    cuentas = {c: {'candidata': {k: x['candidata'][k] for k in campos}, 'referencia': {k: x['referencia'][k] for k in campos},
                   'gana': a['veredicto']['detalle'][c]['gana']}
               for c, x in a['cuentas'].items()}
    return {'activo': registro['activo'], 'hipotesis': registro['candidata'], 'combinacion': registro['combinacion'],
            'referencia': registro['referencia'], 'regla': registro['regla'], 'validada': a['veredicto']['validada'],
            'conteo': len(registro['aperturas']), 'abierto_en': a['abierto_en'], 'hasta': a['datos']['corte'][:10],
            'cuentas': cuentas}


def armar_validacion(origen: Path = gc.CARPETA_X5_V5, lista: list = None, salida: Path = pn.SALIDA) -> list:
    """Escribe `datos/validacion.json` con las candidatas que ya se abrieron (`X5V5_validar.py`, `[X5V5-D6]`): si quedó
    validada, la regla, las dos cuentas y el conteo. No abre `reservado/`: lee el registro de la apertura."""
    origen = Path(origen)
    nombres = lista or [p.name for p in sorted(origen.iterdir()) if p.is_dir()]
    filas = []
    for activo in nombres:
        for ruta in sorted((origen / activo / 'validacion').glob('*.json')):
            try:
                registro = json.loads(ruta.read_text(encoding='utf-8'))
                if registro.get('aperturas'):
                    filas.append(_fila_validacion(registro))
            except Exception as e:   # un registro ilegible no frena a los demás
                print(f'AVISO {activo} {ruta.name}: {type(e).__name__}: {e}', file=sys.stderr)
    if not filas:
        return []
    ruta = Path(salida) / 'datos' / 'validacion.json'
    pn._escribir_si_cambia(ruta, pn._json_lineas(filas))
    return [ruta]


def armar_reservado(origen: Path = gc.CARPETA_X5_V5, lista: list = None, salida: Path = pn.SALIDA) -> list:
    """Escribe `datos/reservado.json` con los activos pedidos (por defecto, todos los que tienen corridas) y, si hay
    candidatas ya abiertas, `datos/validacion.json`; devuelve sus rutas."""
    origen = Path(origen)
    nombres = lista or [p.name for p in sorted(origen.iterdir()) if p.is_dir() and mt.corridas(p.name, origen)]
    filas = [f for a in nombres for f in armar_activo_reservado(a, origen)]
    rutas = []
    if filas:
        ruta = Path(salida) / 'datos' / 'reservado.json'
        pn._escribir_si_cambia(ruta, pn._json_lineas(filas))
        rutas.append(ruta)
    return rutas + armar_validacion(origen, lista, salida)


def archivos_reservado(salida: Path = pn.SALIDA) -> dict:
    d = Path(salida) / 'datos'
    return {'datos/reservado.json': d / 'reservado.json', 'datos/validacion.json': d / 'validacion.json'}


def main(argv=None) -> int:
    return pn.cli('Arma la curva del tramo reservado para el panel de X5 v5 (abre reservado/) y dice qué falta publicar.',
                  lambda a: armar_reservado(a.origen, a.activo, a.salida), archivos_reservado, 'publicacion_reservado.json', argv)


if __name__ == '__main__':
    sys.exit(main())
