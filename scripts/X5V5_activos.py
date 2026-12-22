"""
X5V5_activos.py

Ficha por activo del loop de X5 v5 (`[X5V5-A1]`) y revisión de sus datos.

La ficha tiene solo lo propio del loop. Lo del bróker (lote, unidades, apalancamiento, pérdida máxima) se lee de
`config.py` con `construir_params`, como en el resto del proyecto. BTCUSD está en `FICHAS`; los demás se dan de alta con `alta` (más abajo).

El corte no está en la ficha: es la última vela H1 que haya en `Data/`. Cada corrida toma los datos que existan en ese
momento; si se actualizan, la siguiente toma los nuevos. `huella_datos` identifica los datos de una corrida y se guarda
con ella. Lleva dos huellas por archivo:
  - `aprendizaje`: solo las velas anteriores a `reservado_desde`. Si no cambia, las hipótesis siguen siendo comparables
    (el valor al último día de aprendizaje no se mueve al llegar datos nuevos).
  - `total`: todas las velas. Cambia cada vez que llegan datos, aunque sea solo en el tramo reservado.

Un activo nuevo no se agrega a `FICHAS`: `alta` guarda su ficha en `X5/v5/fichas/{ACTIVO}.json` (`[X5V5-F1]`), con los
rangos escalados desde BTCUSD y de dónde salió cada número, y deja listos su `H000.py` y su memoria. La ficha queda
como propuesta hasta que Mauricio la revise.

Uso:
    caffeinate -i python scripts/X5V5_activos.py revisar BTCUSD
    python scripts/X5V5_activos.py alta ETHUSD
"""

import argparse
import hashlib
import json
import sys
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

import numpy as np
import pandas as pd

import config as gc
from X5V5_sesion import SESION_USA, en_sesion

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
    # Solo en las fichas de `alta` (`[X5V5-F1]`): rangos que pisan a los de `X5_sampleo_config` (`A_RANGO`,
    # `PERDIDA_MAX_RANGO`), de dónde salió cada número y si Mauricio ya la revisó.
    rangos: dict = field(default_factory=dict, compare=False)
    notas: dict = field(default_factory=dict, compare=False)
    propuesta: bool = False
    # Solo en activos por sesión (`opera == 'sesion'`, `[X5V5-F2]`): zona, apertura y cierre de la sesión regular
    # (`X5V5_sesion.SESION_USA`). El reloj `Δ` solo regenera niveles en la vela de apertura de cada día.
    sesion: dict | None = field(default=None, compare=False)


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


def _de_json(d: dict) -> Ficha:
    d = dict(d)
    d['promedios_criterio'] = tuple(d.get('promedios_criterio', ()))
    d['rangos'] = {k: tuple(v) for k, v in d.get('rangos', {}).items()}
    return Ficha(**d)


def ruta_ficha(activo: str) -> Path:
    return Path(gc.CARPETA_X5_V5_FICHAS) / f'{activo}.json'


def fichas_conocidas() -> list:
    return sorted(set(FICHAS) | {p.stem for p in Path(gc.CARPETA_X5_V5_FICHAS).glob('*.json')})


def ficha_de(activo: str) -> Ficha:
    """La ficha del activo: las de `FICHAS` (BTCUSD) o la que `alta` guardó en `X5/v5/fichas/`."""
    if activo in FICHAS:
        return FICHAS[activo]
    ruta = ruta_ficha(activo)
    if ruta.exists():
        return _de_json(json.loads(ruta.read_text(encoding='utf-8')))
    raise KeyError(f'{activo} no tiene ficha (fichas: {", ".join(fichas_conocidas())}); se crea con `X5V5_activos.py alta {activo}`')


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

    if ficha.opera == 'sesion' and ficha.sesion is not None:
        fuera = horas[~en_sesion(horas, ficha.sesion)]
        if len(fuera):
            avisos.append(f'{len(fuera)} velas H1 fuera de la sesión regular (desde {fuera[0]:%Y-%m-%d}): el reloj `Δ` no actualiza en ellas '
                          f'y el motor no coloca ni llena OE ahí (los stops sí cierran), como el bróker (`[X5V5-F2]`)')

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
        'revisa_vacios': ficha.opera == '24/7', 'avisos': avisos, 'propuesta': ficha.propuesta,
    }


def imprimir_revision(r: dict) -> None:
    print(f'{r["activo"]}: datos desde {r["inicio"]:%Y-%m-%d}, corte en la última vela H1 ({r["corte"]})')
    print(f'  aprendizaje: {r["velas_aprendizaje"]} velas, hasta {r["ultima_aprendizaje"]}')
    print(f'  reservado desde {r["reservado_desde"]:%Y-%m-%d}: {r["velas_reservado"]} velas')
    print(f'  horas con minutos incompletos (informativo): {r["horas_m1_incompletas"]}')
    if r['propuesta']:
        print(f'  ficha propuesta, pendiente de revisión de Mauricio ({ruta_ficha(r["activo"])})')
    if not r['revisa_vacios']:
        print('  vacíos de H1: no se revisan (el activo opera por sesión)')
    for a, b, n in r['tramos_sin_vela'][:5]:
        print(f'    sin vela H1: {n} horas, {a} a {b}')
    print('Avisos:' if r['avisos'] else 'Sin avisos.')
    for aviso in r['avisos']:
        print(f'  - {aviso}')


# ─── Alta de un activo (`[X5V5-F1]`) ─────────────────────────────────────────

BASE = 'BTCUSD'   # el activo de referencia: las propuestas escalan desde su ficha y sus rangos
UMBRAL_FINDE = 0.15   # parte de las velas H1 en sábado o domingo desde la que se toma al activo como 24/7

_PLANTILLA_H0 = '''HIPOTESIS = {
    'id': 'H000',
    'activo': '@ACTIVO@',
    'compara_con': None,
    'cambio': 'Referencia: grilla equidistante de @N@ niveles entre el mínimo y el máximo vistos, regenerada cada 24 horas, '
              'con los parámetros de la demo fijos en el tiempo.',
    'mecanismo': 'Con los niveles repartidos parejo el precio siempre pasa cerca de alguno. Sin ningún ajuste en el tiempo, '
                 'se mide lo que rinde la receta de la demo tal cual.',
    'comprobacion': 'Valor final y peor caída de la cuenta, y en qué años gana y en cuáles pierde. Es la base contra la '
                    'que se comparan H001 en adelante.',
    'nivel_riesgo': @NIVEL@,
    'reglas': {
        'n': {'regla': 'Siempre @N@ niveles', 'inicial': @N@, 'rango': (@N@, @N@)},
        'a': {'regla': 'Siempre @A_ES@ USD', 'inicial': @A@, 'rango': (@A@, @A@)},
        'factor_b': {'regla': 'Siempre @B_ES@', 'inicial': @B@, 'rango': (@B@, @B@)},
        'perdida_max': {'regla': 'Siempre @PM_ES@ USD', 'inicial': @PM@, 'rango': (@PM@, @PM@)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Grilla equidistante entre el mínimo y el máximo vistos', 'azar': False, 'semilla': None},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(HIPOTESIS['reglas']['n']['inicial'], e.minimo, e.maximo, oa=e.niveles_oa).niveles)
'''


def _es(x: float) -> str:
    return f'{x:g}'.replace('.', ',')


def h0_texto(activo: str, ficha: Ficha) -> str:
    """H000 del activo: la receta de la demo de `config.py` (N, A, B, pérdida máxima) con la grilla de BTCUSD y Δ de 24 h."""
    n, a, b, pm = gc.n_sizes_ejecucion[activo], float(gc.A[activo]), gc.B[activo] / gc.A[activo], float(gc.PERDIDA_MAX[activo])
    cambios = {'@ACTIVO@': activo, '@N@': str(n), '@NIVEL@': str(ficha.nivel_riesgo), '@A@': repr(a), '@A_ES@': _es(a),
               '@B@': repr(b), '@B_ES@': _es(b), '@PM@': repr(pm), '@PM_ES@': _es(pm)}
    texto = _PLANTILLA_H0
    for clave, valor in cambios.items():
        texto = texto.replace(clave, valor)
    return texto


def periodo(activo: str, carpeta_h1: Path = gc.CARPETA_DATA) -> tuple:
    """(inicio, reservado_desde) del activo: el loop aprende con el primer 90 % de sus datos y reserva el 10 % final.
    Cada activo es independiente: el corte sale solo de sus velas, el 10 % de los días entre su primera y su última
    vela (redondeado, con mínimo de un día) contado desde el final. Es una fecha fija: se mide al dar de alta el activo
    y no se mueve si llegan datos nuevos. (La ficha de BTCUSD, dada de alta antes, ya la trae escrita.)"""
    velas = _leer(carpeta_h1, activo)['DateTime']
    primera, ultima = velas.min().normalize(), velas.max().normalize()
    dias = (ultima - primera).days + 1
    reservados = max(1, round(dias / 10))
    return str(primera.date()), str((ultima - pd.Timedelta(days=reservados - 1)).date())


def _exige_config(activo: str) -> None:
    if activo not in gc.MIN_LOTAJES or activo not in gc.UNITS:
        raise KeyError(f'{activo} no está en config.py (MIN_LOTAJES, UNITS): primero hay que darlo de alta en la demo')


def _medidas(activo: str, base: Ficha, carpeta_h1: Path, carpeta_m1: Path) -> dict:
    """Valor del lote mínimo (mediana), desvío del retorno por hora y rango mediano por minuto, solo en el aprendizaje."""
    _exige_config(activo)
    inicio, reservado = pd.Timestamp(base.inicio), pd.Timestamp(base.reservado_desde)
    h1, m1 = _leer(carpeta_h1, activo), _leer(carpeta_m1, activo)
    h1 = h1[(h1['DateTime'] >= inicio) & (h1['DateTime'] < reservado)]
    m1 = m1[(m1['DateTime'] >= inicio) & (m1['DateTime'] < reservado)]
    return {'lote': float((h1['Close'] * gc.MIN_LOTAJES[activo] * gc.UNITS[activo]).median()),
            'vol': float(np.log(h1['Close']).diff().std()),
            'rango': float(((m1['High'] - m1['Low']) / m1['Close']).median()),
            'finde': float((h1['DateTime'].dt.dayofweek >= 5).mean())}


def _redondeo(x: float, paso: float) -> float:
    return round(round(x / paso) * paso, 4)


def proponer(activo: str, carpeta_h1: Path = gc.CARPETA_DATA, carpeta_m1: Path = gc.CARPETA_DATA_MINUTO) -> Ficha:
    """Ficha propuesta para `activo`: lo del bróker sale de `config.py`, el corte y el tramo reservado salen de sus propios
    datos (`periodo`) y lo demás es una primera propuesta que escala desde BTCUSD. Cada número lleva en `notas` de dónde
    salió, para que Mauricio la revise después."""
    import X5_sampleo_config as muestreo
    base = FICHAS[BASE]
    base_a, base_pm = muestreo.de_activo(BASE)['A_RANGO'], muestreo.de_activo(BASE)['PERDIDA_MAX_RANGO']
    _exige_config(activo)
    inicio, reservado_desde = periodo(activo, carpeta_h1)
    mide, mide_base = _medidas(activo, replace(base, inicio=inicio, reservado_desde=reservado_desde), carpeta_h1, carpeta_m1), \
        _medidas(BASE, base, carpeta_h1, carpeta_m1)
    notas = {}
    notas['periodo'] = (f'El primer 90 % de sus propios datos: aprende desde {inicio} hasta el {pd.Timestamp(reservado_desde) - pd.Timedelta(days=1):%Y-%m-%d} '
                        f'y reserva el 10 % final, desde el {reservado_desde}. Fecha fija aunque lleguen datos nuevos.')
    if activo in muestreo.POR_ACTIVO:
        a_rango = tuple(muestreo.POR_ACTIVO[activo]['A_RANGO'])
        pm_rango = tuple(muestreo.POR_ACTIVO[activo]['PERDIDA_MAX_RANGO'])
        notas['rangos'] = 'Los de `X5_sampleo_config.POR_ACTIVO` (`[X5V4-F4a]`), escalados desde BTCUSD por valor del lote y volatilidad.'
    else:
        lote, vol, rango = (mide[k] / mide_base[k] for k in ('lote', 'vol', 'rango'))
        a_rango = (_redondeo(base_a[0] * lote * rango, 0.05), _redondeo(base_a[1] * lote * rango, 0.5))
        pm_rango = (_redondeo(base_pm[0] * lote * vol, 5), _redondeo(base_pm[1] * lote * vol, 5))
        notas['rangos'] = (f'Escalados desde BTCUSD: A × valor del lote ({lote:.2f}) × rango por minuto ({rango:.2f}); '
                           f'pérdida máxima × valor del lote × volatilidad por hora ({vol:.2f}). Medido en el aprendizaje.')
        if mide['finde'] <= UMBRAL_FINDE:
            notas['rangos'] += ' La volatilidad por hora de un activo por sesión incluye los saltos de la apertura: revisar a mano.'
    escala_a = a_rango[1] / base_a[1]

    # H000 es la receta de la demo: si el valor de la demo cae fuera del rango propuesto, el rango lo incluye.
    a_demo, pm_demo = float(gc.A[activo]), float(gc.PERDIDA_MAX[activo])
    ampliado = []
    if not a_rango[0] <= a_demo <= a_rango[1]:
        a_rango, ampliado = (min(a_rango[0], a_demo), max(a_rango[1], a_demo)), ampliado + [f'A (demo {a_demo:g})']
    if not pm_rango[0] <= pm_demo <= pm_rango[1]:
        pm_rango, ampliado = (min(pm_rango[0], pm_demo), max(pm_rango[1], pm_demo)), ampliado + [f'pérdida máxima (demo {pm_demo:g})']
    if ampliado:
        notas['rangos'] += f' Se amplió para que quepa la receta de la demo de H000: {", ".join(ampliado)}.'

    opera = '24/7' if mide['finde'] > UMBRAL_FINDE else 'sesion'
    sesion = None if opera == '24/7' else dict(SESION_USA)
    if sesion is not None:
        notas['sesion'] = ('Horario regular de Nueva York (9:30 a 16:00), el de `market_status.py`, con las velas H1 en UTC. El reloj `Δ` '
                           'solo regenera niveles en la vela de apertura de cada día; el pre-market y la noche no cuentan. Ver `X5V5_sesion.py`.')
    ruta_ticks = Path(gc.CARPETA_DATA_TICKS) / f'{activo}.parquet'
    ticks_desde = str(pd.read_parquet(ruta_ticks, columns=['DateTime'])['DateTime'].min().date()) if ruta_ticks.exists() else ''
    notas['ticks_desde'] = ('Primer día con ticks.' if ticks_desde else 'Sin ticks en `Data_ticks/`: el motor no se controló contra ticks en este activo. '
                             'Cuando lleguen, poner en esta ficha la fecha del primer tick.')
    poner_fecha = '' if ticks_desde else ', después de poner en la ficha la fecha del primer tick'
    notas['a_minimo'] = (f'{base.a_minimo:g} de BTCUSD (medido contra ticks) × {escala_a:.2f}, la escala de `A`. No se midió contra ticks: '
                         f'con ticks de este activo hay que repetir `X5V5_ticks.py medir`{poner_fecha}.')
    notas['spread_compra_usd'] = f'{base.spread_compra_usd:g} de BTCUSD (demo) × {escala_a:.2f}. Estimación: solo cuenta en el costo de spread.'
    notas['nivel_riesgo'] = 'El de este activo en la demo (`NIVEL_RIESGO_ACTIVO` de `config.py`).'
    notas['pesos'] = ('Provisorios: los de BTCUSD. Los de este activo se fijan con el promedio de sus propias hipótesis, como se hizo '
                      'en BTCUSD (`[X5V5-D5]`), y eso es otra versión del criterio.')
    return Ficha(
        activo=activo, inicio=inicio, reservado_desde=reservado_desde, ticks_desde=ticks_desde,
        a_minimo=round(base.a_minimo * escala_a, 2), opera=opera,
        spread_compra_usd=round(base.spread_compra_usd * escala_a, 2), umbral_aviso_usd=base.umbral_aviso_usd,
        nivel_riesgo=gc.NIVEL_RIESGO_ACTIVO.get(activo, gc.NIVEL_RIESGO),
        peso_valor=base.peso_valor, peso_caida=base.peso_caida, peso_error=base.peso_error,
        promedios_criterio=base.promedios_criterio,
        origen_pesos=f'Provisorio: los pesos de {BASE}. {base.origen_pesos}',
        resumen_cada=base.resumen_cada, tol_confiabilidad=base.tol_confiabilidad,
        rangos={'A_RANGO': a_rango, 'PERDIDA_MAX_RANGO': pm_rango}, notas=notas, propuesta=True, sesion=sesion)


def alta(activo: str, carpeta_h1: Path = gc.CARPETA_DATA, carpeta_m1: Path = gc.CARPETA_DATA_MINUTO,
         destino: Path = gc.CARPETA_X5_V5, carpeta_hipotesis: Path = gc.CARPETA_X5_V5_HIPOTESIS) -> dict:
    """Deja `activo` listo para el loop: su ficha en `gc.CARPETA_X5_V5_FICHAS`, su `H000.py` y su memoria. No toca a ningún
    otro activo. Si algo falla antes de abrir la memoria, no queda ni la ficha ni H000 ni las carpetas que esta llamada
    creó (la memoria se abre al final y queda fuera de ese deshacer). El deshacer es de mejor esfuerzo: si un borrado
    falla (sin permiso, carpeta no vacía) se deja y el error que sale es el original. La ficha va siempre a `gc.CARPETA_X5_V5_FICHAS`
    (así la leen `ficha_de`, `limites_de` y el panel): quien pruebe `alta` con otras carpetas debe redirigir también esa.
    No corre nada: lo siguiente es `X5V5_iteracion.py --activo {activo}`."""
    import X5V5_hipotesis as hip
    import X5V5_memoria as memoria
    if activo in FICHAS or ruta_ficha(activo).exists():
        raise FileExistsError(f'{activo} ya tiene ficha ({ruta_ficha(activo) if activo not in FICHAS else "X5V5_activos.FICHAS"}); no se pisa')
    ruta_h0 = hip.ruta_de(activo, 'H000', carpeta_hipotesis)
    if ruta_h0.exists():
        raise FileExistsError(f'{ruta_h0} ya existe; no se pisa')
    ficha = proponer(activo, carpeta_h1, carpeta_m1)
    ruta = ruta_ficha(activo)
    nuevas = []   # carpetas que creó esta llamada (solo la última de cada ruta): son las únicas que se borran al deshacer
    try:
        for carpeta in (ruta.parent, ruta_h0.parent):
            if not carpeta.exists():
                nuevas.append(carpeta)
            carpeta.mkdir(parents=True, exist_ok=True)
        ruta.write_text(json.dumps(asdict(ficha), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        ruta_h0.write_text(h0_texto(activo, ficha), encoding='utf-8')
        problemas = hip.revisar(activo, 'H000', carpeta_hipotesis)
        if problemas:
            raise hip.HipotesisInvalida([f'H000 de {activo} no pasa la revisión'] + problemas)
        revision = revisar(activo, carpeta_h1, carpeta_m1)
    except BaseException:
        for deshacer in (ruta.unlink, ruta_h0.unlink, *(c.rmdir for c in nuevas)):
            try:
                deshacer()
            except OSError:   # sin permiso, o la carpeta no está vacía: se deja; el error que importa es el original
                pass
        raise
    memoria.abrir(activo, destino)
    return {'ficha': ficha, 'ruta_ficha': ruta, 'h0': ruta_h0, 'memoria': memoria.ruta_de(activo, destino), 'revision': revision}


def imprimir_alta(r: dict) -> None:
    f = r['ficha']
    print(f'{f.activo}: dado de alta. Ficha propuesta (se revisa después de la corrida; cada número lleva su origen):')
    print(f'  opera {f.opera}, nivel de riesgo {f.nivel_riesgo}, a_minimo {f.a_minimo:g}, spread de compra {f.spread_compra_usd:g} USD, '
          f'aviso desde {f.umbral_aviso_usd:g} USD')
    print(f'  rangos: A {f.rangos["A_RANGO"]}, pérdida máxima {f.rangos["PERDIDA_MAX_RANGO"]}')
    for clave, nota in f.notas.items():
        print(f'  - {clave}: {nota}')
    imprimir_revision(r['revision'])
    print(f'Ficha: {r["ruta_ficha"]}\nH000: {r["h0"]}\nMemoria: {r["memoria"]}')
    print(f'Sigue: caffeinate -i python scripts/X5V5_iteracion.py --activo {f.activo}')


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description='Fichas y datos de X5 v5')
    sub = parser.add_subparsers(dest='orden', required=True)
    sub.add_parser('revisar', help='corte, tramo reservado y avisos de los datos').add_argument('activo')
    sub.add_parser('alta', help='ficha propuesta, H000 y memoria de un activo nuevo (no corre nada)').add_argument('activo')
    args = parser.parse_args(argv)
    try:
        if args.orden == 'alta':
            imprimir_alta(alta(args.activo))
        else:
            imprimir_revision(revisar(args.activo))
    except (KeyError, FileNotFoundError, FileExistsError, ValueError) as e:
        print(f'Error: {e.args[0]}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
