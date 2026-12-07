"""
Separación por tiempo de X5 v4 (scripts/X5V4_separacion.py): el examen final es exactamente lo que tiene `t` desde la
fecha, las configuraciones de una iteración quedan juntas, los bloques de validación son tramos de tiempo contiguos y
parejos, ningún pliegue toca el examen final, y este no se entrega sin pedirlo.

    conda run -n revenAI python -m pytest tests -q
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import config as gc  # noqa: E402
import X5V4_separacion as sep  # noqa: E402

FECHA = '2026-03-01'


@pytest.fixture(scope='module')
def contexto():
    """100 iteraciones (una por día desde 2026-01-01, en desorden) con 2 configuraciones cada una."""
    dias = pd.date_range('2026-01-01', periods=100, freq='D').to_numpy()
    t = np.random.default_rng(0).permutation(dias)
    return pd.DataFrame({'id': np.repeat(np.arange(100), 2), 'config': np.tile([0, 1], 100), 't': np.repeat(t, 2)})


@pytest.fixture(scope='module')
def asignacion(contexto):
    return sep.asignar(contexto, FECHA, n_bloques=3)


def test_el_examen_final_es_lo_que_tiene_t_desde_la_fecha(asignacion):
    examen = asignacion[asignacion['parte'] == sep.INTOCABLE]
    entrena = asignacion[asignacion['parte'] == sep.ENTRENA]
    assert len(examen) + len(entrena) == len(asignacion) == 100
    assert (examen['t'] >= pd.Timestamp(FECHA)).all() and (entrena['t'] < pd.Timestamp(FECHA)).all()
    assert len(examen) == 41 and (examen['bloque'] == -1).all()


def test_las_configuraciones_de_una_iteracion_quedan_en_la_misma_parte(contexto, asignacion):
    assert asignacion['id'].is_unique
    partes = contexto.merge(asignacion[['id', 'parte']], on='id').groupby('id')['parte'].nunique()
    assert (partes == 1).all()


def test_los_bloques_son_tramos_de_tiempo_contiguos_y_parejos(asignacion):
    entrena = asignacion[asignacion['parte'] == sep.ENTRENA]
    assert sorted(entrena['bloque'].unique()) == [0, 1, 2]
    tamanos = entrena.groupby('bloque').size()
    assert tamanos.max() - tamanos.min() <= 1
    rangos = entrena.groupby('bloque')['t'].agg(['min', 'max'])
    assert (rangos['max'].iloc[:-1].to_numpy() < rangos['min'].iloc[1:].to_numpy()).all()


def test_cada_pliegue_valida_con_un_bloque_y_nunca_toca_el_examen_final(asignacion):
    examen = set(asignacion.loc[asignacion['parte'] == sep.INTOCABLE, 'id'])
    entrena = set(asignacion.loc[asignacion['parte'] == sep.ENTRENA, 'id'])
    validados = []
    for ids_entrena, ids_valida in sep.pliegues(asignacion):
        assert not set(ids_entrena) & set(ids_valida)
        assert set(ids_entrena) | set(ids_valida) == entrena
        assert not (set(ids_entrena) | set(ids_valida)) & examen
        validados += list(ids_valida)
    assert sorted(validados) == sorted(entrena)  # cada iteración se valida exactamente una vez


def test_el_examen_final_no_se_entrega_sin_pedirlo(contexto, asignacion):
    with pytest.raises(ValueError):
        sep.filas(contexto, asignacion, sep.INTOCABLE)
    examen = sep.filas(contexto, asignacion, sep.INTOCABLE, examen_final=True)
    assert len(examen) == 82 and (examen['t'] >= pd.Timestamp(FECHA)).all()
    assert len(sep.filas(contexto, asignacion, sep.ENTRENA)) == 118


_REAL = Path(gc.CARPETA_X5_V4) / 'BTCUSD_s0' / 'entrenamiento' / 'contexto.parquet'


@pytest.mark.skipif(not _REAL.exists(), reason='sin las tablas de entrenamiento reales de BTCUSD')
def test_con_datos_reales_el_examen_queda_despues_del_entrenamiento():
    a = sep.asignar(pd.read_parquet(_REAL, columns=['id', 't']))
    assert a['id'].is_unique
    fecha = pd.Timestamp(gc.X5V4_FECHA_INTOCABLE)
    assert a.loc[a['parte'] == sep.ENTRENA, 't'].max() < fecha <= a.loc[a['parte'] == sep.INTOCABLE, 't'].min()
    assert (a['parte'] == sep.INTOCABLE).sum() > 0
