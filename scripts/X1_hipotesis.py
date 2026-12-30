"""
X1_hipotesis.py

Lo que `X1_trading.py --hipotesis` necesita para operar la mejor hipótesis de X5 v5 (`[X5V5-W3]`): qué niveles, `A`,
`B`, pérdida máxima y tope de OA rigen ahora en cada activo. No envía órdenes: eso lo sigue haciendo X1.

La política es la del backtesting y corre dentro del mismo `Motor` (`X5V5_motor`), que aquí no simula nada: solo lleva el
reloj `Δ`, los niveles y los parámetros. Una vez por vela H1, al abrirse, se le arma el estado que habría visto:

  - precio, mínimo y máximo vistos: velas cerradas desde el inicio de la ficha (`Data/` de `X0 --solo-datos` más las
    últimas velas que entrega MT5);
  - `mercado` (X2 y X3): la tabla `S_t` de esas mismas velas;
  - valor, saldo y caída: los de la cuenta real completa; la caída se mide desde el máximo visto desde que partió este
    modo;
  - OA y OE: las que hay en MT5.

Al partir, al reiniciar y cuando cambia la hipótesis, antes de operar se recorre toda la historia con el motor del
backtesting: así los niveles, el reloj `Δ` y la memoria que la política guarde por dentro (última regeneración, fecha de
partida) quedan como en la corrida. Toma de segundos a un par de minutos por activo.

Si no hay archivo exportado, o las velas de MT5 no empalman con las de `Data/`, el activo no pone OE nuevas y sigue
cuidando sus OA con los últimos parámetros conocidos. En `resources/x1/hipotesis/{ACTIVO}.json` quedan los niveles vigentes (para revisarlos) y el máximo de la cuenta.
El archivo exportado se revisa cada minuto: si cambia (`git pull`), la hipótesis nueva entra sola.
"""

import json
import os
import time
import traceback
from pathlib import Path
from typing import NamedTuple

import pandas as pd

import config as gc
import reglas_ordenes as reglas
import X4_v4_recolector as r
import X5V5_activos as activos
import X5V5_correr as corr
import X5V5_estado as estado
import X5V5_exportar as exp
import X5V5_hipotesis as hip
import X5V5_motor as motor
import X5V5_sesion as sesion

VELAS_MT5 = 1000              # las que se piden en cada vela nueva, igual que X0: unas 6 semanas en cripto
REVISAR_EXPORTADO_S = 60
REINTENTO_S = 60              # tras una falla (sin datos, política que se cae) antes de volver a probar
COLUMNAS = ['DateTime', 'Open', 'High', 'Low', 'Close', 'Tick_Volume', 'Spread', 'Real_Volume']


class Vigente(NamedTuple):
    niveles: list            # lista_N para las funciones de órdenes de X1
    n: int                   # máximo de OE antes de podar
    a: float                 # USD a lotaje mínimo, como `config.A`
    b: float
    perdida_max: float
    fraccion_tope: float | None
    puede_poner: bool        # False: sin OE nuevas ni reemplazos (sin datos al día, sin niveles o fuera de sesión)
    cancelar_oe: bool        # el activo no está en este modo: sus OE se cancelan


class _MotorVivo(motor.Motor):
    """El `Motor` sin bróker simulado: las órdenes las pone X1."""

    def _broker_en_la_apertura(self, ts, apertura: float):
        pass

    def _decidir(self, precio: float, precio_cuenta: float):
        pass

    def _anotar_niveles(self, ts, apertura: float):
        pass


class Activo:
    def __init__(self, valor: str, mt5, log=print, carpeta_mejores: Path = None, carpeta_estado: Path = None,
                 carpeta_hipotesis: Path = None, carpeta_datos: Path = None, carpeta_datos_m1: Path = None):
        self.valor, self.mt5, self.log = valor, mt5, log
        self.mejores = Path(carpeta_mejores or gc.CARPETA_X5_V5_MEJORES)
        self.ruta_estado = Path(carpeta_estado or gc.CARPETA_ESTADO_X1_HIP) / f'{valor}.json'
        self.hipotesis = Path(carpeta_hipotesis or gc.CARPETA_X5_V5_HIPOTESIS)
        self.datos = Path(carpeta_datos or gc.CARPETA_DATA)
        self.datos_m1 = Path(carpeta_datos_m1 or gc.CARPETA_DATA_MINUTO)
        self.sim = self.cargada = self.valores = None
        self.exportado = None
        self.ts_procesada = None
        self.valor_maximo = None
        self._proxima_revision = self._proximo_intento = 0.0
        self._avisado = None

    # ─── Hipótesis y estado guardado ──────────────────────────────────────────

    def _leer_estado(self) -> dict:
        if not self.ruta_estado.exists():
            return {}
        return json.loads(self.ruta_estado.read_text(encoding='utf-8'))

    def _guardar_estado(self):
        sim = self.sim
        d = {'hipotesis': self.exportado['hipotesis'], 'huella': self.exportado['huella'],
             'combinacion': self.exportado['combinacion'],
             'ts_procesada': None if self.ts_procesada is None else self.ts_procesada.isoformat(),
             'niveles': sim.soportes, 'a': sim.p.a, 'factor_b': sim.factor_b, 'perdida_max': sim.p.perdida_max,
             'nivel_riesgo': self.exportado['nivel_riesgo'], 'valor_maximo': self.valor_maximo}
        self.ruta_estado.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.ruta_estado.with_suffix('.tmp')
        tmp.write_text(json.dumps(d), encoding='utf-8')
        os.replace(tmp, self.ruta_estado)

    def _revisar_exportado(self):
        """Carga la hipótesis exportada si es la primera vez o si cambió. Una que no carga deja la anterior."""
        if time.time() < self._proxima_revision:
            return
        self._proxima_revision = time.time() + REVISAR_EXPORTADO_S
        try:
            exportado, cargada, valores = exp.cargar(self.valor, self.mejores, self.hipotesis)
        except Exception as e:   # noqa: BLE001 -- un `git pull` a medias no puede botar X1
            self._avisar(f'no se pudo cargar la mejor hipótesis: {e}')
            return
        clave = (exportado['hipotesis'], exportado['huella'], exportado['combinacion'], exportado['nivel_riesgo'])
        if self.exportado and clave == (self.exportado['hipotesis'], self.exportado['huella'],
                                        self.exportado['combinacion'], self.exportado['nivel_riesgo']):
            self.exportado = exportado
            return
        self._armar(exportado, cargada, valores)
        self.log(f'  [{self.valor}] hipótesis {exportado["hipotesis"]} '
                 f'(A={valores.a:g}, factor_B={valores.factor_b:g}, pérdida máxima={valores.perdida_max:g}, '
                 f'Δ={valores.delta_h:g} h, nivel de riesgo {exportado["nivel_riesgo"]})')

    def _armar(self, exportado: dict, cargada: hip.Cargada, valores: hip.Combinacion):
        self.exportado, self.cargada, self.valores = exportado, cargada, valores
        self.sim, self.ts_procesada = None, None   # falta recorrer la historia (`_poner_al_dia`)
        self.valor_maximo = self._leer_estado().get('valor_maximo', self.valor_maximo)

    def _poner_al_dia(self, historia: pd.DataFrame):
        """Recorre la historia con el motor del backtesting y se queda con sus niveles, parámetros, reloj y política (la
        misma, con la memoria que haya juntado)."""
        t0 = time.time()
        velas = historia.set_index('DateTime')
        ruta = self.datos_m1 / f'{self.valor}.parquet'
        minutos = r.Minutos(pd.read_parquet(ruta)) if ruta.exists() else None
        mercado = estado.tabla_estado(self.valor, historia)
        previa, _, _ = corr._armar(self.cargada, self.valores, (velas, minutos, mercado))
        previa.correr(velas)
        sim = _MotorVivo([], previa.p, None, previa.politica, reloj=previa.reloj)
        sim.soportes, sim.factor_b = previa.soportes, previa.factor_b
        self.sim = sim
        self.log(f'  [{self.valor}] historia recorrida en {time.time() - t0:.0f} s: {len(sim.soportes)} niveles')

    def _avisar(self, texto: str):
        if texto != self._avisado:
            self.log(f'  [{self.valor}] {texto}')
            self._avisado = texto

    # ─── Velas ────────────────────────────────────────────────────────────────

    def _rates(self, cuantas: int) -> pd.DataFrame:
        rates = self.mt5.copy_rates_from_pos(self.valor, self.mt5.TIMEFRAME_H1, 0, cuantas)
        if rates is None or len(rates) == 0:
            raise RuntimeError(f'MT5 no entrega velas H1: {self.mt5.last_error()}')
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        df.columns = COLUMNAS
        return df

    def _historia(self, recientes: pd.DataFrame) -> pd.DataFrame:
        """Velas cerradas desde el inicio de la ficha: las de `Data/` más las de MT5 (mandan estas). Si no empalman hay un
        hueco y los datos no están al día."""
        ruta = self.datos / f'{self.valor}.parquet'
        if not ruta.exists():
            raise RuntimeError(f'falta {ruta.name} en {ruta.parent.name}/: correr X0 --solo-datos')
        disco = pd.read_parquet(ruta)
        disco['DateTime'] = pd.to_datetime(disco['DateTime'])
        if disco['DateTime'].max() < recientes['DateTime'].min():
            raise RuntimeError(f'{ruta.name} llega a {disco["DateTime"].max()} y MT5 entrega desde '
                               f'{recientes["DateTime"].min()}: correr X0 --solo-datos')
        todo = (pd.concat([recientes, disco]).drop_duplicates('DateTime').sort_values('DateTime')
                .reset_index(drop=True))
        ts = recientes['DateTime'].iloc[-1]   # la vela que se está formando: todavía no se conoce
        return todo[(todo['DateTime'] >= pd.Timestamp(activos.ficha_de(self.valor).inicio)) & (todo['DateTime'] < ts)]

    # ─── Una vela nueva ───────────────────────────────────────────────────────

    def _procesar(self, ts, lista_oa: list, lista_oe: list):
        recientes = self._rates(VELAS_MT5)
        historia = self._historia(recientes)
        if historia.empty:
            raise RuntimeError('sin velas cerradas')
        if self.sim is None:
            self._poner_al_dia(historia)
        cuenta = self.mt5.account_info()
        if cuenta is None or cuenta.equity <= 0:
            raise RuntimeError('MT5 todavía no entrega el valor de la cuenta')
        self.valor_maximo = max(self.valor_maximo or cuenta.equity, cuenta.equity)

        sim = self.sim
        sim._precio = float(historia['Close'].iloc[-1])
        sim._minimo, sim._maximo = float(historia['Low'].min()), float(historia['High'].max())
        sim._valor, sim.balance, sim._valor_maximo = cuenta.equity, cuenta.balance, self.valor_maximo
        sim.oa = dict.fromkeys(lista_oa)
        sim.oe = set(lista_oe)
        if 'mercado' in Path(self.hipotesis / self.valor / f'{self.exportado["hipotesis"]}.py').read_text(encoding='utf-8'):
            tabla = estado.tabla_estado(self.valor, historia)
            sim._m_horas, sim._m_filas = tabla.index, _Filas(tabla)
        ficha = activos.ficha_de(self.valor)
        if ficha.opera == 'sesion':
            indice = pd.DatetimeIndex(historia['DateTime']).append(pd.DatetimeIndex([ts]))
            sim.reloj.aperturas = sesion.aperturas(indice, ficha.sesion)
        sim._politica(ts, float(recientes['Open'].iloc[-1]))

    def vigente(self, lista_oa: list, lista_oe: list, precio: float) -> Vigente | None:
        """Lo que rige ahora, o None si todavía no se pudo cargar ninguna hipótesis."""
        self._revisar_exportado()
        if self.exportado is None:
            return None
        al_dia = False
        try:
            ts = pd.to_datetime(self._rates(1)['DateTime'].iloc[-1])
            if ts == self.ts_procesada:
                al_dia = True
            elif time.time() >= self._proximo_intento:
                self._procesar(ts, lista_oa, lista_oe)
                self.ts_procesada, al_dia = ts, True
                self._avisado = None
                self._guardar_estado()
        except Exception as e:   # noqa: BLE001 -- sin datos o con la política caída no se ponen OE, pero X1 sigue
            self._proximo_intento = time.time() + REINTENTO_S
            self._avisar(f'sin OE nuevas: {e}')
            if not isinstance(e, (RuntimeError, hip.FueraDeLimites)):
                self.log(traceback.format_exc())
        return self._sin_historia() if self.sim is None else self._como_vigente(lista_oa, precio, al_dia)

    def _sin_historia(self) -> Vigente:
        """Aún sin datos para recorrer la historia: sin OE, y las OA con los últimos parámetros conocidos."""
        g = self._leer_estado()
        a = g.get('a', self.valores.a)
        return Vigente(niveles=[], n=0, a=a, b=g.get('factor_b', self.valores.factor_b) * a,
                       perdida_max=g.get('perdida_max', self.valores.perdida_max), fraccion_tope=None,
                       puede_poner=False, cancelar_oe=False)

    def _como_vigente(self, lista_oa: list, precio: float, al_dia: bool) -> Vigente:
        sim, p = self.sim, self.sim.p
        ficha = activos.ficha_de(self.valor)
        en_sesion = True
        if ficha.opera == 'sesion' and self.ts_procesada is not None:
            en_sesion = bool(sesion.en_sesion(pd.DatetimeIndex([self.ts_procesada]), ficha.sesion)[0])
        niveles = sin_las_mas_lejanas(sim.soportes, lista_oa, precio, p)
        return Vigente(niveles=niveles, n=gc.LIMITE_OE_ACTIVO, a=p.a, b=p.b, perdida_max=p.perdida_max,
                       fraccion_tope=p.tope, puede_poner=al_dia and en_sesion and bool(niveles), cancelar_oe=False)


def sin_las_mas_lejanas(niveles: list, oa: list, precio: float, p: r.Params) -> list:
    """El límite de OE del motor (`reglas.limitar_oe`) aplicado antes de poner: de los niveles que ya podrían ser OE
    quedan los `limite_oe` más cercanos al precio. Sin esto X1 pondría los lejanos y los podaría en el ciclo siguiente."""
    if p.limite_oe is None or len(niveles) <= p.limite_oe:
        return list(niveles)
    listos = sorted((s for s in niveles if s not in oa and reglas.distancia_ok(s, precio, p.a, p.min_lotaje, p.units)),
                    reverse=True)
    sobran = set(listos[p.limite_oe:])
    return [s for s in niveles if s not in sobran]


class _Filas:
    """`Motor` lee la tabla `S_t` por posición; la fila se arma solo cuando la pide."""

    def __init__(self, tabla: pd.DataFrame):
        self.tabla = tabla

    def __getitem__(self, i):
        return self.tabla.iloc[i].to_dict()


class Modo:
    """Los activos que operan su mejor hipótesis. Los que no están cancelan sus OE y solo se les cuidan las OA."""

    def __init__(self, mt5, valores: list, log=print, **carpetas):
        self.activos = {v: Activo(v, mt5, log, **carpetas) for v in valores}

    def vigente(self, valor: str, lista_oa: list, lista_oe: list, precio: float) -> Vigente:
        v = self.activos[valor].vigente(lista_oa, lista_oe, precio) if valor in self.activos else None
        if v is not None:
            return v
        # Fuera de este modo, o sin hipótesis cargada: las OA se cuidan con los parámetros de `config.py`.
        return Vigente(niveles=[], n=0, a=gc.A[valor], b=gc.B[valor], perdida_max=gc.PERDIDA_MAX[valor],
                       fraccion_tope=None, puede_poner=False, cancelar_oe=valor not in self.activos)
