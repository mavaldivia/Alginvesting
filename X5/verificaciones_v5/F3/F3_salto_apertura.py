"""[X5V5-F3] Cuánto pesa el salto en la apertura en las acciones.

El simulador llena las OE que quedan en o sobre la apertura de una vela todas al precio de la más baja de ellas
(`Simulador._llenar_oe`). El bróker llena un buy limit a la apertura, que es igual o más barata. Para cada compra de H000
(solo aprendizaje) se busca la apertura de la vela en la que se llenó y, si el soporte estaba en o sobre ella, se mide
cuánto más cara salió la compra del simulador que lo que habría pagado el bróker.

Uso: python X5/verificaciones_v5/F3/F3_salto_apertura.py [ACTIVO ...]
"""
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / 'scripts'))
import config as gc  # noqa: E402
import X5V5_activos as activos  # noqa: E402

ACCIONES = ['GOOGL', 'NVDA', 'AMZN', 'MSFT']


def medir(activo: str, hipotesis: str = 'H000') -> dict:
    ficha = activos.ficha_de(activo)
    corte = pd.Timestamp(ficha.reservado_desde)
    ev = pd.read_parquet(RAIZ / 'resources' / 'x5' / 'v5' / activo / hipotesis / 'eventos.parquet')
    compras = ev[(ev['evento'] == 'compra') & (ev['ts'] < corte)].copy()
    m1 = pd.read_parquet(gc.CARPETA_DATA_MINUTO / f'{activo}.parquet', columns=['DateTime', 'Open']).set_index('DateTime')['Open']
    h1 = pd.read_parquet(gc.CARPETA_DATA / f'{activo}.parquet', columns=['DateTime', 'Open']).set_index('DateTime')['Open']
    # La vela donde se llenó: minuto si existe en M1 (el simulador usa minutos cuando el orden dentro de la hora importa), si no la hora.
    compras['apertura'] = compras['ts'].map(m1).fillna(compras['ts'].map(h1))
    sin_vela = int(compras['apertura'].isna().sum())
    compras = compras.dropna(subset=['apertura'])
    en_salto = compras['soporte'] >= compras['apertura'] - 1e-9
    unidades = float(gc.UNITS[activo]) * float(gc.MIN_LOTAJES[activo])
    sobre = (compras['precio'] - compras['apertura']).clip(lower=0)[en_salto]
    vf = pd.read_parquet(RAIZ / 'resources' / 'x5' / 'v5' / activo / hipotesis / 'curva.parquet')
    col = next(c for c in vf.columns if 'valor' in c.lower())
    vf = vf[vf.iloc[:, 0] < corte] if vf.columns[0].lower() in ('ts', 'datetime') else vf
    ganancia = float(vf[col].iloc[-1]) - 3000.0
    return {
        'activo': activo, 'compras': len(compras), 'sin_vela': sin_vela,
        'compras_en_salto': int(en_salto.sum()), 'pct_en_salto': round(100 * en_salto.mean(), 1),
        'dias_con_salto': int(compras.loc[en_salto, 'ts'].dt.normalize().nunique()),
        'sobreprecio_medio_usd': round(float(sobre.mean()), 3) if len(sobre) else 0.0,
        'sobreprecio_total_usd': round(float(sobre.sum()) * unidades, 1),
        'ganancia_aprendizaje_usd': round(ganancia, 1),
    }


if __name__ == '__main__':
    filas = [medir(a) for a in (sys.argv[1:] or ACCIONES)]
    print(pd.DataFrame(filas).to_string(index=False))
