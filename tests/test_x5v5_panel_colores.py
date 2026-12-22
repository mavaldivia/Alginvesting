"""
[X5V5-C5] Colores del panel (X5/v5/panel/panel.js, bloque COLORES-INICIO a COLORES-FIN).

Se carga solo el bloque de colores en node (sin navegador) con filas como las de `hipotesis.json`: las que traen `color`
(de 1 a 8) salen con su color de la paleta, las demás en gris, y `enColor` dice cuáles son las 8. El reparto de colores
lo hace `X5V5_panel.py` (prueba en `test_x5v5_panel.py`); aquí solo se comprueba cómo lo lee la página.

    conda run -n revenAI python -m pytest tests/test_x5v5_panel_colores.py -q
"""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

PANEL_JS = Path(__file__).parent.parent / 'X5' / 'v5' / 'panel' / 'panel.js'

pytestmark = pytest.mark.skipif(shutil.which('node') is None, reason='node no está instalado')

GUION = r'''
const fs = require('fs');
const src = fs.readFileSync(process.argv[1], 'utf8');
const bloque = src.split('// COLORES-INICIO')[1].split('// COLORES-FIN')[0];
const S = { colores: new Map() };
const { colorDe, enColor, recolorear } = new Function('S', bloque + '; return { colorDe, enColor, recolorear };')(S);
const filas = JSON.parse(process.argv[2]);
recolorear(filas);
console.log(JSON.stringify(filas.map(h => ({ h: h.hipotesis, color: colorDe(h.hipotesis), en_color: enColor(h.hipotesis) }))));
'''


def leer(filas: list) -> list:
    r = subprocess.run(['node', '-e', GUION, str(PANEL_JS), json.dumps(filas)], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def filas(n: int) -> list:
    """`n` hipótesis con el color que les daría `X5V5_panel.py`: las 8 mejores con 1 a 8, el resto con null."""
    return [{'hipotesis': f'H{k:03d}', 'puesto': k + 1, 'color': k + 1 if k < 8 else None} for k in range(n)]


def test_con_20_hipotesis_salen_8_colores_distintos_de_la_paleta_y_12_grises():
    salida = leer(filas(20))
    colores = [s['color'] for s in salida[:8]]
    assert colores == [f'var(--s{k})' for k in range(1, 9)] and len(set(colores)) == 8
    assert all(s['en_color'] for s in salida[:8])
    grises = salida[8:]
    assert len(grises) == 12 and all(s['color'] == 'var(--gris)' and not s['en_color'] for s in grises)


def test_con_menos_de_8_ninguna_sale_gris():
    salida = leer(filas(3))
    assert [s['color'] for s in salida] == ['var(--s1)', 'var(--s2)', 'var(--s3)'] and all(s['en_color'] for s in salida)


def test_el_color_es_el_que_trae_la_fila_no_su_numero_ni_su_puesto():
    # Una hipótesis que entró tarde (H010) con el color que dejó la que salió.
    salida = leer([{'hipotesis': 'H010', 'puesto': 2, 'color': 5}, {'hipotesis': 'H002', 'puesto': 9, 'color': None}])
    assert salida[0]['color'] == 'var(--s5)' and salida[1]['color'] == 'var(--gris)'

