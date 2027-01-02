"""
`X1 --hipotesis` (`[X5V5-W3]`): con las mismas velas y la misma cuenta, decide los mismos niveles, `A`, `factor_B` y
pérdida máxima que el motor del backtesting. MT5 es simulado; las velas son las de `Data/` (sin ellas, se salta).
"""

import json
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import config as gc  # noqa: E402
import X1_hipotesis as x1h  # noqa: E402
import X5V5_activos as activos  # noqa: E402
import X5V5_correr as corr  # noqa: E402
import X5V5_exportar as exp  # noqa: E402
from mt5_simulado import MT5Simulado  # noqa: E402

SCRIPTS = Path(__file__).parent.parent / 'scripts'
VELAS = 900
CON_PARTIDA_TARDE = {'TSLA': 5000, 'ETHUSD': 3000, 'AMZN': 6000, 'MSFT': 6000}   # sus mejores no ponen niveles antes de una fecha
COMPARAR = 300


def velas_de(activo: str) -> pd.DataFrame:
    ruta = gc.CARPETA_DATA / f'{activo}.parquet'
    if not ruta.exists():
        pytest.skip(f'sin datos de {activo}')
    df = pd.read_parquet(ruta)
    df['DateTime'] = pd.to_datetime(df['DateTime'])
    df = df[df['DateTime'] >= pd.Timestamp(activos.ficha_de(activo).inicio)]
    return df.sort_values('DateTime').reset_index(drop=True).head(CON_PARTIDA_TARDE.get(activo, VELAS))


class MT5ConVelas(MT5Simulado):
    TIMEFRAME_H1 = 16385

    def __init__(self, velas: pd.DataFrame):
        super().__init__()
        self.velas, self.i, self.cuenta = velas, 0, None

    def copy_rates_from_pos(self, valor, marco, desde, cuantas):
        tramo = self.velas.iloc[max(0, self.i + 1 - cuantas):self.i + 1]
        filas = np.zeros(len(tramo), dtype=[('time', 'i8'), ('open', 'f8'), ('high', 'f8'), ('low', 'f8'), ('close', 'f8'),
                                            ('tick_volume', 'i8'), ('spread', 'i4'), ('real_volume', 'i8')])
        filas['time'] = tramo['DateTime'].to_numpy().astype('datetime64[s]').astype('int64')
        for k, c in zip(('open', 'high', 'low', 'close', 'tick_volume'), ('Open', 'High', 'Low', 'Close', 'Tick_Volume')):
            filas[k] = tramo[c].to_numpy()
        return filas

    def account_info(self):
        return self.cuenta or super().account_info()


def activo_vivo(valor, mt5, tmp_path, velas, avisos):
    velas.to_parquet(tmp_path / f'{valor}.parquet')
    return x1h.Activo(valor, mt5, log=avisos.append, carpeta_datos=tmp_path, carpeta_estado=tmp_path / 'estado',
                      carpeta_datos_m1=gc.CARPETA_DATA_MINUTO)


def motor_anotado(valor: str, velas: pd.DataFrame) -> dict:
    """Corre el motor del backtesting y anota, por hora, lo que vio la política y lo que quedó rigiendo."""
    _, cargada, valores = exp.cargar(valor)
    h1 = velas.set_index('DateTime')
    _, minutos, mercado = corr._cargar(valor, activos.ficha_de(valor).inicio)
    sim, _, _ = corr._armar(cargada, valores, (h1, minutos, mercado))
    horas, original = {}, sim._politica

    def anotar(ts, apertura):
        visto = dict(oa=sorted(sim.oa), valor=sim._valor, balance=sim.balance, maximo=sim._valor_maximo)
        original(ts, apertura)
        horas[ts] = dict(visto, niveles=list(sim.soportes), a=sim.p.a, factor_b=sim.factor_b, pm=sim.p.perdida_max)

    sim._politica = anotar
    sim.correr(h1)
    return horas


@pytest.mark.parametrize('valor', gc.VALORES)
def test_decide_lo_mismo_que_el_motor(valor, tmp_path):
    velas = velas_de(valor)
    horas = motor_anotado(valor, velas)
    mt5, avisos = MT5ConVelas(velas), []
    vivo = activo_vivo(valor, mt5, tmp_path, velas, avisos)
    comparadas = con_niveles = 0
    desde = len(velas) - COMPARAR
    for i, ts in enumerate(velas['DateTime']):
        if i < desde or ts not in horas:
            continue
        h, mt5.i = horas[ts], i
        mt5.cuenta = SimpleNamespace(equity=h['valor'], balance=h['balance'])
        vivo.valor_maximo = h['maximo']
        if i == desde + COMPARAR // 2:   # reiniciar X1 no cambia las decisiones
            vivo = activo_vivo(valor, mt5, tmp_path, velas, avisos)
            vivo.valor_maximo = h['maximo']
        vivo.vigente(h['oa'], [], float(velas['Open'].iloc[i]))
        assert vivo.ts_procesada == ts, avisos[-3:]
        sim = vivo.sim
        assert (sim.soportes, sim.p.a, sim.factor_b, sim.p.perdida_max) == (h['niveles'], h['a'], h['factor_b'], h['pm']), ts
        comparadas += 1
        con_niveles += bool(sim.soportes)
    assert comparadas > 100 and con_niveles, (comparadas, con_niveles)


def test_sin_exportado_o_sin_datos_no_pone_oe(tmp_path):
    velas = velas_de('BTCUSD')
    mt5, avisos = MT5ConVelas(velas), []
    mt5.i = 500
    sin_archivo = x1h.Activo('BTCUSD', mt5, log=avisos.append, carpeta_mejores=tmp_path, carpeta_datos=tmp_path,
                             carpeta_estado=tmp_path)
    assert sin_archivo.vigente([], [], 100.0) is None
    modo = x1h.Modo(mt5, ['BTCUSD'], log=avisos.append, carpeta_mejores=tmp_path, carpeta_datos=tmp_path,
                    carpeta_estado=tmp_path)
    v = modo.vigente('BTCUSD', [], [], 100.0)
    assert not v.puede_poner and not v.cancelar_oe and v.perdida_max == gc.PERDIDA_MAX['BTCUSD']
    assert modo.vigente('TSLA', [], [], 100.0).cancelar_oe   # fuera del modo

    hueco = x1h.Activo('BTCUSD', mt5, log=avisos.append, carpeta_datos=tmp_path, carpeta_estado=tmp_path / 'e')
    velas.head(10).to_parquet(tmp_path / 'BTCUSD.parquet')
    mt5.velas, mt5.i = velas.iloc[200:].reset_index(drop=True), 100
    assert not hueco.vigente([], [], 100.0).puede_poner
    assert 'correr X0 --solo-datos' in avisos[-1]


@pytest.mark.parametrize('valor', ['BTCUSD', 'ETHUSD'])
def test_el_loop_de_x1_pone_las_oe_de_la_hipotesis(valor, tmp_path, monkeypatch):
    """El loop real de X1 con `--hipotesis`: pone OE solo en el activo pedido, en sus niveles, y cancela las de los otros."""
    velas = velas_de(valor)
    velas.to_parquet(tmp_path / f'{valor}.parquet')
    mt5 = MT5ConVelas(velas)
    mt5.i = len(velas) - 1
    # Sobre todos los niveles: con el último cierre, la hipótesis ganadora puede dejarlos todos como O0 y no haber OE
    mt5.precios = {v: float(velas['High'].max()) * 1.1 for v in gc.VALORES}
    mt5._ticket = 1
    mt5.ordenes[1] = {'ticket': 1, 'symbol': 'TSLA', 'price_open': 1.0, 'volume_initial': 1.0, 'comment': 'P0=1.0',
                      'type': mt5.ORDER_TYPE_BUY_LIMIT, 'position_id': 0}
    ciclos = []

    def ciclo():
        ciclos.append(1)
        if len(ciclos) > 3:
            raise KeyboardInterrupt

    mt5.al_iniciar_ciclo = ciclo
    monkeypatch.setitem(sys.modules, 'MetaTrader5', mt5)
    monkeypatch.setattr(gc, 'CARPETA_DATA', tmp_path)
    monkeypatch.setattr(gc, 'CARPETA_ESTADO_X1_HIP', tmp_path / 'estado')
    monkeypatch.setattr(gc, 'CARPETA_LOGS_X1', tmp_path / 'logs')
    monkeypatch.setattr(sys, 'argv', ['X1_trading.py', '--hipotesis', '--activos', valor])
    runpy.run_path(str(SCRIPTS / 'X1_trading.py'), run_name='__main__')

    estado = json.loads((tmp_path / 'estado' / f'{valor}.json').read_text())
    puestas = [o for o in mt5.ordenes.values()]
    assert puestas and {o['symbol'] for o in puestas} == {valor}
    assert len(puestas) <= gc.LIMITE_OE_ACTIVO
    soportes = {round(float(o['comment'].split('=')[1]), 2) for o in puestas}
    assert soportes <= set(estado['niveles'])
    assert not (tmp_path / 'logs' / 'errores.log').exists(), (tmp_path / 'logs' / 'errores.log').read_text()
