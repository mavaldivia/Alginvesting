"""
X5V5_metricas.py

Métricas de cada hipótesis y criterio de "mejor" de X5 v5 (`[X5V5-B3]`).

    caffeinate -i python scripts/X5V5_metricas.py --activo BTCUSD [--criterio 3]

Las métricas salen de lo que `X5V5_correr` dejó guardado (`curva.parquet`, `eventos.parquet` y `corrida.json`), de
principio a fin: no hay tramo apartado (`[X5V5-R1]`). `calcular` no lee nada: recibe las tablas.

Por hipótesis:
  - `valor_final` y `resultado` (valor final menos los 3.000 iniciales) a la última vela.
  - `peor_caida`: la mayor caída del valor de la cuenta respecto de su máximo, como fracción, con los 3.000 iniciales
    contando como el primer máximo. `caida_dias` cuenta desde el último momento en el máximo hasta que lo recuperó, o
    hasta la última vela si no lo recuperó (`recuperada` False). Es la caída de esa peor racha, no la de cualquier otra.
  - `por_anio`: cuánto cambió el valor en cada año calendario (el primero parte de los 3.000, el último llega a la última vela).
  - `max_oa` (más Órdenes Abiertas al cierre de una hora: los eventos traen la hora y no el minuto, así que dentro de
    una misma hora no se puede ordenar una compra contra un cierre; el simulador puede haber llegado a una más dentro
    de la hora), `compras` y `costo_spread_usd` (compras × spread de compra de la ficha × unidades por OA: el simulador
    opera con spread 0).
  - `nivel_riesgo` con su `zona` (colores de `config.py`) y `en_juego_max`: la mayor fracción de la cuenta que se
    perdería si todas las OA del momento llegaran a su `PERDIDA_MAX` (el tope de OA es el límite de esa fracción).
  - `quemada`: el valor de la cuenta llegó a 0 o menos.
  - `f1`, `f2`, `f3` y `puntaje`: los tres objetivos del criterio v3 y el número con que termina la combinación
    activo-hipótesis. `puntaje_v2` es el del criterio anterior, para poder comparar.

Componentes (`COMPONENTES`): `valor_final` (más es mejor) y `peor_caida` (menos es mejor). Cada uno se mide por hipótesis y
por separado, y lleva la serie en el tiempo que se grafica (`X5V5_graficos.py`). Sumar un componente a la frontera es una
entrada nueva en `COMPONENTES` y su clave en `calcular`.

Puntaje (v3; Mauricio, 2026-12-21, `[X5V5-D5]`): una suma ponderada de objetivos, sin tope de caída. Desde el 2026-12-24
(`[X5V5-F16]`) el peso de la caída va a la mitad (`FACTOR_CAIDA` de `X5V5_activos.py`, ya dentro de la ficha).

    puntaje = w1 · F1 − w2 · F2 − w3 · F3

`F1` = valor final / capital (sin logaritmo), `F2` = peor caída y `F3` = error estándar, entre semillas, del puntaje de los
dos primeros (`w1 · F1 − w2 · F2` de cada semilla: desvío / √n). `F1` y `F2` son los promedios de las semillas. Los pesos
son `w_i = 1 / promedio(F_i)` y están fijos en la ficha del activo; sumar un objetivo es agregar su término y su peso. Con
una sola corrida no hay dispersión (`F3` = 0): así es sin azar, porque el resultado no cambia con la semilla. Una cuenta
quemada se puntúa como si hubiera terminado con el 1 % del capital (`PISO_VALOR`), queda al fondo y no compite como mejor.
La mejor es la de mayor puntaje (a igual puntaje, la más antigua). Como `F3` descuenta, puede no estar en la frontera de
valor final y peor caída. Más semillas con el mismo desvío bajan `F3` y suben el puntaje.

Criterio v4 (el de hoy, Mauricio, 2026-12-24, `[X5V5-F16]`): el puntaje de arriba más una condición de validez. Una cuenta
que opera menos de `MIN_COMPRAS_ANIO` compras al año no cuenta como mejor ni entra a la frontera: sigue en la tabla y en el
panel, pero detrás de las que operan (`opera`, `compras_anio`). En una hipótesis con variantes la regla se aplica por
combinación: gana la de mayor puntaje entre las que operan, y solo si ninguna opera la hipótesis queda sin operar.
Con el puntaje solo, una cuenta quieta (cupo de OA en 0, 2 niveles) ganaba por no arriesgar.

Criterio (con versión). El v3 es el puntaje sin la condición de validez. El v2 era `ln(valor final / capital) − peor caída`, sin mirar la dispersión. El v1 es biobjetivo: no
hay una sola mejor, las mejores son las de la frontera, las que ninguna otra supera a la vez en valor final y en peor caída.
El v0 da por mejor la de mayor `valor_final` entre las no quemadas (la caída solo desempata). Cambiar de criterio es agregar
una versión a `CRITERIOS` y volver a evaluar: las métricas se leen de lo guardado, no hay que repetir ninguna corrida.
"""

import argparse
import json
import math
import sys
from pathlib import Path
from typing import NamedTuple

import numpy as np
import pandas as pd
from scipy.stats import norm
from scipy.stats import t as student_t

import config as gc
import X5V4_objetivo as objetivo
import X5V5_activos as activos

CAPITAL = 3000.0
VERSION_CRITERIO = 4
MIN_COMPRAS_ANIO = 12   # operar es comprar al menos una vez al mes en promedio (Mauricio, 2026-12-24, `[X5V5-F16]`)
DIAS_ANIO = 365.25
PISO_VALOR = 0.01   # fracción del capital con que puntúa una cuenta quemada (el logaritmo pide un valor mayor que 0)
ZONAS = ((14, 'verde'), (21, 'amarilla'), (100, 'roja'))  # hasta qué `NIVEL_RIESGO` llega cada zona (tabla de config.py)


def zona(nivel_riesgo: int) -> str:
    return next(nombre for tope, nombre in ZONAS if nivel_riesgo <= tope)


def puntaje(valor_final: float, peor_caida: float, capital: float = CAPITAL, peso_valor: float = 1.0,
            peso_caida: float = 1.0) -> float:
    """`w1 · F1 − w2 · F2` de una corrida (criterio v3 sin el término de dispersión), con `F1` = valor final / capital con
    piso en `PISO_VALOR` y `F2` = peor caída. Es el puntaje por semilla."""
    return peso_valor * max(valor_final, PISO_VALOR * capital) / capital - peso_caida * peor_caida


def puntaje_v2(valor_final: float, peor_caida: float, capital: float = CAPITAL) -> float:
    """`ln(valor final / capital) − peor caída`, el criterio anterior (con los dos pesos en 1)."""
    return math.log(max(valor_final, PISO_VALOR * capital) / capital) - peor_caida


def objetivos(valores, caidas, capital: float = CAPITAL, peso_valor: float = 1.0, peso_caida: float = 1.0,
              peso_error: float = 1.0) -> dict:
    """`{f1, f2, f3, puntaje}` de una combinación a partir del valor final y la peor caída de cada una de sus semillas."""
    v = np.maximum(np.asarray(valores, dtype=float), PISO_VALOR * capital) / capital
    c = np.asarray(caidas, dtype=float)
    s = peso_valor * v - peso_caida * c
    f1, f2 = float(v.mean()), float(c.mean())
    f3 = float(s.std(ddof=1) / math.sqrt(len(s))) if len(s) > 1 else 0.0
    return {'f1': f1, 'f2': f2, 'f3': f3, 'puntaje': peso_valor * f1 - peso_caida * f2 - peso_error * f3}


def compras_por_anio(compras: float, dias: float) -> float:
    """Compras al año de una cuenta que hizo `compras` en `dias` días de periodo."""
    return float(compras) * DIAS_ANIO / dias if dias > 0 else 0.0


def opera(compras: float, dias: float, minimo: float | None = None) -> bool:
    return compras_por_anio(compras, dias) >= (MIN_COMPRAS_ANIO if minimo is None else minimo)


NIVEL_CONFIABLE = 0.95   # confiabilidad a la que se pide cuántas semillas harían falta


def _confiabilidad(ee: float, tol: float, n: int) -> float:
    return 1.0 if ee == 0 else float(2 * student_t.cdf(tol / ee, n - 1) - 1)


def resumen_semillas(valores) -> dict:
    """Promedio y desvío (de la muestra, n − 1) de lo que dio cada semilla. Con una sola, sin desvío."""
    x = np.asarray(valores, dtype=float)
    return {'promedio': float(x.mean()), 'desvio': float(x.std(ddof=1)) if len(x) > 1 else None}


def confiabilidad(puntajes, tol: float) -> dict | None:
    """Cuán seguros estamos de que el promedio de las semillas sea el promedio real de la combinación (`[X5V5-C3]`).

    Con `n` semillas: promedio, desvío (n − 1), error estándar `EE = desvío / √n` y
    `confiabilidad = P(|promedio real − promedio medido| < tol) = 2 · F_t(tol / EE; n − 1) − 1`, con `F_t` la distribución
    t de Student acumulada. Devuelve también los números intermedios de cada cuenta (`suma`, `suma_cuadrados`, `t`,
    `grados_libertad`) y cuántas semillas harían falta para llegar a `NIVEL_CONFIABLE` con este mismo desvío. Con menos de
    dos semillas no hay desvío: devuelve None."""
    x = np.asarray(puntajes, dtype=float)
    n = len(x)
    if n < 2:
        return None
    promedio = float(x.mean())
    suma_cuadrados = float(((x - promedio) ** 2).sum())
    desvio = math.sqrt(suma_cuadrados / (n - 1))
    ee = desvio / math.sqrt(n)
    # Con el desvío medido, el piso es el caso normal (z = 1,96); la t pide algunas más y se sube de a una.
    faltan = max(2, math.ceil((norm.ppf((1 + NIVEL_CONFIABLE) / 2) * desvio / tol) ** 2))
    while _confiabilidad(desvio / math.sqrt(faltan), tol, faltan) < NIVEL_CONFIABLE:
        faltan += 1
    return {'n': n, 'suma': float(x.sum()), 'promedio': promedio, 'suma_cuadrados': suma_cuadrados, 'desvio': desvio,
            'ee': ee, 'tol': float(tol), 'grados_libertad': n - 1, 't': None if ee == 0 else tol / ee,
            'confiabilidad': _confiabilidad(ee, tol, n), 'semillas_para_confiable': faltan}


def separacion(a: dict, b: dict) -> float | None:
    """Cuánto se separan dos promedios, en errores estándar: `(promedio a − promedio b) / √(EE_a² + EE_b²)`."""
    error = math.hypot(a['ee'], b['ee'])
    return None if error == 0 else (a['promedio'] - b['promedio']) / error


def _caida(valor: np.ndarray, capital: float) -> tuple:
    maximo = np.maximum.accumulate(np.maximum(valor, capital))
    return maximo, 1 - valor / maximo


def _peor_caida(ts: pd.Series, valor: np.ndarray, capital: float) -> dict:
    maximo, caida = _caida(valor, capital)
    k = int(np.argmax(caida))
    if caida[k] <= 0:
        return {'peor_caida': 0.0, 'peor_caida_usd': 0.0, 'caida_pico': None, 'caida_minimo': None, 'caida_fin': None,
                'caida_dias': 0.0, 'recuperada': True}
    pico = maximo[k]
    antes = np.flatnonzero(valor[:k + 1] >= pico)
    i_pico = int(antes[-1]) if len(antes) else 0   # si nunca llegó al máximo, la racha parte con la cuenta
    despues = np.flatnonzero(valor[k + 1:] >= pico)
    i_fin = k + 1 + int(despues[0]) if len(despues) else None
    fin = ts.iloc[i_fin] if i_fin is not None else ts.iloc[-1]
    return {'peor_caida': float(caida[k]), 'peor_caida_usd': float(pico - valor[k]), 'caida_pico': ts.iloc[i_pico],
            'caida_minimo': ts.iloc[k], 'caida_fin': ts.iloc[i_fin] if i_fin is not None else None,
            'caida_dias': round((fin - ts.iloc[i_pico]) / pd.Timedelta(days=1), 2), 'recuperada': i_fin is not None}


class Componente(NamedTuple):
    etiqueta: str
    unidad: str
    sentido: str     # 'max': más es mejor; 'min': menos es mejor
    serie: object    # (curva, capital) -> pd.Series con ts de índice: el componente en el tiempo (la que se grafica)
    referencia: object = None   # capital -> valor de la línea de referencia del gráfico, si tiene


def _serie_valor(curva: pd.DataFrame, capital: float) -> pd.Series:
    return curva.set_index('ts')['valor'].astype(float)


def _serie_caida(curva: pd.DataFrame, capital: float) -> pd.Series:
    return pd.Series(_caida(curva['valor'].to_numpy(float), capital)[1], index=curva['ts'])


COMPONENTES = {
    'valor_final': Componente('Valor de la cuenta', 'USD', 'max', _serie_valor, lambda capital: capital),
    'peor_caida': Componente('Caída desde el máximo', 'fracción', 'min', _serie_caida),
}


def calcular(curva: pd.DataFrame, eventos: pd.DataFrame, *, nivel_riesgo: int, spread_compra_usd: float,
             unidades_por_oa: float, perdida_por_oa: float = 1.0, capital: float = CAPITAL, quemada: bool = False,
             peso_valor: float = 1.0, peso_caida: float = 1.0) -> dict:
    """Métricas de una cuenta a partir de su `curva` (ts, valor, n_oa, perdida_max) y sus `eventos` (ts, evento).
    `unidades_por_oa`: unidades del activo por OA; `perdida_por_oa`: cuánto pesa una OA en `PERDIDA_MAX` (lote / lote mínimo)."""
    valor = curva['valor'].to_numpy(float)
    ts = curva['ts'].reset_index(drop=True)
    fin_de_anio = pd.Series(valor).groupby(ts.dt.year.to_numpy()).last()
    por_anio = fin_de_anio.diff().fillna(fin_de_anio.iloc[0] - capital)
    en_juego = curva['n_oa'] * curva['perdida_max'] * perdida_por_oa / curva['valor'].where(curva['valor'] > 0)
    compras = int((eventos['evento'] == 'compra').sum())
    caida = _peor_caida(ts, valor, capital)
    dias = float((ts.iloc[-1] - ts.iloc[0]).total_seconds() / 86400)
    return {
        'valor_final': float(valor[-1]), 'resultado': float(valor[-1] - capital),
        **caida,
        **objetivos([valor[-1]], [caida['peor_caida']], capital, peso_valor, peso_caida),
        'puntaje_v2': puntaje_v2(float(valor[-1]), caida['peor_caida'], capital),
        'por_anio': {int(a): float(x) for a, x in por_anio.items()},
        'max_oa': int(curva['n_oa'].max()), 'compras': compras,
        'dias': dias, 'compras_anio': compras_por_anio(compras, dias), 'opera': opera(compras, dias),
        'costo_spread_usd': compras * spread_compra_usd * unidades_por_oa,
        'nivel_riesgo': nivel_riesgo, 'zona': zona(nivel_riesgo), 'en_juego_max': float(en_juego.max(skipna=True)),
        'quemada': bool(quemada or valor.min() <= 0),
        'hasta': ts.iloc[-1],
    }


def de_tablas(activo: str, curva: pd.DataFrame, eventos: pd.DataFrame, *, capital: float, nivel_riesgo: int,
              quemada: bool) -> dict:
    """`calcular` con lo que depende del activo (spread, unidades, lotes y pesos de su ficha)."""
    ficha = activos.ficha_de(activo)
    return calcular(
        curva, eventos, nivel_riesgo=nivel_riesgo, spread_compra_usd=ficha.spread_compra_usd,
        unidades_por_oa=gc.LOTAJES[activo] * gc.UNITS[activo], perdida_por_oa=gc.LOTAJES[activo] / gc.MIN_LOTAJES[activo],
        capital=capital, quemada=quemada, peso_valor=ficha.peso_valor, peso_caida=ficha.peso_caida)


def de_corrida(carpeta: Path) -> dict:
    """Métricas de una corrida guardada, de principio a fin. Si la hipótesis tenía variantes (`[X5V5-B5]`),
    la corrida guardada es una sola de la combinación ganadora, y los objetivos y el puntaje son los de la mejor
    combinación de `corridas.parquet` (sin ese archivo, el `puntaje` que dejó anotado la corrida)."""
    carpeta = Path(carpeta)
    corrida = json.loads((carpeta / 'corrida.json').read_text(encoding='utf-8'))
    m = de_tablas(
        corrida['activo'], pd.read_parquet(carpeta / 'curva.parquet'), pd.read_parquet(carpeta / 'eventos.parquet'),
        capital=corrida['partida']['capital'], nivel_riesgo=corrida['partida']['nivel_riesgo'],
        quemada=corrida['ts_quemado'] is not None)
    if 'variantes' not in corrida:
        return m
    ruta = carpeta / 'corridas.parquet'
    if not ruta.exists():
        m['puntaje'] = corrida['variantes']['puntaje_promedio']
        return m
    ficha = activos.ficha_de(corrida['activo'])
    capital = corrida['partida']['capital']
    combos = [g for _, g in pd.read_parquet(ruta).groupby('combinacion')]
    candidatas = [(objetivos(g['valor_final'], g['peor_caida'], capital, ficha.peso_valor, ficha.peso_caida, ficha.peso_error),
                   float(g['compras'].mean())) for g in combos]
    operan = [c for c in candidatas if opera(c[1], m['dias'])]
    o, compras = max(operan or candidatas, key=lambda c: c[0]['puntaje'])
    m.update(o)
    m.update({'compras_anio': compras_por_anio(compras, m['dias']), 'opera': bool(operan)})
    m['puntaje_v2'] = max(float(np.mean([puntaje_v2(v, c, capital) for v, c in zip(g['valor_final'], g['peor_caida'])]))
                          for g in combos)
    return m


def retiradas(activo: str, destino: Path = gc.CARPETA_X5_V5) -> dict:
    """{hipótesis: retirada} según `memoria.json` del activo (`[X5V5-F10b]`): hipótesis que Mauricio sacó del mapa, con su
    razón. Su carpeta sigue en disco, pero no cuentan para la mejor, el panel ni el resumen. Una memoria ilegible levanta el
    error: leerla como vacía devolvería al mapa lo que se retiró."""
    ruta = Path(destino) / activo / 'memoria.json'
    if not ruta.exists():
        return {}
    hipotesis = json.loads(ruta.read_text(encoding='utf-8')).get('hipotesis', {})
    return {h: e['retirada'] for h, e in hipotesis.items() if e.get('retirada')}


def descartadas(activo: str, destino: Path = gc.CARPETA_X5_V5) -> dict:
    """{hipótesis: descartada} según `memoria.json` (`[X5V5-F13]`): hipótesis que quedaron fuera de las 8 mejores. Su carpeta
    de corrida se borra (queda su `H###.py` y su línea en la memoria); si un corte dejó la carpeta, igual no cuenta."""
    ruta = Path(destino) / activo / 'memoria.json'
    if not ruta.exists():
        return {}
    hipotesis = json.loads(ruta.read_text(encoding='utf-8')).get('hipotesis', {})
    return {h: e['descartada'] for h, e in hipotesis.items() if e.get('descartada')}


def corridas(activo: str, destino: Path = gc.CARPETA_X5_V5, con_retiradas: bool = False) -> list:
    """Carpetas de las corridas completas del activo (las que se están armando no cuentan). Sin las retiradas ni las
    descartadas (fuera de las 8 mejores, `[X5V5-F13]`), salvo que `con_retiradas` pida lo que hay en disco (para numerar
    hipótesis nuevas y revisar integridad)."""
    raiz = Path(destino) / activo
    if not raiz.exists():
        return []
    fuera = set() if con_retiradas else set(retiradas(activo, destino)) | set(descartadas(activo, destino))
    return sorted(p for p in raiz.iterdir()
                  if p.is_dir() and not p.name.startswith('.') and p.name not in fuera and (p / 'corrida.json').exists())


def historial(activo: str, destino: Path = gc.CARPETA_X5_V5) -> dict:
    """{hipótesis: métricas} de todas las corridas completas del activo."""
    return {p.name: de_corrida(p) for p in corridas(activo, destino)}


# ─── Criterio ────────────────────────────────────────────────────────────────────────────────────

class Evaluacion(NamedTuple):
    version: int
    mejor: str | None        # None si ninguna sobrevivió o si el criterio es biobjetivo (v1: las mejores son la frontera); v2: la de mayor puntaje
    frontera: list           # de menos a más caída
    quemadas: list           # no compiten
    sin_operar: tuple = ()   # v4: operan menos de `MIN_COMPRAS_ANIO` al año; no compiten (las quemadas no entran aquí)


def criterio_v0(tabla: pd.DataFrame) -> tuple:
    """Mayor valor final sin quemar la cuenta (a igual valor, menos caída) y la frontera de valor final y peor caída."""
    vivas = tabla[~tabla['quemada']].sort_index()
    if vivas.empty:
        return None, []
    mejor = vivas.sort_values(['valor_final', 'peor_caida'], ascending=[False, True], kind='stable').index[0]
    return mejor, list(objetivo.frontera(vivas, riesgo='peor_caida', ganancia='valor_final').index)


def frontera_n(tabla: pd.DataFrame) -> list:
    """Hipótesis que ninguna otra supera en todos los `COMPONENTES` a la vez (y mejor en alguno). Con dos componentes da lo
    mismo que `X5V4_objetivo.frontera`. Dos con los mismos valores: queda la primera. De menos a más valor en el primero."""
    signo = pd.Series({c: 1.0 if k.sentido == 'max' else -1.0 for c, k in COMPONENTES.items()})
    p = (tabla[list(COMPONENTES)].astype(float) * signo).sort_index()
    p = p[~p.duplicated(keep='first')]
    queda = [h for h in p.index if not any((p.loc[o] >= p.loc[h]).all() and (p.loc[o] > p.loc[h]).any() for o in p.index if o != h)]
    return list(p.loc[queda].sort_values(list(p.columns), kind='stable').index)


def criterio_v1(tabla: pd.DataFrame) -> tuple:
    """Biobjetivo (los `COMPONENTES`): sin una sola mejor; las mejores son la frontera entre las no quemadas."""
    vivas = tabla[~tabla['quemada']]
    return (None, frontera_n(vivas)) if not vivas.empty else (None, [])


def _mayor(tabla: pd.DataFrame, columna: str) -> tuple:
    """La de mayor `columna` entre las no quemadas (a igual valor, la primera por nombre, o sea la más antigua) y la frontera."""
    vivas = tabla[~tabla['quemada']].sort_index()
    if vivas.empty:
        return None, []
    return vivas[columna].astype(float).idxmax(), frontera_n(vivas)


def criterio_v2(tabla: pd.DataFrame) -> tuple:
    return _mayor(tabla, 'puntaje_v2' if 'puntaje_v2' in tabla else 'puntaje')


def criterio_v3(tabla: pd.DataFrame) -> tuple:
    return _mayor(tabla, 'puntaje')


def criterio_v4(tabla: pd.DataFrame) -> tuple:
    """El puntaje del v3 entre las que operan al menos `MIN_COMPRAS_ANIO` compras al año; las demás no son la mejor ni
    entran a la frontera. Sin la columna `opera` (métricas anteriores a v4) es el v3."""
    if 'opera' not in tabla:
        return criterio_v3(tabla)
    return _mayor(tabla[tabla['opera'].astype(bool)], 'puntaje')


CRITERIOS = {0: criterio_v0, 1: criterio_v1, 2: criterio_v2, 3: criterio_v3, 4: criterio_v4}


def evaluar(metricas: dict, version: int = VERSION_CRITERIO) -> Evaluacion:
    """Aplica el criterio `version` a {hipótesis: métricas}. Con otra versión se recalcula sin repetir corridas."""
    columnas = [*COMPONENTES, 'quemada', *(c for c in ('puntaje', 'puntaje_v2', 'opera') if all(c in m for m in metricas.values()))]
    tabla = pd.DataFrame({h: {c: m[c] for c in columnas} for h, m in metricas.items()}).T
    tabla['quemada'] = tabla['quemada'].astype(bool)
    if 'opera' in tabla:
        tabla['opera'] = tabla['opera'].astype(bool)
    tabla[list(COMPONENTES)] = tabla[list(COMPONENTES)].astype(float)
    mejor, frontera = CRITERIOS[version](tabla)
    sin_operar = sorted(tabla.index[~tabla['opera'] & ~tabla['quemada']]) if version >= 4 and 'opera' in tabla else []
    return Evaluacion(version, mejor, frontera, sorted(tabla.index[tabla['quemada']]), sin_operar)


def ordenar(metricas: dict, version: int = VERSION_CRITERIO) -> list:
    """Las hipótesis de la mejor a la peor según el criterio `version` (`[X5V5-C5]`): las no quemadas por su clave de
    orden, y detrás las que operan menos del mínimo (v4) y las quemadas por nombre. A igual valor va primero la más
    antigua (por nombre), como en `_mayor`. La
    primera es `evaluar(...).mejor` cuando el criterio tiene una sola mejor. El criterio v1 no ordena (es biobjetivo) y se
    ordena por puntaje."""
    quemadas = sorted(h for h, m in metricas.items() if m['quemada'])
    vivas = sorted(h for h in metricas if h not in quemadas)
    # v4: las que operan menos del mínimo van detrás de las que operan (entre ellas, por puntaje) y delante de las quemadas
    inactivas = sorted((h for h in vivas if version >= 4 and not metricas[h].get('opera', True)),
                       key=lambda h: -metricas[h]['puntaje'])
    vivas = [h for h in vivas if h not in inactivas]
    if version == 0:
        vivas.sort(key=lambda h: (-metricas[h]['valor_final'], metricas[h]['peor_caida']))
    else:
        clave = 'puntaje_v2' if version == 2 and all('puntaje_v2' in m for m in metricas.values()) else 'puntaje'
        vivas.sort(key=lambda h: -metricas[h][clave])
    return vivas + inactivas + quemadas


# ─── Línea de comandos ───────────────────────────────────────────────────────────────────────────

def _tabla(metricas: dict, ev: Evaluacion) -> str:
    cab = f'{"hipótesis":<10}{"puntaje":>9}{"valor final":>13}{"peor caída":>12}{"días":>8}{"recup.":>8}{"max OA":>8}' \
          f'{"compras":>9}{"costo USD":>11}{"riesgo":>14}  nota'
    filas = [cab]
    clave = 'puntaje_v2' if ev.version == 2 else 'puntaje'
    for h, m in sorted(metricas.items(), key=lambda x: -x[1][clave]):
        nota = ' '.join(n for n, c in (('mejor', h == ev.mejor), ('frontera', h in ev.frontera), ('quemada', h in ev.quemadas), ('sin operar', h in ev.sin_operar)) if c)
        filas.append(f'{h:<10}{m[clave]:>9.3f}{m["valor_final"]:>13,.2f}{m["peor_caida"]:>11.1%}{m["caida_dias"]:>9.1f}'
                     f'{"sí" if m["recuperada"] else "no":>8}{m["max_oa"]:>8}{m["compras"]:>9}{m["costo_spread_usd"]:>11.2f}'
                     f'{m["nivel_riesgo"]:>8} {m["zona"]:<5}  {nota}')
    return '\n'.join(filas)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Métricas de las hipótesis de un activo y cuál es la mejor.')
    ap.add_argument('--activo', default='BTCUSD')
    ap.add_argument('--criterio', type=int, default=VERSION_CRITERIO, help='versión del criterio')
    ap.add_argument('--destino', type=Path, default=gc.CARPETA_X5_V5)
    args = ap.parse_args(argv)
    if args.criterio not in CRITERIOS:
        print(f'No existe el criterio {args.criterio}; hay: {sorted(CRITERIOS)}', file=sys.stderr)
        return 1
    metricas = historial(args.activo, args.destino)
    if not metricas:
        print(f'{args.activo}: no hay corridas en {Path(args.destino) / args.activo}')
        return 0
    ev = evaluar(metricas, args.criterio)
    print(f'{args.activo}, criterio v{ev.version}, de principio a fin (hasta {max(m["hasta"] for m in metricas.values())})')
    print(_tabla(metricas, ev))
    if ev.mejor is None and ev.frontera:
        print('Las mejores son las de la frontera: ninguna otra tiene a la vez más valor final y menos caída.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
