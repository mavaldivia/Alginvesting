"""
X5V5_activos.py

Ficha por activo del loop de X5 v5 (`[X5V5-A1]`) y revisión de sus datos.

La ficha tiene solo lo propio del loop. Lo del bróker (lote, unidades, apalancamiento, pérdida máxima) se lee de
`config.py` con `construir_params`, como en el resto del proyecto. Sumar un activo es agregar su ficha a `FICHAS`.

El corte no está en la ficha: es la última vela H1 que haya en `Data/`. Cada corrida toma los datos que existan en ese
momento; si se actualizan, la siguiente toma los nuevos. `huella_datos` identifica los datos de una corrida y se guarda
con ella. Lleva dos huellas por archivo:
  - `aprendizaje`: solo las velas anteriores a `reservado_desde`. Si no cambia, las hipótesis siguen siendo comparables
    (el valor al último día de aprendizaje no se mueve al llegar datos nuevos).
  - `total`: todas las velas. Cambia cada vez que llegan datos, aunque sea solo en el tramo reservado.

Uso:
    caffeinate -i python scripts/X5V5_activos.py revisar BTCUSD
"""

import argparse
import hashlib
import sys
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

import config as gc

# Tablas de velas que lee el loop: H1 (la cadencia del motor) y M1 (detalle dentro de la hora).
COLUMNAS_PRECIO = ('Open', 'High', 'Low', 'Close')


@dataclass(frozen=True)
class Ficha:
    activo: str
    inicio: str              # primera fecha que usa el loop (inclusive)
    reservado_desde: str     # el loop aprende con las velas anteriores; desde aquí es el tramo para validar
    ticks_desde: str         # primer día con ticks en `Data_ticks/` (control del motor, `[X5V5-A3]`)
    a_minimo: float          # `A` más bajo al que se le cree al motor: con menos, el orden entre hipótesis contra ticks no se sostiene
    opera: str               # '24/7' o 'sesion'
    spread_compra_usd: float # costo estimado de comprar, en USD de precio por compra (solo para la estimación de costo)
    umbral_aviso_usd: float  # mejora del valor final sobre la mejor vigente que justifica un aviso (`[X5V5-D3]`)
    nivel_riesgo: int        # `NIVEL_RIESGO` fijo de todas las hipótesis del activo (0 a 100, como en config.py); `MAX_OA` sale de él
    peso_valor: float = 1.0  # `w1` del puntaje (criterio v3, `X5V5_metricas.puntaje`): peso de F1 = valor final / capital
    peso_caida: float = 1.0  # `w2` del puntaje: peso de F2 = peor caída de la cuenta (fracción)
    peso_error: float = 1.0  # `w3` del puntaje: peso de F3 = error estándar entre semillas. Cambiar pesos es otra versión del criterio
    promedios_criterio: tuple = ()  # (F1, F2, F3) promedio con que se fijaron los pesos (`w_i = 1 / promedio(F_i)`)
    origen_pesos: str = ''   # de dónde salieron esos promedios, tal como lo muestra el panel (`[X5V5-C6]`)
    resumen_cada: int = 5    # cada cuántas iteraciones cerradas se avisa un resumen al celular (`[X5V5-D3]`, `X5V5_resumen`)
    tol_confiabilidad: float = 0.10  # `tol` de la confiabilidad (`[X5V5-C3]`): cuánto puede errar el promedio de las semillas, en puntaje (~10 % del valor final)


# Criterio v3 de BTCUSD (`[X5V5-D5]`): promedio de cada componente sobre las 105 candidatas de H000 a H019 (F3 sin H000 y
# H001, que tienen una sola corrida y no miden dispersión). Quedan fijos: recalcularlos movería el puntaje de todas.
_PROMEDIOS_BTCUSD = (1.53848, 0.667455, 0.0495755)


FICHAS = {
    'BTCUSD': Ficha(
        activo='BTCUSD',
        inicio=gc.FECHA_INICIAL,
        # Último 10 % de 2022-01-01 a 2026-12-16 (1.811 días): el aprendizaje llega al 2026-06-18. Fija aunque lleguen
        # datos nuevos (plan x5v5_plan.md, apartado 9).
        reservado_desde='2026-06-19',
        ticks_desde='2026-01-01',
        # Medido contra ticks en 40 hipótesis por 6 meses (`X5/verificaciones_v5/A3/A3_resultados.md`, 2026-12-18): con
        # `A` >= 3 el orden entre hipótesis es el mismo en minutos y en ticks; con `A` = 2 hay pares al revés.
        a_minimo=3.0,
        opera='24/7',
        # En la demo el precio de compra salió +4,48 USD sobre el soporte en 51 de 70 compras (448 puntos de spread,
        # X5/verificaciones_v4/P6_resultados.md). El simulador opera con spread 0.
        spread_compra_usd=4.48,
        # Provisorio: 10 % de los 3.000 USD iniciales. Se ajusta con las primeras corridas.
        umbral_aviso_usd=300.0,
        # Tope 0,85 (verde), el de la demo hoy. Propio del loop: subirlo en la demo (config.py) no lo mueve.
        nivel_riesgo=10,
        # Mauricio, 2026-12-21: `w_i = 1 / promedio(F_i)`, para que los tres queden al mismo nivel.
        peso_valor=1 / _PROMEDIOS_BTCUSD[0],
        peso_caida=1 / _PROMEDIOS_BTCUSD[1],
        peso_error=1 / _PROMEDIOS_BTCUSD[2],
        promedios_criterio=_PROMEDIOS_BTCUSD,
        origen_pesos='Promedio de cada F sobre las 105 candidatas de H000 a H019 (el de F3 sin H000 y H001, que tienen una '
                     'sola corrida y no miden dispersión). Quedan fijos: recalcularlos movería el puntaje de todas.',
        # Confirmado por Mauricio (2026-12-20): un resumen cada 5 iteraciones.
        resumen_cada=5,
        # Confirmado por Mauricio (2026-12-20): 0,10 de puntaje es más o menos un 10 % del valor final.
        tol_confiabilidad=0.10,
    ),
}


def ficha_de(activo: str) -> Ficha:
    if activo not in FICHAS:
        raise KeyError(f'{activo} no tiene ficha en X5V5_activos.FICHAS (fichas: {", ".join(FICHAS)})')
    return FICHAS[activo]


# ─── Datos ───────────────────────────────────────────────────────────────────

def _leer(carpeta: Path, activo: str) -> pd.DataFrame:
    ruta = carpeta / f'{activo}.parquet'
    if not ruta.exists():
        raise FileNotFoundError(f'Sin datos de {activo} en {ruta}')
    df = pd.read_parquet(ruta)
    df['DateTime'] = pd.to_datetime(df['DateTime'])
    return df.sort_values('DateTime').reset_index(drop=True)


def _huella(df: pd.DataFrame) -> str:
    """Hash del contenido (todas las columnas), no del archivo: dos exportaciones con las mismas filas dan lo mismo."""
    return hashlib.sha256(pd.util.hash_pandas_object(df, index=False).to_numpy().tobytes()).hexdigest()[:16]


def _resumen_tabla(df: pd.DataFrame, reservado_desde: pd.Timestamp) -> dict:
    return {
        'filas': len(df),
        'desde': str(df['DateTime'].iloc[0]),
        'hasta': str(df['DateTime'].iloc[-1]),
        'aprendizaje': _huella(df[df['DateTime'] < reservado_desde]),
        'total': _huella(df),
    }


def huella_datos(activo: str, carpeta_h1: Path = gc.CARPETA_DATA, carpeta_m1: Path = gc.CARPETA_DATA_MINUTO) -> dict:
    """Datos de H1 y M1 que tomaría una corrida hoy, listos para guardar con ella."""
    ficha = ficha_de(activo)
    reservado = pd.Timestamp(ficha.reservado_desde)
    h1 = _leer(carpeta_h1, activo)
    m1 = _leer(carpeta_m1, activo)
    return {'activo': activo, 'corte': str(h1['DateTime'].iloc[-1]), 'reservado_desde': ficha.reservado_desde,
            'h1': _resumen_tabla(h1, reservado), 'm1': _resumen_tabla(m1, reservado)}


# ─── Revisión ────────────────────────────────────────────────────────────────

def _rangos(horas: pd.DatetimeIndex) -> list:
    """Horas consecutivas agrupadas: [(primera, última, cantidad)], de mayor a menor cantidad."""
    if len(horas) == 0:
        return []
    grupo = (pd.Series(horas).diff() != pd.Timedelta('1h')).cumsum().to_numpy()
    tabla = pd.Series(horas).groupby(grupo).agg(['first', 'last', 'count'])
    return sorted(((r['first'], r['last'], int(r['count'])) for _, r in tabla.iterrows()), key=lambda r: -r[2])


def revisar(activo: str, carpeta_h1: Path = gc.CARPETA_DATA, carpeta_m1: Path = gc.CARPETA_DATA_MINUTO) -> dict:
    """Corte, tramo reservado y avisos de los datos de `activo`. Un aviso no detiene nada: lo lee quien corre."""
    ficha = ficha_de(activo)
    reservado = pd.Timestamp(ficha.reservado_desde)
    inicio = pd.Timestamp(ficha.inicio)
    h1 = _leer(carpeta_h1, activo)
    m1 = _leer(carpeta_m1, activo)
    h1 = h1[h1['DateTime'] >= inicio].reset_index(drop=True)
    m1 = m1[m1['DateTime'] >= inicio].reset_index(drop=True)

    corte = h1['DateTime'].iloc[-1]
    velas = h1['DateTime']
    avisos = []

    duplicados = {'h1': int(velas.duplicated().sum()), 'm1': int(m1['DateTime'].duplicated().sum())}
    for nombre, n in duplicados.items():
        if n:
            avisos.append(f'{n} velas duplicadas en {nombre.upper()}')

    horas = pd.DatetimeIndex(velas.drop_duplicates())
    if ficha.opera == '24/7':
        faltan = pd.date_range(horas[0], horas[-1], freq='h').difference(horas)
        rangos = _rangos(faltan)
        if len(faltan):
            avisos.append(f'{len(faltan)} horas sin vela H1 en {len(rangos)} tramos (el mayor: {rangos[0][2]} horas desde {rangos[0][0]})')
    else:
        faltan, rangos = pd.DatetimeIndex([]), []

    cuenta_m1 = m1['DateTime'].dt.floor('h').value_counts()
    sin_minutos = horas.difference(pd.DatetimeIndex(cuenta_m1.index))
    if len(sin_minutos):
        avisos.append(f'{len(sin_minutos)} velas H1 sin ningún minuto (el motor las simula solo con la vela)')
    incompletas = int((cuenta_m1 < 60).sum())

    aprendizaje = velas[velas < reservado]
    return {
        'activo': activo, 'corte': corte, 'inicio': inicio, 'reservado_desde': reservado,
        'velas_aprendizaje': len(aprendizaje), 'velas_reservado': int((velas >= reservado).sum()),
        'ultima_aprendizaje': aprendizaje.iloc[-1] if len(aprendizaje) else None,
        'duplicados': duplicados, 'horas_sin_vela': len(faltan), 'tramos_sin_vela': rangos,
        'h1_sin_minutos': len(sin_minutos), 'horas_m1_incompletas': incompletas,
        'revisa_vacios': ficha.opera == '24/7', 'avisos': avisos,
    }


def imprimir_revision(r: dict) -> None:
    print(f'{r["activo"]}: datos desde {r["inicio"]:%Y-%m-%d}, corte en la última vela H1 ({r["corte"]})')
    print(f'  aprendizaje: {r["velas_aprendizaje"]} velas, hasta {r["ultima_aprendizaje"]}')
    print(f'  reservado desde {r["reservado_desde"]:%Y-%m-%d}: {r["velas_reservado"]} velas')
    print(f'  horas con minutos incompletos (informativo): {r["horas_m1_incompletas"]}')
    if not r['revisa_vacios']:
        print('  vacíos de H1: no se revisan (el activo opera por sesión)')
    for a, b, n in r['tramos_sin_vela'][:5]:
        print(f'    sin vela H1: {n} horas, {a} a {b}')
    print('Avisos:' if r['avisos'] else 'Sin avisos.')
    for aviso in r['avisos']:
        print(f'  - {aviso}')


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description='Fichas y datos de X5 v5')
    sub = parser.add_subparsers(dest='orden', required=True)
    sub.add_parser('revisar', help='corte, tramo reservado y avisos de los datos').add_argument('activo')
    args = parser.parse_args(argv)
    try:
        imprimir_revision(revisar(args.activo))
    except (KeyError, FileNotFoundError) as e:
        print(f'Error: {e.args[0]}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
