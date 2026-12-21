"""
[X5V5-D7] Modelos dentro de una hipótesis (apartado 15 de docs/plans/x5v5_plan.md), con la hipótesis de prueba
`X5/verificaciones_v5/D7/hipotesis/BTCUSD/H900.py`: una regresión lineal múltiple (RLM) que decide `A` desde el estado.

Qué se comprueba, en orden:
  1. Con la opción `fijo` (sin modelo) da lo mismo que H019, y con `rlm` el modelo sí se entrena y sí cambia `A`.
  2. No ve el futuro: nada de lo que entrena depende de datos posteriores a `t − 1`, y cambiar los datos futuros no
     cambia lo ya decidido ni la curva anterior.
  3. Cada corrida da lo mismo sola, en lote (el mismo módulo corre otra combinación o semilla antes) y en paralelo.
     Un control negativo apaga el borrado entre corridas y muestra que la prueba sí detecta la fuga.

    conda run -n revenAI python -m pytest tests/test_x5v5_modelos.py -q
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5V5_correr as c  # noqa: E402
import X5V5_hipotesis as h  # noqa: E402
from test_x5v5_correr import HUELLA  # noqa: E402

RAIZ = Path(__file__).parent.parent
D7 = RAIZ / 'X5' / 'verificaciones_v5' / 'D7' / 'hipotesis' / 'BTCUSD'
REALES = RAIZ / 'X5' / 'v5' / 'hipotesis' / 'BTCUSD'
INICIO = pd.Timestamp('2026-03-01')
HORAS = 130 * 24                 # 1 de marzo al 8 de julio: 110 días de aprendizaje y 20 reservados


def velas(horas=HORAS, semilla=3) -> pd.DataFrame:
    """Un paseo al azar con regímenes de volatilidad que cambian cada unas semanas, para que la RLM tenga algo que
    predecir y su `A` cambie."""
    rng = np.random.default_rng(semilla)
    sigma = 40 + 110 * (0.5 + 0.5 * np.sin(np.arange(horas) / 260))
    cierre = 60000 + np.cumsum(rng.normal(0, 1, horas) * sigma) + 600 * np.sin(np.arange(horas) / 9)
    apertura = np.concatenate([[60000.0], cierre[:-1]])
    rango = rng.uniform(0.6, 2.0, horas) * sigma
    df = pd.DataFrame({'Open': apertura, 'Close': cierre,
                       'High': np.maximum(apertura, cierre) + rango, 'Low': np.minimum(apertura, cierre) - rango},
                      index=pd.date_range(INICIO, periods=horas, freq='h', name='DateTime'))
    return df[['Open', 'High', 'Low', 'Close']]


@pytest.fixture
def carpeta(tmp_path):
    destino = tmp_path / 'hipotesis' / 'BTCUSD'
    destino.mkdir(parents=True)
    shutil.copy(REALES / 'H000.py', destino / 'H000.py')
    shutil.copy(D7 / 'H900.py', destino / 'H900.py')
    # H019 se copia tal cual salvo `compara_con`, que apunta a una hipótesis que esta carpeta no trae.
    fuente = (REALES / 'H019.py').read_text(encoding='utf-8')
    assert "'compara_con': 'H018'" in fuente
    (destino / 'H019.py').write_text(fuente.replace("'compara_con': 'H018'", "'compara_con': 'H000'"), encoding='utf-8')
    return tmp_path / 'hipotesis'


def valores_de(cargada, d, semilla):
    return next(x.valores for x in h.plan_de(cargada.declaracion) if x.valores.d == d and x.valores.semilla == semilla)


class Registro:
    """Envuelve la política del motor y anota lo que decide en cada hora."""

    def __init__(self, politica):
        self.politica = politica
        self.decisiones = []

    def __call__(self, e):
        ajuste = self.politica(e)
        a = None if ajuste is None else (ajuste.a, ajuste.delta_h, None if ajuste.niveles is None else tuple(ajuste.niveles))
        self.decisiones.append((e.ts, a))
        return ajuste


def correr_una(cargada, d, semilla, datos):
    """(curva de la corrida, lo que decidió la política hora a hora)."""
    sim, _, _ = c._armar(cargada, valores_de(cargada, d, semilla), (datos, None, None))
    sim.politica = registro = Registro(sim.politica)
    sim.correr(datos)
    return c.tabla_curva(sim.horas), registro.decisiones


def modulo_de(cargada):
    return cargada.politica.__globals__


# ─── 1. El modelo está y decide ──────────────────────────────────────────────────────────────────

def test_fijo_da_lo_mismo_que_h019_con_piso50_95(carpeta):
    modelo, referencia = h.cargar('BTCUSD', 'H900', carpeta), h.cargar('BTCUSD', 'H019', carpeta)
    datos = velas()
    sim, _, _ = c._armar(modelo, valores_de(modelo, 'fijo', 0), (datos, None, None))
    sim.correr(datos)
    ref, _, _ = c._armar(referencia, valores_de(referencia, 'piso50_95', 0), (datos, None, None))
    ref.correr(datos)
    pd.testing.assert_frame_equal(c.tabla_curva(sim.horas), c.tabla_curva(ref.horas))
    assert len(sim.horas) == HORAS and sim.curva[-1][2] != 3000.0


def test_la_rlm_se_entrena_y_cambia_a_solo_despues_de_tener_ejemplos(carpeta):
    cargada = h.cargar('BTCUSD', 'H900', carpeta)
    m = modulo_de(cargada)
    curva, decisiones = correr_una(cargada, 'rlm', 0, velas())
    con_a = [ts for ts, a in decisiones if a is not None and a[0] is not None]
    assert con_a, 'la RLM nunca cambió A'
    # Hacen falta VENTANA horas para la primera variable, HORIZONTE para su meta y MINIMO ejemplos completos.
    minimo = INICIO + pd.Timedelta(hours=m['VENTANA'] + m['HORIZONTE'] + m['MINIMO'])
    assert min(con_a) >= minimo
    assert m['_VISTO'].modelo is not None
    assert set(curva['a'].unique()) == {3.0, 6.0}


# ─── 2. No ve el futuro ──────────────────────────────────────────────────────────────────────────

def test_lo_que_entrena_ya_se_sabia_en_t_menos_1(carpeta, monkeypatch):
    cargada = h.cargar('BTCUSD', 'H900', carpeta)
    m = modulo_de(cargada)
    visto = type(m['_VISTO'])
    original = visto._entrenar
    entrenos = []

    def vigilado(self):
        n = len(self.cierres)
        # Cada ejemplo usa cierres hasta el j + HORIZONTE; el último que se vio es el n − 1 (la hora anterior).
        peor = max(j for j, _ in self.metas) + m['HORIZONTE']
        entrenos.append((n - 1, peor))
        assert peor <= n - 1
        original(self)

    monkeypatch.setattr(visto, '_entrenar', vigilado)
    correr_una(cargada, 'rlm', 0, velas())
    assert len(entrenos) > 20, 'el modelo casi no se reentrenó: la prueba no mira nada'
    assert all(peor <= ultimo for ultimo, peor in entrenos)


def test_cambiar_datos_futuros_no_cambia_lo_ya_decidido(carpeta):
    cargada = h.cargar('BTCUSD', 'H900', carpeta)
    base = velas()
    corte = pd.Timestamp('2026-06-01')
    futuro = base.copy()
    mover = futuro.index >= corte
    futuro.loc[mover, :] = futuro.loc[mover, :] * 1.15
    curva_a, dec_a = correr_una(cargada, 'rlm', 0, base)
    curva_b, dec_b = correr_una(cargada, 'rlm', 0, futuro)
    # A la apertura de `corte` la política solo conoce hasta la vela anterior, que no cambió.
    antes_a, antes_b = [d for d in dec_a if d[0] <= corte], [d for d in dec_b if d[0] <= corte]
    assert len(antes_a) == len(antes_b) > 24 * 60
    assert antes_a == antes_b
    pd.testing.assert_frame_equal(curva_a[curva_a['ts'] < corte], curva_b[curva_b['ts'] < corte])
    assert [d for d in dec_a if d[0] > corte] != [d for d in dec_b if d[0] > corte]
    assert not curva_a.equals(curva_b)


# ─── 3. Sola, en lote y en paralelo ──────────────────────────────────────────────────────────────

def test_una_corrida_da_lo_mismo_sola_que_despues_de_otras_del_mismo_modulo(carpeta):
    cargada = h.cargar('BTCUSD', 'H900', carpeta)
    datos = velas()
    sola, dec_sola = correr_una(cargada, 'rlm', 1, datos)
    correr_una(cargada, 'rlm', 2, datos)       # el mismo módulo entrenó con otra semilla
    correr_una(cargada, 'fijo', 0, datos)      # y con otra combinación
    en_lote, dec_lote = correr_una(cargada, 'rlm', 1, datos)
    pd.testing.assert_frame_equal(sola, en_lote)
    assert dec_sola == dec_lote


def test_control_negativo_sin_el_borrado_la_segunda_corrida_ve_el_futuro_de_la_primera(carpeta, monkeypatch):
    cargada = h.cargar('BTCUSD', 'H900', carpeta)
    datos = velas()
    sola, _ = correr_una(cargada, 'rlm', 1, datos)
    visto = type(modulo_de(cargada)['_VISTO'])
    reiniciar = visto.reiniciar
    monkeypatch.setattr(visto, 'reiniciar', lambda self: reiniciar(self) if self.ts is None else None)
    correr_una(cargada, 'rlm', 2, datos)
    contaminada, _ = correr_una(cargada, 'rlm', 1, datos)
    assert not sola.equals(contaminada), 'sin borrar, la prueba debería detectar la fuga entre corridas'


def test_en_paralelo_da_lo_mismo_que_en_serie(carpeta, tmp_path):
    datos = (velas(), None, None)

    def correr(destino, procesos):
        return pd.read_parquet(c.correr('BTCUSD', 'H900', destino, carpeta, datos=datos, huella=HUELLA,
                                        version='prueba', procesos=procesos) / 'corridas.parquet')

    serie = correr(tmp_path / 'serie', 1)
    paralelo = correr(tmp_path / 'paralelo', 3)
    assert len(serie) == 6
    columnas = ['combinacion', 'j', 'puntaje', 'valor_final', 'peor_caida', 'compras', 'max_oa']
    pd.testing.assert_frame_equal(serie[columnas], paralelo[columnas])
    # La RLM tiene que haber hecho algo distinto de fijo, si no esta prueba no dice nada del modelo.
    por_opcion = serie.groupby('combinacion')['valor_final'].mean()
    assert por_opcion.nunique() == 2


def test_un_hijo_de_fork_puede_ajustar_una_rlm_del_tamano_de_la_corrida_real():
    """Con la Accelerate de Apple en varios hilos, el hijo de un `fork` se cae con segmentation fault al ajustar una RLM
    sobre unas 40.000 filas (el largo de BTCUSD en horas). Las entradas del loop fijan `VECLIB_MAXIMUM_THREADS` antes
    de cargar numpy; el procesamiento corre en un proceso nuevo para que la prueba no dependa de lo que ya cargó pytest."""
    codigo = """
import multiprocessing, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, sys.argv[1])
import X5V5_correr  # fija la variable antes de numpy
import numpy as np
from sklearn.linear_model import LinearRegression

def ajustar(semilla):
    rng = np.random.default_rng(semilla)
    X = rng.normal(size=(43000, 3))
    return float(LinearRegression().fit(X, X @ [1.0, 2.0, 3.0]).coef_.sum())

if __name__ == '__main__':
    ajustar(0)  # el padre también la usa, como una corrida en serie antes del pool
    with ProcessPoolExecutor(4, mp_context=multiprocessing.get_context('fork')) as pool:
        print(sorted(round(x, 6) for x in pool.map(ajustar, range(8))))
"""
    env = {k: v for k, v in os.environ.items() if k != 'VECLIB_MAXIMUM_THREADS'}
    r = subprocess.run([sys.executable, '-c', codigo, str(RAIZ / 'scripts')], capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stderr[-800:]
    assert r.stdout.strip() == str([6.0] * 8)
