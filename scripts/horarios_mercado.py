"""
Registro de horarios de mercado por activo (`[X5V5-F11]`).

Dos cosas para ir entendiendo cuándo funciona cada activo:

  registrar(valor)   Una foto del estado del mercado, agregada como una línea a
                     resources/x0/horarios/{VALOR}.jsonl. La llama X0 en cada ciclo, bajo
                     mt5_lock, así que corre en Windows (necesita MetaTrader5).

  linea_base()       El horario real de cada activo según las velas H1 que ya están en Data/
                     (sin MetaTrader5): por día de la semana y hora de la zona del mercado, qué
                     fracción de los días tuvo vela, y qué días de semana no tuvieron ninguna
                     (feriados) o tuvieron menos horas que lo normal (cierres anticipados).
                     Queda en resources/x0/horarios/linea_base.json.

    python scripts/horarios_mercado.py base [--activo TSLA]
"""

import argparse
import datetime
import json

import pandas as pd

from config import CARPETA_DATA, CARPETA_HORARIOS, VALORES

ZONA_NUEVA_YORK = 'America/New_York'


def foto(valor, mt5, ms):
    """Estado de `valor` ahora. `mt5` y `ms` (market_status) se pasan para poder probarla sin bróker."""
    ahora_ny = ms.ahora_nueva_york()
    ahora_utc = ahora_ny.astimezone(datetime.timezone.utc)
    servidor = ms._servidor_ahora()
    info = mt5.symbol_info(valor)
    tick = mt5.symbol_info_tick(valor)
    cambio = ms.proximo_cambio(valor, ms.estado_mercado(valor, ahora_ny), ahora_ny)

    return {
        'utc': ahora_utc.strftime('%Y-%m-%dT%H:%M:%SZ'),
        'nueva_york': ahora_ny.strftime('%Y-%m-%dT%H:%M:%S%z'),
        # Los timestamps de MT5 vienen en hora del servidor del bróker, no en UTC: la diferencia
        # con el reloj del sistema es el offset del servidor (cambia con el horario de verano).
        'servidor_ts': servidor,
        'offset_servidor_h': round((servidor - ahora_utc.timestamp()) / 3600, 2) if servidor else None,
        'estado': ms.estado_mercado(valor, ahora_ny),
        'trade_mode': info.trade_mode if info is not None else None,
        'ultimo_tick_ts': tick.time if tick is not None else None,
        'edad_tick_s': servidor - tick.time if (tick is not None and servidor) else None,
        'proximo_estado': cambio[1] if cambio else None,
        'proximo_cambio_ny': cambio[0].strftime('%Y-%m-%dT%H:%M:%S%z') if cambio else None,
    }


def registrar(valor):
    import MetaTrader5 as mt5
    import market_status as ms  # se importa acá: trae X1_trading y MetaTrader5

    if not mt5.initialize():
        raise RuntimeError(f'MT5 initialize() falló: {mt5.last_error()}')
    try:
        # _servidor_ahora() mira el tick de todos los VALORES
        for v in VALORES:
            mt5.symbol_select(v, True)
        linea = foto(valor, mt5, ms)
    finally:
        mt5.shutdown()

    CARPETA_HORARIOS.mkdir(parents=True, exist_ok=True)
    with open(CARPETA_HORARIOS / f'{valor}.jsonl', 'a', encoding='utf-8') as f:
        f.write(json.dumps(linea) + '\n')
    return linea


def linea_base_activo(df, zona=ZONA_NUEVA_YORK):
    """Horario observado en las velas H1 de un activo. `df` trae `DateTime` en UTC, sin zona."""
    local = df['DateTime'].dt.tz_localize('UTC').dt.tz_convert(zona)
    velas = pd.DataFrame({'dia': local.dt.date, 'dsem': local.dt.weekday, 'hora': local.dt.hour})
    dias = velas.drop_duplicates('dia')[['dia', 'dsem']]
    dias_por_dsem = dias.groupby('dsem').size()

    # fracción de los días de cada día de la semana que tuvo vela en cada hora local
    cuenta = velas.groupby(['dsem', 'hora']).size()
    por_dia_y_hora = {}
    for (dsem, hora), n in cuenta.items():
        por_dia_y_hora.setdefault(int(dsem), {})[int(hora)] = round(n / int(dias_por_dsem[dsem]), 3)

    horas_por_dia = velas.groupby('dia').size()
    habitual = int(horas_por_dia.median())

    # días de semana (lun a vie) dentro del rango sin ninguna vela: feriados o sin datos
    rango = pd.date_range(dias['dia'].min(), dias['dia'].max(), freq='B').date
    sin_vela = [d.isoformat() for d in rango if d not in set(dias['dia'])]
    # días con velas pero bastante menos horas que lo habitual: cierres anticipados o cortes del bróker
    cortos = {d.isoformat(): int(n) for d, n in horas_por_dia.items()
              if n <= habitual - 2 and d.weekday() < 5}

    return {
        'zona': zona,
        'desde': str(dias['dia'].min()),
        'hasta': str(dias['dia'].max()),
        'velas_h1': int(len(df)),
        'horas_por_dia_habitual': habitual,
        'fraccion_de_dias_con_vela': dict(sorted(por_dia_y_hora.items())),
        'dias_de_semana_sin_vela': sin_vela,
        'dias_con_menos_horas': cortos,
    }


def linea_base(valores=None):
    valores = valores or VALORES
    salida = {}
    for valor in valores:
        parquet = CARPETA_DATA / f'{valor}.parquet'
        if parquet.exists():
            salida[valor] = linea_base_activo(pd.read_parquet(parquet, columns=['DateTime']))

    CARPETA_HORARIOS.mkdir(parents=True, exist_ok=True)
    ruta = CARPETA_HORARIOS / 'linea_base.json'
    previo = json.loads(ruta.read_text(encoding='utf-8')) if ruta.exists() else {}
    previo.update(salida)
    ruta.write_text(json.dumps(previo, ensure_ascii=False, indent=1), encoding='utf-8')
    return salida


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('comando', choices=['base'])
    ap.add_argument('--activo', action='append')
    args = ap.parse_args()
    for valor, d in linea_base(args.activo).items():
        print(f"{valor:<8} {d['desde']} a {d['hasta']}  habitual {d['horas_por_dia_habitual']} h/día  "
              f"sin vela {len(d['dias_de_semana_sin_vela'])} días  con menos horas {len(d['dias_con_menos_horas'])} días")
    print(f'-> {CARPETA_HORARIOS / "linea_base.json"}')
