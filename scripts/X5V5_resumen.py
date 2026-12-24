"""
X5V5_resumen.py

Resumen persistente para el celular y regla de avisos del loop de X5 v5 (`[X5V5-D3]`).

    caffeinate -i python scripts/X5V5_resumen.py --activo BTCUSD

Lo corre la sesión del loop al cerrar cada iteración (tras `X5V5_memoria.py analizar`). Hace dos cosas, solo con lo que ya
está en `memoria.json`:

  1. Reescribe `resources/x5/v5/{ACTIVO}/resumen.md` (la plantilla breve del apartado 7 del encargo: activo, estado, fecha
     simulada alcanzada, mejor contra H000, qué se aprendió y qué sigue). Es el resumen que queda
     accesible aunque no lleguen avisos al celular.
  2. Dice qué hay que avisar, una línea por aviso (`mejor`, `salto` o `resumen`), para que la sesión la mande con el aviso
     de Claude Code. Cada aviso sale una sola vez: lo ya avisado queda en `resumen_estado.json` y un corte o una repetición
     no lo duplican.

Reglas (las dos perillas están en la ficha del activo, `X5V5_activos`):
  - `mejor`: la mejor de la memoria cambió desde el último aviso y la nueva es una hipótesis analizada desde entonces. Si su
    valor final sube al menos `umbral_aviso_usd` sobre el de la mejor anterior, el aviso es de tipo `salto`. Si la mejor
    cambió porque se cambió el criterio o los pesos (`recalcular`), sin hipótesis nueva, no se avisa: solo se anota (`[X5V5-G2]`).
  - `resumen`: pasaron `resumen_cada` iteraciones analizadas desde el último resumen avisado.
La primera vez que corre para un activo no hay "último aviso": anota dónde está la memoria y no avisa nada, para que lo que
ya existía no cuente como novedad.
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import NamedTuple

import config as gc
import X5V5_activos as activos
import X5V5_memoria as mem

NOMBRE_RESUMEN = 'resumen.md'
NOMBRE_ESTADO = 'resumen_estado.json'
LARGO_AVISO = 200   # tope de la notificación al celular (`PushNotification`: una línea, menos de 200 caracteres, sin markdown)


class Aviso(NamedTuple):
    tipo: str    # 'mejor', 'salto' o 'resumen'
    texto: str


class Resultado(NamedTuple):
    texto: str   # contenido de resumen.md
    avisos: list


# ─── Formato (miles con punto y decimales con coma) ─────────────────────────────────────────────

def _num(x: float, dec: int = 0) -> str:
    return f'{x:,.{dec}f}'.replace(',', '_').replace('.', ',').replace('_', '.')


def _usd(x: float) -> str:
    return f'{_num(x)} USD'


def _pct(x: float) -> str:
    return f'{_num(x * 100, 1)} %'


def _recortar(texto: str, largo: int) -> str:
    texto = ' '.join(texto.split())
    return texto if len(texto) <= largo else texto[:largo - 1].rstrip() + '…'


# ─── Estado de lo avisado ──────────────────────────────────────────────────────────────────────

def _ruta_estado(activo: str, destino: Path) -> Path:
    return Path(destino) / activo / NOMBRE_ESTADO


def _leer_estado(activo: str, destino: Path) -> dict | None:
    ruta = _ruta_estado(activo, destino)
    return json.loads(ruta.read_text(encoding='utf-8')) if ruta.exists() else None


def _escribir(ruta: Path, contenido: str) -> None:
    tmp = ruta.with_name(ruta.name + '.tmp')
    tmp.write_text(contenido, encoding='utf-8')
    os.replace(tmp, ruta)


# ─── Contenido ───────────────────────────────────────────────────────────────────────────────────

def _analizadas(m: dict, con_retiradas: bool = False) -> list:
    """Ids de las hipótesis cuya iteración quedó cerrada, de la más antigua a la más nueva. Sin las retiradas
    (`[X5V5-F10b]`), salvo para contar iteraciones: una retirada igual cerró la suya."""
    return sorted((h for h, e in m['hipotesis'].items() if e['paso'] == 'analizada' and (con_retiradas or not e.get('retirada'))),
                  key=lambda h: m['hipotesis'][h]['analisis']['fecha'])


def _metricas(m: dict, h: str) -> dict | None:
    return ((m['hipotesis'].get(h) or {}).get('corrida') or {}).get('metricas')


def _linea_mejor(m: dict, h: str, h0: str = 'H000') -> str:
    x, base = _metricas(m, h), _metricas(m, h0)
    texto = f'{h}: valor final {_usd(x["valor_final"])}, peor caída {_pct(x["peor_caida"])}, puntaje {_num(x["puntaje"], 2)}'
    if base and h != h0:
        dif = x['valor_final'] - base['valor_final']
        texto += (f'. Contra {h0}: {"+" if dif >= 0 else "-"}{_usd(abs(dif))} de valor final y '
                  f'{_num(abs(x["peor_caida"] - base["peor_caida"]) * 100, 1)} puntos '
                  f'{"menos" if x["peor_caida"] <= base["peor_caida"] else "más"} de caída')
    return texto


def _corto(m: dict, h: str) -> str:
    x = _metricas(m, h)
    return f'{h} {_usd(x["valor_final"])}, caída {_pct(x["peor_caida"])}'


def _resumen_md(m: dict, siguiente: str, n: int) -> str:
    activo = m['activo']
    ahora = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    mejor = m['mejor']['hipotesis'] if m['mejor'] else None
    ultimas = _analizadas(m)
    l = [f'# {activo}: resumen del loop', '',
         f'Actualizado el {ahora}. Criterio v{m["criterio"]}, de principio a fin'
         + (f' (hasta {_metricas(m, mejor)["hasta"][:10]}).' if mejor else '.'), '',
         f'- Estado: {n} iteraciones cerradas, {len(m["errores"])} {"error técnico" if len(m["errores"]) == 1 else "errores técnicos"}. Sigue: {siguiente}.']
    if mejor:
        l.append(f'- Mejor: {_linea_mejor(m, mejor)}.')
    else:
        l.append('- Mejor: ninguna todavía.')
    if ultimas:
        u = m['hipotesis'][ultimas[-1]]
        l += ['', f'## Última iteración: {ultimas[-1]}', '', f'Qué cambió: {u["cambio"]}', '',
              f'Qué pasó: {u["analisis"]["que_paso"]}', '', f'Qué se aprendió: {u["analisis"]["aprendizaje"]}']
        if u['analisis'].get('sigue'):
            l += ['', f'Qué sigue: {u["analisis"]["sigue"]}']
    l += ['', '## Historial', '', '| Hipótesis | Puntaje | Valor final | Peor caída | Qué cambió |', '|---|---|---|---|---|']
    for h, e in sorted(m['hipotesis'].items()):
        if e.get('retirada') or e.get('descartada'):   # el historial son las que siguen en el mapa (las 8 mejores, `[X5V5-F13]`)
            continue
        x = _metricas(m, h)
        cifras = (f'{_num(x["puntaje"], 2)} | {_usd(x["valor_final"])} | {_pct(x["peor_caida"])}' if x else '- | - | -')
        l.append(f'| {h}{" (mejor)" if h == mejor else ""} | {cifras} | {_recortar(e["cambio"], 120)} |')
    return '\n'.join(l) + '\n'


def _sigue_en(m: dict, h: str | None) -> str | None:
    """La hipótesis en que sigue `h` si se retiró por repetida (la que queda, tras seguir la cadena), o `h` si no."""
    visto = set()
    while h is not None and h not in visto:
        visto.add(h)
        q = ((m['hipotesis'].get(h) or {}).get('retirada') or {}).get('repetida_de')
        if not q:
            break
        h = q
    return h


def _aviso_mejor(m: dict, estado: dict, ficha: activos.Ficha) -> Aviso | None:
    mejor = m['mejor']['hipotesis'] if m['mejor'] else None
    if mejor is None or mejor == estado['mejor']:
        return None
    # Un estado de antes de `vistas` no sabe qué se vio: ahí vale la regla de antes (avisa si cambió la mejor), una sola vez.
    if mejor in estado.get('vistas', ()):
        return None
    if _sigue_en(m, estado['mejor']) == mejor:   # la anterior se retiró por repetida de esta (`[X5V5-F12]`): es el mismo punto
        return None
    x = _metricas(m, mejor)
    antes = _metricas(m, estado['mejor']) if estado['mejor'] else None
    sube = x['valor_final'] - estado['valor_final_mejor'] if estado['valor_final_mejor'] is not None else 0.0
    salto = antes is not None and sube >= ficha.umbral_aviso_usd
    texto = f'{m["activo"]}: {mejor} es la nueva mejor. {_corto(m, mejor)}'
    if antes:
        texto += f' (antes {_corto(m, estado["mejor"])}).'
    if salto:
        texto = f'Salto en {texto}'
    return Aviso('salto' if salto else 'mejor', _recortar(texto, LARGO_AVISO))


def _aviso_resumen(m: dict, estado: dict, ficha: activos.Ficha, n: int, siguiente: str) -> Aviso | None:
    if n - estado['resumen_n'] < ficha.resumen_cada:
        return None
    mejor = m['mejor']['hipotesis'] if m['mejor'] else None
    texto = f'{m["activo"]}: {n - estado["resumen_n"]} iteraciones más, {n} en total. '
    texto += f'Mejor {_corto(m, mejor)}' if mejor else 'Todavía no hay mejor'
    base = _metricas(m, 'H000')
    if mejor and mejor != 'H000' and base:
        texto += f' (H000: {_usd(base["valor_final"])}, {_pct(base["peor_caida"])})'
    texto += f'. Sigue {siguiente}.' if siguiente else '.'
    return Aviso('resumen', _recortar(texto, LARGO_AVISO))


def armar(activo: str, destino: Path = gc.CARPETA_X5_V5, siguiente: str | None = None) -> Resultado:
    """Reescribe `resumen.md` y devuelve qué avisar. `siguiente` es lo que dice `X5V5_memoria` (formular, correr o analizar)."""
    m = mem.abrir(activo, destino)
    ficha = activos.ficha_de(activo)
    vistas = _analizadas(m, con_retiradas=True)
    n = len(vistas)
    mejor = m['mejor']['hipotesis'] if m['mejor'] else None
    estado = _leer_estado(activo, destino)
    avisos = []
    if estado is None:
        estado = {'resumen_n': n, 'mejor': mejor, 'valor_final_mejor': _metricas(m, mejor)['valor_final'] if mejor else None}
    else:
        for a in (_aviso_mejor(m, estado, ficha), _aviso_resumen(m, estado, ficha, n, siguiente or '')):
            if a:
                avisos.append(a)
        if mejor:   # sin aviso (cambio de criterio o de pesos) la mejor igual queda anotada como la de partida
            estado['mejor'], estado['valor_final_mejor'] = mejor, _metricas(m, mejor)['valor_final']
        if any(a.tipo == 'resumen' for a in avisos):
            estado['resumen_n'] = n
    estado['vistas'] = vistas
    texto = _resumen_md(m, siguiente or 'formular la siguiente', n)
    carpeta = Path(destino) / activo
    _escribir(carpeta / NOMBRE_RESUMEN, texto)
    _escribir(_ruta_estado(activo, destino), json.dumps(estado, indent=2, ensure_ascii=False) + '\n')
    return Resultado(texto, avisos)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Resumen para el celular y avisos pendientes de un activo.')
    ap.add_argument('--activo', default='BTCUSD')
    ap.add_argument('--destino', type=Path, default=gc.CARPETA_X5_V5)
    ap.add_argument('--hipotesis', type=Path, default=gc.CARPETA_X5_V5_HIPOTESIS, help='carpeta de los archivos de hipótesis')
    a = ap.parse_args(argv)
    try:
        r = mem.reanudar(a.activo, a.destino, a.hipotesis)
        res = armar(a.activo, a.destino, f'{r.siguiente} {r.hipotesis}')
    except (mem.MemoriaCorrupta, KeyError, FileNotFoundError) as e:
        print(f'No se pudo armar el resumen de {a.activo}: {e}', file=sys.stderr)
        return 1
    print(f'Resumen en {Path(a.destino) / a.activo / NOMBRE_RESUMEN}')
    if not res.avisos:
        print('Nada que avisar.')
    for av in res.avisos:
        print(f'AVISO [{av.tipo}]: {av.texto}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
