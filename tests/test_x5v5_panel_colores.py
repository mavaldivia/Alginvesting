"""
[X5V5-C4] Colores del panel (X5/v5/panel/panel.js, bloque COLORES-INICIO a COLORES-FIN).

Se carga solo el bloque de colores en node (sin navegador) y se pide el reparto para distintas cantidades de hipótesis
marcadas: ninguna sale gris, ninguna repite (color, trazo), las primeras 8 usan la paleta, de la 9.ª en adelante hay tonos
nuevos con trazo, y ningún trazo es el '6 4' del tramo reservado. Una hipótesis sin marcar queda gris.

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
const S = { colores: new Map(), ver: new Set() };
const f = new Function('S', bloque + '; return { asignarColores, colorDe, trazoDe, recolorear };');
const { asignarColores, colorDe, trazoDe, recolorear } = f(S);
const casos = JSON.parse(process.argv[2]);
const salida = casos.map(marcadas => {
  S.ver = new Set(marcadas); recolorear();
  return marcadas.map(h => ({ h, color: colorDe(h), trazo: trazoDe(h) }));
});
S.ver = new Set(['H001']); recolorear();
salida.push({ sin_marcar: { color: colorDe('H007'), trazo: trazoDe('H007') } });
console.log(JSON.stringify(salida));
'''


def correr(casos: list) -> list:
    r = subprocess.run(['node', '-e', GUION, str(PANEL_JS), json.dumps(casos)], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def nombres(n: int, desde: int = 0) -> list:
    return [f'H{k:03d}' for k in range(desde, desde + n)]


def test_con_hasta_ocho_marcadas_todas_distintas_y_de_la_paleta():
    salida = correr([nombres(n) for n in range(1, 9)])[:-1]
    for n, filas in zip(range(1, 9), salida):
        colores = [f['color'] for f in filas]
        assert len(set(colores)) == n
        assert all(c.startswith('var(--s') and 'gris' not in c for c in colores)
        assert all(f['trazo'] == '' for f in filas)


def test_las_ultimas_marcadas_no_salen_grises_ni_repetidas_desde_h008():
    # El caso del problema: de H008 en adelante todas salían grises.
    filas = correr([nombres(5, 8)])[0]
    assert len({f['color'] for f in filas}) == 5
    assert not any('gris' in f['color'] for f in filas)


@pytest.mark.parametrize('n', [9, 12, 16, 20, 24, 40])
def test_con_mas_de_ocho_se_suman_tonos_y_trazos_sin_repetir(n):
    filas = correr([nombres(n)])[0]
    assert len({(f['color'], f['trazo']) for f in filas}) == n
    assert not any('gris' in f['color'] for f in filas)
    extras = [f for f in filas[8:]]
    assert all(f['color'].startswith('hsl(') and f['trazo'] for f in extras)
    assert all(f['trazo'] != '6 4' for f in filas)


def test_el_color_sigue_a_las_marcadas_no_al_numero():
    # La misma hipótesis cambia de color según con cuáles se ve; las marcadas salen en orden de número.
    a = {f['h']: f['color'] for f in correr([['H002', 'H010']])[0]}
    b = {f['h']: f['color'] for f in correr([['H010', 'H019']])[0]}
    assert a['H002'] == 'var(--s1)' and a['H010'] == 'var(--s2)'
    assert b['H010'] == 'var(--s1)' and b['H019'] == 'var(--s2)'


def test_sin_marcar_queda_gris():
    assert correr([['H001']])[-1]['sin_marcar'] == {'color': 'var(--gris)', 'trazo': ''}


def test_tonos_extra_con_separacion_en_el_circulo():
    import re
    filas = correr([nombres(20)])[0][8:]
    tonos = sorted(int(re.search(r'hsl\((\d+)', f['color']).group(1)) for f in filas)
    huecos = [(b - a) for a, b in zip(tonos, tonos[1:])] + [tonos[0] + 360 - tonos[-1]]
    assert min(huecos) >= 15
