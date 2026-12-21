"""
ticks_mejor.py (`[X5V5-D4]`)

¿La mejor hipótesis de BTCUSD se sostiene contra ticks? Corre hipótesis ya guardadas, con el motor de minutos (como las
corre el loop) y con el de ticks (`X5V5_ticks.MotorSobreTicks`), mes a mes dentro de los ticks (desde 2026-01-01) y antes
del tramo reservado. A diferencia de `X5V5_ticks.comparar`, respeta el `Reloj` de la hipótesis, porque las hipótesis de
H015 en adelante regeneran sus niveles solo cuando el reloj lo dice. `MotorSobreTicks.correr_ticks` llama a la política
sin pasar por el reloj (se escribió antes de `[X5V5-A6]`), así que con una política que espera `actualiza` nunca recibe
niveles y no opera. Aquí el reloj se aplica desde una envoltura de la política (`con_reloj`, la misma lógica de
`Motor._politica`) y se valida contra el motor de minutos con su reloj propio: tienen que dar lo mismo. No abre `reservado/` ni mira precios
desde el 2026-06-19 (`X5V5_ticks.periodos` corta ahí).

Uso (desde la raíz del proyecto):
    caffeinate -i python X5/verificaciones_v5/D4/ticks_mejor.py --desde 2026-01 --hasta 2026-06
"""

import argparse
import sys
import time
from dataclasses import replace
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / 'scripts'))

import X4_v4_recolector as r  # noqa: E402
import X5V5_correr as correr  # noqa: E402
import X5V5_hipotesis as hip  # noqa: E402
import X5V5_motor as motor  # noqa: E402
import X5V5_ticks as tk  # noqa: E402

# (nombre, hipótesis, valores de la combinación). La semilla 0 no desfasa la primera regeneración.
CASOS = [
    ('H019_piso50_95', 'H019', dict(n=40, a=3.0, factor_b=0.2, perdida_max=400.0, delta_h=120.0, d='piso50_95', semilla=0)),
    ('H015_plano_5d', 'H015', dict(n=40, a=3.0, factor_b=0.2, perdida_max=400.0, delta_h=120.0, d=None, semilla=0)),
    ('H000_referencia', 'H000', None),
]


def valores_de(cargada: hip.Cargada, v: dict | None) -> hip.Combinacion:
    if v is not None:
        return hip.Combinacion(**v)
    reglas = cargada.declaracion['reglas']
    return hip.Combinacion(n=reglas['n']['inicial'], a=reglas['a']['inicial'], factor_b=reglas['factor_b']['inicial'],
                           perdida_max=reglas['perdida_max']['inicial'], delta_h=reglas['delta_h']['inicial'],
                           d=None, semilla=reglas['d'].get('semilla'))


def con_reloj(politica, reloj: motor.Reloj):
    """Lo que hace `Motor._politica` con el reloj, como envoltura de la política: marca `actualiza`, descarta los niveles
    cuando no toca y anota la actualización."""
    def envuelta(estado):
        toca = reloj.toca(estado.ts)
        ajuste = politica(replace(estado, actualiza=toca))
        if ajuste is None or ajuste.niveles is None:
            return ajuste
        if not toca:
            return replace(ajuste, niveles=None)
        reloj.actualizar(estado.ts, ajuste.delta_h)
        return ajuste
    return envuelta


def armar(motor_cls, cargada, valores, datos: tk.Datos, ini: pd.Timestamp, envolver: bool = False):
    decl = hip.fijar(cargada.declaracion, valores)
    reglas = decl['reglas']
    params = r.construir_params(datos.activo, reglas['a']['inicial'], reglas['factor_b']['inicial'],
                                reglas['perdida_max']['inicial'], correr.tope_de(decl['nivel_riesgo']))
    reloj = motor.Reloj(reglas['delta_h']['inicial'])
    politica = hip.vigilar(hip.politica_de(cargada, valores), decl)
    if envolver:
        m = motor_cls([], params, datos.minutos, con_reloj(politica, reloj), None, None)
    else:
        m = motor_cls([], params, datos.minutos, politica, None, reloj)
    previo = datos.h1[(datos.h1.index >= pd.Timestamp(datos.ficha.inicio)) & (datos.h1.index < ini)]
    m.sembrar(float(previo['Close'].iloc[-1]), float(previo['Low'].min()), float(previo['High'].max()))
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--activo', default='BTCUSD')
    ap.add_argument('--desde', default='2026-01')
    ap.add_argument('--hasta', default='2026-06')
    ap.add_argument('--casos', default=','.join(n for n, _, _ in CASOS))
    ap.add_argument('--salida', type=Path, default=Path(__file__).parent / 'ticks_mejor.csv')
    args = ap.parse_args()
    datos = tk.Datos(args.activo)
    elegidos = [c for c in CASOS if c[0] in args.casos.split(',')]
    filas = []
    for mes, ini, fin in datos.periodos(args.desde, args.hasta):
        fechas, bid = datos.ticks(ini, fin)
        velas = datos.h1[(datos.h1.index >= ini) & (datos.h1.index < fin)]
        for nombre, id_, v in elegidos:
            cargada = hip.cargar(args.activo, id_)
            valores = valores_de(cargada, v)
            fila = {'mes': mes, 'caso': nombre, 'velas': len(velas), 'ticks': len(bid)}
            for modo, f in (('minutos', lambda: armar(motor.Motor, cargada, valores, datos, ini).correr(velas)),
                            ('minutos_envuelto', lambda: armar(motor.Motor, cargada, valores, datos, ini, True
                                                               ).correr(velas)),
                            ('ticks', lambda: armar(tk.MotorSobreTicks, cargada, valores, datos, ini, True
                                                    ).correr_ticks(velas, fechas, bid))):
                t0 = time.time()
                res = f()
                fila.update({f'resultado_{modo}': res['resultado_usd'], f'max_oa_{modo}': res['max_oa'],
                             f'cerradas_{modo}': int(res['operaciones']['ts_cierre'].notna().sum()),
                             f'quemada_{modo}': res['ts_quemado'] is not None, f'seg_{modo}': round(time.time() - t0)})
            filas.append(fila)
            igual = abs(fila['resultado_minutos'] - fila['resultado_minutos_envuelto']) < 1e-6
            print(f'  {mes} {nombre:<16} {"envoltura igual" if igual else "ENVOLTURA DISTINTA"}  minutos {fila["resultado_minutos"]:>9.1f}  ticks {fila["resultado_ticks"]:>9.1f}  '
                  f'dif {fila["resultado_minutos"] - fila["resultado_ticks"]:>+8.1f}  cerradas {fila["cerradas_minutos"]}/'
                  f'{fila["cerradas_ticks"]}  ({fila["seg_minutos"]} s y {fila["seg_ticks"]} s)', flush=True)
            pd.DataFrame(filas).to_csv(args.salida, index=False)
    t = pd.DataFrame(filas)
    t['dif'] = t['resultado_minutos'] - t['resultado_ticks']
    total = t.groupby('caso')[['resultado_minutos', 'resultado_ticks', 'dif']].sum().round(1)
    print('\nSuma de los meses (USD)')
    print(total.to_string())
    print('\nOrden por resultado (1 = mejor)')
    orden = pd.DataFrame({'minutos': total['resultado_minutos'].rank(ascending=False).astype(int),
                          'ticks': total['resultado_ticks'].rank(ascending=False).astype(int)})
    print(orden.to_string())


if __name__ == '__main__':
    main()
