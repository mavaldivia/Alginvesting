"""
X5V5_proximo.py

Qué activo sigue en `/ejecutar_loops` (`[X5V5-C15]`). La regla, en orden:

1. El que tiene menos hipótesis (archivos `H###.py`).
2. Si empatan, el que tiene su última hipótesis analizada como la mejor vigente (todavía está subiendo).
3. Si eso deja más de uno o ninguno, el que lleva más tiempo sin un análisis.
4. Si aún empatan, el orden alfabético.

    python scripts/X5V5_proximo.py                # imprime el activo
    python scripts/X5V5_proximo.py --detalle      # y lo que se miró de cada uno

Solo biblioteca estándar y `config`: el monitor lo importa y no puede arrastrar pandas.
"""

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import NamedTuple

import config as gc

_ARCHIVO = re.compile(r'^H\d+\.py$')
NUNCA = datetime.min.replace(tzinfo=timezone.utc)


class Activo(NamedTuple):
    nombre: str
    hipotesis: int
    subiendo: bool
    ultimo: datetime


def leer(hipotesis=None, destino=None) -> list:
    hipotesis = Path(hipotesis) if hipotesis else gc.CARPETA_X5_V5_HIPOTESIS
    destino = Path(destino) if destino else gc.CARPETA_X5_V5
    activos = []
    for carpeta in sorted(p for p in hipotesis.iterdir() if p.is_dir()):
        n = sum(1 for f in carpeta.iterdir() if _ARCHIVO.match(f.name))
        if not n:
            continue
        try:
            memoria = json.loads((destino / carpeta.name / 'memoria.json').read_text(encoding='utf-8'))
        except FileNotFoundError:
            memoria = {}                              # sin memoria todavía: nunca ha tenido un análisis
        analizadas = {h: d['analisis']['fecha'] for h, d in (memoria.get('hipotesis') or {}).items()
                      if (d.get('analisis') or {}).get('fecha')}
        ultima = max(analizadas, key=lambda h: int(h[1:]), default=None)
        activos.append(Activo(carpeta.name, n, ultima is not None and ultima == (memoria.get('mejor') or {}).get('hipotesis'),
                              datetime.fromisoformat(analizadas[ultima]) if ultima else NUNCA))
    return activos


def empatados(activos: list) -> list:
    minimo = min(a.hipotesis for a in activos)
    return [a for a in activos if a.hipotesis == minimo]


def elegir(activos: list) -> str:
    grupo = empatados(activos)
    grupo = [a for a in grupo if a.subiendo] or grupo
    return min(grupo, key=lambda a: (a.ultimo, a.nombre)).nombre


def proximo(en_curso=None, hipotesis=None, destino=None):
    """El activo del ciclo siguiente, o None si todavía no se sabe: `en_curso` está corriendo su hipótesis y aun así sigue en el
    empate, así que depende de cómo le vaya."""
    activos = leer(hipotesis, destino)
    if not activos or any(a.nombre == en_curso for a in empatados(activos)):
        return None
    return elegir(activos)


def _main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Qué activo sigue.')
    ap.add_argument('--detalle', action='store_true')
    a = ap.parse_args(argv)
    activos = leer()
    if a.detalle:
        for x in sorted(activos, key=lambda x: (x.hipotesis, x.nombre)):
            print(f'  {x.nombre:7} {x.hipotesis:3} hipótesis, subiendo: {"sí" if x.subiendo else "no"}, '
                  f'último análisis: {x.ultimo:%Y-%m-%d %H:%M}')
    print(elegir(activos))
    return 0


if __name__ == '__main__':
    sys.exit(_main())
