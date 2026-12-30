"""Fixtures de todas las pruebas."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5V5_hipotesis as hip  # noqa: E402


@pytest.fixture(autouse=True)
def sin_rango_de_corridas(monkeypatch):
    """Las hipótesis de prueba corren pocas veces: el mínimo de 2.000 backtestings y el tope de 2 horas (`[X5V5-R4]`) solo
    se prueban en `test_x5v5_hipotesis.py`, que lo vuelve a encender."""
    monkeypatch.setattr(hip, 'EXIGIR_RANGO_CORRIDAS', False)
    monkeypatch.setattr(hip, 'EXIGIR_REPARTO', False)
