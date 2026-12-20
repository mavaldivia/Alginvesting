"""
X5V5_correr.py

Corre una hipótesis de X5 v5 sobre todo el periodo y guarda lo necesario para reconstruirla (`[X5V5-B2]`).

    caffeinate -i python scripts/X5V5_correr.py --activo BTCUSD --hipotesis H000

Qué hace: carga la hipótesis y la sella (`X5V5_hipotesis`), parte con una cuenta de 3.000 USD y los valores `inicial` que
declara, y corre su política (con la guardia de límites) en el motor (`X5V5_motor`, con el `Reloj` de su `delta_h`) sobre
todas las velas H1 desde el inicio de la ficha hasta la última que haya. La cuenta sigue de corrido hasta el final: el
tramo reservado no la reinicia. El tope de OA sale del `nivel_riesgo` de la hipótesis, no de `config.py`.

Qué se guarda, en `resources/x5/v5/{ACTIVO}/{H}/` (fuera de git):
  - `corrida.json`: todo lo que identifica la corrida: hipótesis declarada y su huella, parámetros de partida, semillas,
    versión del código, huella de los datos, y la huella de cada archivo de la carpeta.
  - `curva.parquet`: una fila por vela H1: valor de la cuenta, saldo, resultado flotante, caída desde el máximo (con los
    3.000 iniciales dentro), OA y OE, precio de cierre, exposición (OA × precio de cierre × unidades) y los `a`,
    `factor_b` y `perdida_max` vigentes.
  - `actualizaciones.parquet`: una fila por actualización de niveles: hora prevista y efectiva, `delta_h`, si cambió algo,
    los niveles puestos y cuántos quedaron en O0, OE y OA, y por qué cada O0 no es OE.
  - `eventos.parquet`: las compras (OE → OA) y los cierres (OA → OC, con su motivo y ganancia); `operacion` une la compra
    con su cierre. Lo que el simulador no anota (poner y sacar OE) no está.
  - `reservado/`: las mismas tres tablas con lo que cae desde `reservado_desde` de la ficha, más `estado.json` con el
    resultado final de toda la cuenta. Lo que formula hipótesis no abre esa carpeta. Esta orden tampoco imprime nada de él.
  - `ejecucion.json`: hora, duración y versiones. Es lo único que cambia entre dos corridas iguales.

Una corrida se arma en `.{H}.corriendo/` y se renombra a `{H}/` recién cuando está completa, así que una corrida cortada
a la mitad no queda como buena. Una corrida que ya existe no se repite (los datos pueden haber cambiado: la siguiente
hipótesis toma los nuevos). Un error técnico no deja carpeta de corrida: queda en `{ACTIVO}/errores/{H}_{fecha}.json`,
aparte de los malos resultados, que son corridas completas.
"""

import argparse
import hashlib
import json
import platform
import shutil
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

import config as gc
import X4_v4_recolector as r
import X5V4_recolectar as recolector
import X5V5_activos as activos
import X5V5_estado as estado
import X5V5_hipotesis as hip
import X5V5_motor as motor

CURVA = ['ts', 'saldo', 'valor', 'flotante', 'caida', 'n_oa', 'n_oe', 'precio', 'exposicion_usd', 'a', 'factor_b',
         'perdida_max']
MOTIVOS_O0 = ('tope_oa', 'pausa_x1', 'sobre_el_precio', 'distancia_menor_a_A', 'otro')
TABLAS = {'curva': 'ts', 'actualizaciones': 'ts_efectiva', 'eventos': 'ts'}  # tabla -> columna con la que se parte


def tope_de(nivel_riesgo: int) -> float:
    """La misma recta de `config.py` (`TOPE_OA_FRACCION`): nivel 0 -> 0,5 y nivel 100 -> 4,0."""
    return 0.5 + 3.5 * nivel_riesgo / 100


class Grabador(motor.Motor):
    """El `Motor` más lo que la corrida guarda y el simulador no lleva: la exposición de cada hora y los niveles que se
    pusieron en cada cambio."""

    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self.horas: list = []
        self.niveles_puestos: dict = {}

    def _aplicar(self, ajuste, ts, apertura: float):
        antes = self.soportes
        super()._aplicar(ajuste, ts, apertura)
        if self.soportes != antes:
            self.niveles_puestos[ts] = tuple(self.soportes)

    def _cerrar_hora(self, ts, maximo: float, minimo: float, cierre: float):
        super()._cerrar_hora(ts, maximo, minimo, cierre)  # si la cuenta se quemó, ya cerró las OA y reescribió la curva
        _, saldo, valor, n_oa, n_oe = self.curva[-1]
        self.horas.append((ts, saldo, valor, valor - saldo, 1 - valor / self._valor_maximo, n_oa, n_oe, cierre,
                           n_oa * cierre * self.L, self.p.a, self.factor_b, self.p.perdida_max))


# ─── Tablas ──────────────────────────────────────────────────────────────────────────────────────

def tabla_curva(horas: list) -> pd.DataFrame:
    df = pd.DataFrame(horas, columns=CURVA)
    df['ts'] = pd.to_datetime(df['ts'])
    return df.astype({'n_oa': 'int64', 'n_oe': 'int64'})


def tabla_actualizaciones(sim: Grabador) -> pd.DataFrame:
    registro = {x['ts']: x for x in sim.registro_niveles}
    filas = []
    for a in sim.actualizaciones:
        ts = a['ts_efectiva']
        reg = registro[ts] if a['cambio'] else None
        filas.append({
            'ts_prevista': a['ts_prevista'], 'ts_efectiva': ts, 'delta_h': float(a['delta_h']), 'cambio': a['cambio'],
            'n_niveles': a['niveles'], 'niveles': list(sim.niveles_puestos[ts]) if reg else None,
            'o0': reg['o0'] if reg else None, 'oe': reg['oe'] if reg else None, 'oa': reg['oa'] if reg else None,
            **{k: reg['motivos_o0'].get(k, 0) if reg else None for k in MOTIVOS_O0}})
    columnas = ['ts_prevista', 'ts_efectiva', 'delta_h', 'cambio', 'n_niveles', 'niveles', 'o0', 'oe', 'oa', *MOTIVOS_O0]
    df = pd.DataFrame(filas, columns=columnas)
    for c in ('ts_prevista', 'ts_efectiva'):
        df[c] = pd.to_datetime(df[c])
    enteros = ['n_niveles', 'o0', 'oe', 'oa', *MOTIVOS_O0]
    return df.astype({**{c: 'Int64' for c in enteros}, 'cambio': 'bool', 'delta_h': 'float64'})


def tabla_eventos(operaciones: pd.DataFrame, L: float) -> pd.DataFrame:
    """Una fila por compra y una por cierre, ordenadas por hora (a igual hora, primero las compras). `operacion` es la
    fila de `operaciones` del simulador: une cada compra con su cierre."""
    op = operaciones.reset_index(drop=True).rename_axis('operacion').reset_index()
    cerradas = op[op['ts_cierre'].notna()]
    compras = pd.DataFrame({'ts': op['ts_apertura'], 'evento': 'compra', 'operacion': op['operacion'],
                            'soporte': op['soporte'], 'precio': op['precio_apertura'], 'motivo': None,
                            'ganancia_usd': float('nan'), 'en_salto_multiple': op['en_salto_multiple']})
    cierres = pd.DataFrame({'ts': cerradas['ts_cierre'], 'evento': 'cierre', 'operacion': cerradas['operacion'],
                            'soporte': cerradas['soporte'], 'precio': cerradas['precio_cierre'],
                            'motivo': cerradas['motivo'],
                            'ganancia_usd': (cerradas['precio_cierre'] - cerradas['precio_apertura']) * L,
                            'en_salto_multiple': cerradas['en_salto_multiple']})
    df = pd.concat([compras, cierres], ignore_index=True)
    df['ts'] = pd.to_datetime(df['ts'])
    df = df.astype({'operacion': 'int64', 'soporte': 'float64', 'precio': 'float64', 'ganancia_usd': 'float64',
                    'en_salto_multiple': 'bool'})
    return df.sort_values('ts', kind='stable', ignore_index=True)


def partir(tabla: pd.DataFrame, columna: str, corte: pd.Timestamp) -> tuple:
    """(lo anterior a `corte`, el resto), por la hora de `columna`."""
    antes = (tabla[columna] < corte).to_numpy()
    return tabla[antes].reset_index(drop=True), tabla[~antes].reset_index(drop=True)


# ─── Corrida ─────────────────────────────────────────────────────────────────────────────────────

def _json(obj) -> str:
    return json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True, default=str) + '\n'


def _huella_archivo(ruta: Path) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest()[:16]


def _cargar(activo: str, inicio: str) -> tuple:
    velas, minutos = r.cargar_datos(activo, inicio)
    return velas, minutos, estado.tabla_estado(activo)


def _anotar_error(carpeta_activo: Path, id_: str, e: Exception, ts_simulado, version: str) -> Path:
    carpeta = carpeta_activo / 'errores'
    carpeta.mkdir(parents=True, exist_ok=True)
    ahora = datetime.now(timezone.utc)
    ruta = carpeta / f'{id_}_{ahora:%Y%m%dT%H%M%S}.json'
    ruta.write_text(_json({'hipotesis': id_, 'fecha': ahora.isoformat(timespec='seconds'), 'tipo': type(e).__name__,
                           'mensaje': str(e), 'ts_simulado': ts_simulado, 'version_codigo': version,
                           'traza': traceback.format_exception(e)}), encoding='utf-8')
    return ruta


def correr(activo: str, id_: str, destino: Path = gc.CARPETA_X5_V5, carpeta_hipotesis: Path = gc.CARPETA_X5_V5_HIPOTESIS,
           datos: tuple | None = None, huella: dict | None = None, version: str | None = None) -> Path:
    """Corre la hipótesis y devuelve la carpeta de la corrida. `datos` = (velas H1, `Minutos`, tabla `S_t`); `huella`
    y `version` se calculan si no se pasan (se pasan solo en las pruebas)."""
    ficha = activos.ficha_de(activo)
    hip.sellar(activo, id_, carpeta_hipotesis)
    cargada = hip.cargar(activo, id_, carpeta_hipotesis)

    carpeta_activo = Path(destino) / activo
    final = carpeta_activo / id_
    if (final / 'corrida.json').exists():
        print(f'{activo} {id_}: ya está corrida en {final}; no se repite.', flush=True)
        return final
    tmp = carpeta_activo / f'.{id_}.corriendo'
    if tmp.exists():
        shutil.rmtree(tmp)
    (tmp / 'reservado').mkdir(parents=True)

    version = version or recolector.version_codigo()
    sim = None
    inicio = datetime.now(timezone.utc)
    t0 = time.time()
    try:
        huella = huella if huella is not None else activos.huella_datos(activo)
        velas, minutos, mercado = datos if datos is not None else _cargar(activo, ficha.inicio)

        decl = cargada.declaracion
        reglas = decl['reglas']
        params = r.construir_params(activo, reglas['a']['inicial'], reglas['factor_b']['inicial'],
                                    reglas['perdida_max']['inicial'], tope_de(decl['nivel_riesgo']))
        sim = Grabador([], params, minutos, hip.vigilar(cargada.politica, decl), mercado,
                       motor.Reloj(reglas['delta_h']['inicial']))
        res = sim.correr(velas)

        corte = pd.Timestamp(ficha.reservado_desde)
        tablas = {'curva': tabla_curva(sim.horas), 'actualizaciones': tabla_actualizaciones(sim),
                  'eventos': tabla_eventos(res['operaciones'], sim.L)}
        aprendizaje = {}
        for nombre, columna in TABLAS.items():
            aprendizaje[nombre], reservado = partir(tablas[nombre], columna, corte)
            aprendizaje[nombre].to_parquet(tmp / f'{nombre}.parquet', index=False)
            reservado.to_parquet(tmp / 'reservado' / f'{nombre}.parquet', index=False)

        quemada = res['ts_quemado']
        (tmp / 'reservado' / 'estado.json').write_text(_json({
            'resultado_usd': res['resultado_usd'], 'cerrado_usd': res['cerrado_usd'], 'abierto_usd': res['abierto_usd'],
            'max_oa': res['max_oa'], 'tope_activado': res['tope_activado'], 'ts_quemado': quemada,
            'velas': int((velas.index >= corte).sum())}), encoding='utf-8')

        archivos = {str(p.relative_to(tmp)): _huella_archivo(p) for p in sorted(tmp.rglob('*')) if p.is_file()}
        (tmp / 'corrida.json').write_text(_json({
            'activo': activo, 'hipotesis': id_, 'declaracion': decl, 'huella_hipotesis': cargada.huella,
            'sello': hip.leer_sellos(activo, carpeta_hipotesis)[id_],
            'partida': {'capital': params.capital, 'a': params.a, 'factor_b': reglas['factor_b']['inicial'],
                        'perdida_max': params.perdida_max, 'nivel_riesgo': decl['nivel_riesgo'], 'tope': params.tope,
                        'delta_h': reglas['delta_h']['inicial']},
            'semillas': {'d': reglas['d']['semilla']},
            'version_codigo': version, 'datos': huella, 'reservado_desde': ficha.reservado_desde,
            'velas': {'aprendizaje': int((velas.index < corte).sum()), 'reservado': int((velas.index >= corte).sum()),
                      'simuladas': len(sim.horas), 'con_minutos': res['velas_con_minutos'],
                      'sin_m1': res['velas_sin_m1']},
            'ts_quemado': quemada if quemada is not None and quemada < corte else None,
            'archivos': archivos}), encoding='utf-8')
        (tmp / 'ejecucion.json').write_text(_json({
            'inicio': inicio.isoformat(timespec='seconds'), 'segundos': round(time.time() - t0, 1),
            'python': platform.python_version(), 'pandas': pd.__version__}), encoding='utf-8')
        tmp.rename(final)
    except BaseException as e:
        shutil.rmtree(tmp, ignore_errors=True)
        if isinstance(e, Exception):
            _anotar_error(carpeta_activo, id_, e, sim.horas[-1][0] if sim is not None and sim.horas else None, version)
        raise

    curva = aprendizaje['curva']
    resumen = f'valor {curva["valor"].iloc[-1]:,.2f} al {curva["ts"].iloc[-1]}' if len(curva) else 'sin velas de aprendizaje'
    print(f'{activo} {id_}: lista en {time.time() - t0:.0f} s, {len(sim.horas)} velas; aprendizaje: {resumen}. '
          f'Guardada en {final}', flush=True)
    return final


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Corre una hipótesis de X5 v5 y guarda la corrida.')
    ap.add_argument('--activo', default='BTCUSD')
    ap.add_argument('--hipotesis', required=True, help='por ejemplo H000')
    ap.add_argument('--destino', type=Path, default=gc.CARPETA_X5_V5)
    args = ap.parse_args(argv)
    try:
        correr(args.activo, args.hipotesis, args.destino)
    except KeyError as e:
        print(f'Error: {e.args[0]}', file=sys.stderr)
        return 1
    except hip.HipotesisInvalida as e:
        print(f'{args.activo} {args.hipotesis}: {len(e.problemas)} problemas', file=sys.stderr)
        for p in e.problemas:
            print(f'  - {p}', file=sys.stderr)
        return 1
    except Exception as e:
        print(f'{args.activo} {args.hipotesis}: error técnico ({type(e).__name__}: {e}); queda en '
              f'{Path(args.destino) / args.activo / "errores"}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
