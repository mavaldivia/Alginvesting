"""
X5V5_graficos.py

Gráficos de cada componente por hipótesis, por separado (`[X5V5-B3]`, ampliado el 2026-12-20).

    caffeinate -i python scripts/X5V5_graficos.py --activo BTCUSD [--criterio 3] [--hipotesis H000 H003]

Deja en `resources/x5/v5/{ACTIVO}/graficos/`:
  - un gráfico por componente de `X5V5_metricas.COMPONENTES` (hoy `valor_final.png` y `peor_caida.png`): una línea por
    hipótesis en el tiempo, solo del tramo de aprendizaje (`reservado/` no se abre). Más abajo siempre es peor.
  - un plano por cada par de componentes (hoy `plano_valor_final_peor_caida.png`): un punto por hipótesis, con las de
    la frontera marcadas. Con un componente nuevo en `COMPONENTES` salen solos su gráfico y sus planos.
  - `componentes.csv`: los datos detrás de los gráficos, una fila por hipótesis.

Los componentes se miran por separado y sin ponderar. Cuando haya que ponderarlos, se decide mirando estos gráficos.
Los colores son los de la paleta de referencia (ocho hipótesis con color, ordenadas por su número; el resto, en gris),
así que además del color cada línea lleva su nombre al final y una leyenda.
"""

import argparse
import json
import re
import sys
from itertools import combinations
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402
import pandas as pd  # noqa: E402

import config as gc  # noqa: E402
import X5V5_metricas as mt  # noqa: E402

SERIES = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2', '#ec4647']
GRIS, TEXTO, TEXTO_2, REJILLA, EJE = '#b5b5b5', '#191919', '#666666', '#e8e8e8', '#c9c9c9'
MAX_ROTULOS = 4   # nombres al final de la línea; las demás se leen en la leyenda


def color_de(hipotesis: str) -> str:
    n = re.search(r'\d+', hipotesis)
    return SERIES[int(n.group())] if n and int(n.group()) < len(SERIES) else GRIS


def _formato(unidad: str):
    if unidad == 'USD':
        return lambda v, _=None: f'{v:,.0f}'.replace(',', '.')
    if unidad == 'fracción':
        return lambda v, _=None: f'{v * 100:.0f} %'
    return lambda v, _=None: f'{v:g}'


def _unidad(k) -> str:
    return '%' if k.unidad == 'fracción' else k.unidad


def _titulo(fig, titulo: str, subtitulo: str):
    fig.text(0.06, 0.96, titulo, fontsize=14, color=TEXTO, ha='left', va='top')
    fig.text(0.06, 0.915, subtitulo, fontsize=9.5, color=TEXTO_2, ha='left', va='top')


def _ejes(ax, fx=None, fy=None):
    for lado in ('top', 'right'):
        ax.spines[lado].set_visible(False)
    for lado in ('left', 'bottom'):
        ax.spines[lado].set_color(EJE)
    ax.tick_params(colors=TEXTO_2, labelsize=9, length=3)
    ax.grid(axis='y', color=REJILLA, lw=0.7)
    ax.set_axisbelow(True)
    if fx:
        ax.xaxis.set_major_formatter(FuncFormatter(fx))
    if fy:
        ax.yaxis.set_major_formatter(FuncFormatter(fy))


def _separar(valores: dict, minimo: float) -> dict:
    """Altura de cada nombre al final de la línea: lo más cerca del valor real con `minimo` de aire entre uno y otro."""
    pos, previo = {}, None
    for h, v in sorted(valores.items(), key=lambda x: x[1]):
        pos[h] = v if previo is None or v - previo >= minimo else previo + minimo
        previo = pos[h]
    return pos


def cargar(activo: str, destino: Path = gc.CARPETA_X5_V5) -> dict:
    """{hipótesis: (curva con ts y valor, capital)}, solo del aprendizaje."""
    salida = {}
    for c in mt.corridas(activo, destino):
        capital = json.loads((c / 'corrida.json').read_text(encoding='utf-8'))['partida']['capital']
        salida[c.name] = (pd.read_parquet(c / 'curva.parquet', columns=['ts', 'valor']), capital)
    return salida


def graficar_serie(clave: str, curvas: dict, ev: mt.Evaluacion, quemadas: set, activo: str, hasta, ruta: Path) -> None:
    """Una línea por hipótesis de `curvas` con el componente `clave` en el tiempo."""
    k = mt.COMPONENTES[clave]
    fmt = _formato(k.unidad)
    fig, ax = plt.subplots(figsize=(11, 5.4), dpi=130, facecolor='white')
    fig.subplots_adjust(left=0.08, right=0.93, top=0.80, bottom=0.17)
    finales, lineas, ultimo = {}, [], {}
    for h, (cv, capital) in curvas.items():
        s = k.serie(cv, capital)
        s = (s.resample('D').max() if k.sentido == 'min' else s.resample('D').last()).dropna()
        gruesa = h in ev.frontera
        nombre = f'{h} (quemada)' if h in quemadas else h
        lineas.append(ax.plot(s.index, s.to_numpy(), color=color_de(h), lw=2.0 if gruesa else 1.2, label=nombre,
                              solid_capstyle='round', zorder=3 if gruesa else 2)[0])
        finales[h], ultimo[h] = float(s.iloc[-1]), s.index[-1]
    capital0 = next(iter(curvas.values()))[1]
    if k.referencia is not None:
        ax.axhline(k.referencia(capital0), color=TEXTO_2, lw=0.8, ls=(0, (4, 3)), zorder=1)
        ax.annotate(f'{fmt(k.referencia(capital0))} {_unidad(k)} al partir', (0.995, k.referencia(capital0)),
                    xycoords=('axes fraction', 'data'), xytext=(0, 4), textcoords='offset points', ha='right',
                    fontsize=8.5, color=TEXTO_2)
    if k.sentido == 'min':
        ax.invert_yaxis()
    ax.set_ylabel(f'{k.etiqueta} ({_unidad(k)})', color=TEXTO_2, fontsize=9.5)
    _ejes(ax, fy=fmt)
    ax.margins(x=0.01)
    fin = max(ultimo.values())
    ini, y0, y1 = ax.get_xlim()[0], *ax.get_ylim()
    span = fin - pd.Timestamp(matplotlib.dates.num2date(ini)).tz_localize(None)
    ax.set_xlim(ini, matplotlib.dates.date2num(fin + 0.09 * span))
    elegidas = [h for h in ev.frontera[-MAX_ROTULOS:] if h in curvas] or list(curvas)[:MAX_ROTULOS]
    for h, y in _separar({h: finales[h] for h in elegidas}, 0.045 * abs(y1 - y0)).items():
        ax.annotate(h, (ultimo[h], finales[h]), xytext=(fin + 0.02 * span, y), textcoords='data', fontsize=9, color=TEXTO,
                    va='center', annotation_clip=False, arrowprops=dict(arrowstyle='-', color=color_de(h), lw=0.8))
    if len(curvas) > 1:
        ax.legend(handles=lineas, frameon=False, ncol=min(len(lineas), 8), loc='upper center', bbox_to_anchor=(0.5, -0.1),
                  fontsize=9, labelcolor=TEXTO_2)
    sentido = 'más arriba es mejor' if k.sentido == 'max' else 'más abajo es peor'
    _titulo(fig, f'{activo}: {k.etiqueta.lower()} por hipótesis',
            f'{sentido}; línea gruesa = en la frontera; solo tramo de aprendizaje, hasta {pd.Timestamp(hasta):%Y-%m-%d}')
    fig.savefig(ruta, facecolor='white')
    plt.close(fig)


def graficar_plano(a: str, b: str, tabla: pd.DataFrame, ev: mt.Evaluacion, activo: str, hasta, ruta: Path) -> None:
    """Un punto por hipótesis: `a` en el eje vertical y `b` en el horizontal."""
    ka, kb = mt.COMPONENTES[a], mt.COMPONENTES[b]
    fig, ax = plt.subplots(figsize=(8.6, 6), dpi=130, facecolor='white')
    fig.subplots_adjust(left=0.12, right=0.95, top=0.84, bottom=0.12)
    front = [h for h in ev.frontera if h in tabla.index]
    if len(mt.COMPONENTES) == 2 and len(front) > 1:
        f = tabla.loc[front].sort_values(b)
        ax.plot(f[b], f[a], color=SERIES[0], lw=1.4, zorder=2)
    for h, fila in tabla.iterrows():
        quemada, en_f = bool(fila['quemada']), h in front
        if quemada:
            ax.scatter(fila[b], fila[a], marker='x', s=50, color=GRIS, zorder=3)
        else:
            ax.scatter(fila[b], fila[a], s=80, color=SERIES[0] if en_f else GRIS, edgecolor='white', linewidth=1.5, zorder=4)
        ax.annotate(f'{h} (quemada)' if quemada else f'{h} (mejor)' if h == ev.mejor else h, (fila[b], fila[a]), xytext=(7, 6), textcoords='offset points',
                    fontsize=8.5, color=TEXTO if en_f else TEXTO_2)
    _ejes(ax, _formato(kb.unidad), _formato(ka.unidad))
    ax.grid(axis='x', color=REJILLA, lw=0.7)
    mejor = lambda k: 'más es mejor' if k.sentido == 'max' else 'menos es mejor'  # noqa: E731
    ax.set_xlabel(f'{kb.etiqueta} ({mejor(kb)})', color=TEXTO_2, fontsize=9.5)
    ax.set_ylabel(f'{ka.etiqueta} ({mejor(ka)})', color=TEXTO_2, fontsize=9.5)
    _titulo(fig, f'{activo}: {ka.etiqueta.lower()} contra {kb.etiqueta.lower()}',
            f'una hipótesis por punto; en azul la frontera (ninguna otra la supera en todo a la vez); hasta {pd.Timestamp(hasta):%Y-%m-%d}')
    fig.savefig(ruta, facecolor='white')
    plt.close(fig)


def graficar(activo: str, destino: Path = gc.CARPETA_X5_V5, version: int = mt.VERSION_CRITERIO, solo: list = None) -> list:
    """Escribe los gráficos y `componentes.csv` del activo; devuelve las rutas. Con `solo` (nombres de hipótesis) las líneas
    y los puntos son esas; la frontera se calcula igual con todas."""
    destino = Path(destino)
    curvas = cargar(activo, destino)
    if not curvas:
        return []
    metricas = {h: mt.de_corrida(destino / activo / h) for h in curvas}
    ev = mt.evaluar(metricas, version)
    tabla = pd.DataFrame({h: {**{c: m[c] for c in mt.COMPONENTES}, 'quemada': m['quemada'], 'puntaje': m['puntaje'], 'puntaje_v2': m['puntaje_v2']} for h, m in metricas.items()}).T
    tabla[list(mt.COMPONENTES)] = tabla[list(mt.COMPONENTES)].astype(float)
    tabla['quemada'] = tabla['quemada'].astype(bool)
    tabla[['puntaje', 'puntaje_v2']] = tabla[['puntaje', 'puntaje_v2']].astype(float)
    hasta = max(m['hasta'] for m in metricas.values())
    quemadas = set(ev.quemadas)
    if solo:
        curvas = {h: v for h, v in curvas.items() if h in solo}
        faltan = sorted(set(solo) - set(curvas))
        if faltan:
            raise SystemExit(f'No hay corridas de: {", ".join(faltan)}')
    carpeta = destino / activo / 'graficos'
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = []
    claves = [c for c, k in mt.COMPONENTES.items() if k.serie is not None]
    for i, clave in enumerate(claves, 1):
        ruta = carpeta / f'{clave}.png'
        graficar_serie(clave, curvas, ev, quemadas, activo, hasta, ruta)
        rutas.append(ruta)
        print(f'Gráfico {i}/{len(claves)}: {ruta}')
    for a, b in combinations(mt.COMPONENTES, 2):
        ruta = carpeta / f'plano_{a}_{b}.png'
        graficar_plano(a, b, tabla.loc[list(curvas)], ev, activo, hasta, ruta)
        rutas.append(ruta)
        print(f'Plano: {ruta}')
    csv = carpeta / 'componentes.csv'
    tabla.assign(en_frontera=[h in ev.frontera for h in tabla.index]).rename_axis('hipotesis').to_csv(csv)
    rutas.append(csv)
    return rutas


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Gráficos de cada componente por hipótesis.')
    ap.add_argument('--activo', default='BTCUSD')
    ap.add_argument('--criterio', type=int, default=mt.VERSION_CRITERIO, help='versión del criterio (marca la frontera)')
    ap.add_argument('--hipotesis', nargs='+', metavar='H', help='solo estas hipótesis (por defecto, todas)')
    ap.add_argument('--destino', type=Path, default=gc.CARPETA_X5_V5)
    args = ap.parse_args(argv)
    if args.criterio not in mt.CRITERIOS:
        print(f'No existe el criterio {args.criterio}; hay: {sorted(mt.CRITERIOS)}', file=sys.stderr)
        return 1
    if not graficar(args.activo, args.destino, args.criterio, args.hipotesis):
        print(f'{args.activo}: no hay corridas en {Path(args.destino) / args.activo}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
