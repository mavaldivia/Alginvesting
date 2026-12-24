"""
[X5V5-C12] Filtro «Top N» del panel (X5/v5/panel/panel.js, bloque FRONTERA-INICIO a FRONTERA-FIN).

La frontera se recalcula en la página entre las N hipótesis que se ven. Se carga solo ese bloque en node (sin navegador) y se
compara con `frontera_n` de `X5V5_metricas.py`, que es la que usa `X5V5_panel.py` para `en_frontera`: con las 8 da lo mismo.

    conda run -n revenAI python -m pytest tests/test_x5v5_panel_top.py -q
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5V5_metricas as mt  # noqa: E402

PANEL = Path(__file__).parent.parent / 'X5' / 'v5' / 'panel'

GUION = r'''
const fs = require('fs');
const src = fs.readFileSync(process.argv[1], 'utf8');
const bloque = src.split('// FRONTERA-INICIO')[1].split('// FRONTERA-FIN')[0];
const { fronteraDe } = new Function(bloque + '; return { fronteraDe };')();
const { filas, comps } = JSON.parse(process.argv[2]);
console.log(JSON.stringify(fronteraDe(filas, comps)));
'''

COMPS = [{'clave': c, 'sentido': k.sentido} for c, k in mt.COMPONENTES.items()]


def frontera_js(filas: list) -> list:
    entrada = json.dumps({'filas': filas, 'comps': COMPS})
    r = subprocess.run(['node', '-e', GUION, str(PANEL / 'panel.js'), entrada], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def fila(h: str, valor: float, caida: float, **extra) -> dict:
    return {'hipotesis': h, 'valor_final': valor, 'peor_caida': caida, **extra}


node = pytest.mark.skipif(shutil.which('node') is None, reason='node no está instalado')


@node
def test_con_todas_visibles_da_la_misma_frontera_que_el_script():
    rng = np.random.default_rng(7)
    for _ in range(30):
        n = int(rng.integers(2, 9))
        filas = [fila(f'H{k:03d}', float(rng.integers(500, 5000)), float(rng.integers(5, 90)) / 100,
                      quemada=bool(rng.random() < 0.15), opera=bool(rng.random() > 0.15)) for k in range(n)]
        tabla = pd.DataFrame(filas).set_index('hipotesis')
        vivas = tabla[~tabla['quemada'] & tabla['opera']]
        esperada = mt.frontera_n(vivas) if not vivas.empty else []
        assert sorted(frontera_js(filas)) == sorted(esperada)


@node
def test_al_achicar_el_top_una_dominada_que_estaba_en_la_frontera_vuelve_a_entrar():
    # H002 (puesto 2) la supera H003 (puesto 3) en las dos medidas: con Top 3 sale de la frontera, con Top 2 vuelve.
    filas = [fila('H001', 4000, 0.60), fila('H002', 3000, 0.40), fila('H003', 3500, 0.30)]
    assert frontera_js(filas) == ['H001', 'H003']
    assert frontera_js(filas[:2]) == ['H001', 'H002']
    assert frontera_js(filas[:1]) == ['H001']


@node
def test_las_quemadas_y_las_que_operan_poco_no_entran_y_dos_iguales_dejan_la_primera():
    filas = [fila('H001', 9000, 0.99, quemada=True), fila('H002', 8000, 0.10, opera=False),
             fila('H003', 3000, 0.40), fila('H004', 3000, 0.40), fila('H005', 2000, 0.20)]
    assert frontera_js(filas) == ['H003', 'H005']


def test_la_pagina_trae_el_filtro_top_n_y_ya_no_los_botones():
    html = (PANEL / 'index.html').read_text(encoding='utf-8')
    js = (PANEL / 'panel.js').read_text(encoding='utf-8')
    assert '<select id="top"></select>' in html
    assert 'solo8' not in html and 'id="todas"' not in html and 'solo8' not in js
    assert "new Option('Top ' + n, n)" in js and 'pref.top = S.top' in js
    assert 'S.front = new Set(fronteraDe(hipsDe(), componentes()))' in js
    assert 'a.frontera' not in js and '.en_frontera' not in js, 'la frontera sale de la que se recalcula, no de la del script'
