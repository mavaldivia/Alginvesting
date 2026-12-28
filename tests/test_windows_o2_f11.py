"""Copia de datos de Windows al Mac (`[X5V5-O2]`): ida y vuelta del zip."""

import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts' / 'windows'))

import o2_f11 as emp  # noqa: E402


def _repo(tmp_path, monkeypatch):
    gc = emp.gc
    for nombre in ('CARPETA_DATA', 'CARPETA_DATA_MINUTO', 'CARPETA_FUNDAMENTALS', 'CARPETA_HORARIOS', 'CARPETA_LOGS'):
        monkeypatch.setattr(gc, nombre, tmp_path / getattr(gc, nombre).relative_to(gc.BASE_DIR))
    monkeypatch.setattr(gc, 'BASE_DIR', tmp_path)
    monkeypatch.setattr(gc, 'VALORES', ['BTCUSD'])
    monkeypatch.setattr(emp, 'ESPERA_S', 0)
    for carpeta, archivos in emp._fuentes():
        carpeta.mkdir(parents=True, exist_ok=True)
        for a in archivos:
            (carpeta / a).write_bytes(b'PAR1x PAR1' if a.endswith('.parquet') else b'{}')


def test_ida_y_vuelta_sin_borrar_lo_del_mac(tmp_path, monkeypatch):
    _repo(tmp_path, monkeypatch)
    historia = tmp_path / 'resources' / 'x2' / 'historia_BTCUSD.parquet'
    historia.write_bytes(b'solo en el Mac')
    zip_ = tmp_path / 'd.zip'
    assert emp.empaquetar(zip_) == []
    h1 = tmp_path / 'Data' / 'BTCUSD.parquet'
    h1.write_bytes(b'viejo')
    assert emp.instalar(zip_) == 6
    assert h1.read_bytes() == b'PAR1x PAR1'
    assert historia.read_bytes() == b'solo en el Mac'


def test_archivo_a_medio_escribir_no_viaja(tmp_path, monkeypatch):
    _repo(tmp_path, monkeypatch)
    (tmp_path / 'Data' / 'BTCUSD.parquet').write_bytes(b'PAR1 a medias')
    zip_ = tmp_path / 'd.zip'
    assert emp.empaquetar(zip_) == ['Data/BTCUSD.parquet (incompleto)']
    with zipfile.ZipFile(zip_) as z:
        assert 'Data/BTCUSD.parquet' not in z.namelist()
