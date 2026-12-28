# [X5V5-O1] Historia de X2 para BTCUSD: fuentes (aprobado y construido el 2026-12-28)

## Qué quiero

Que una hipótesis pueda usar cada métrica de X2 desde 2022. Hoy `x2_history.json` parte el 2026-06-25.

## Fuentes, contrastadas con el X2 real (unos 140 días)

El valor del día `d − 1` de la fuente es el que mejor calza con lo que X2 anotó el día `d`, salvo `fear_greed`, que calza con el mismo día.

| Columna | Fuente | Calce medido | Tolerancia propuesta (p90) |
|---|---|---|---|
| `x2_fear_greed` | alternative.me `fng/?limit=0` (desde 2018) | 136 de 139 días iguales | 95 % de días iguales |
| `x2_mcap` | CoinMetrics community, `CapMrktCurUSD` | error mediano 0,47 %, p90 1,7 % | 2 % |
| `x2_supply_ratio` | CoinMetrics, `SplyCur` / 21 millones | error mediano 0,001 % | 0,01 % |
| `x2_momentum_7d` | velas H1 de `Data/` | diferencia mediana 0,7 puntos, p90 1,95 | 2 puntos |
| `x2_momentum_30d` | velas H1 de `Data/` | diferencia mediana 0,8 puntos, p90 1,95 | 2 puntos |
| `x2_vol_mcap` | volumen de Yahoo (`BTC-USD`) / `mcap` | error mediano 6 %, p90 35 %, correlación 0,87 | correlación >= 0,8 |
| `x2_hash` | CoinMetrics, `HashRate` (TH/s) | no se puede contrastar | ninguna |

- `vol_mcap` no calza fino porque X2 toma el volumen de las últimas 24 horas a la hora en que corre, y la historia solo tiene días cerrados. El volumen de CoinMetrics (`volume_reported_spot_usd_1d`) se descarta: error mediano 74 %.
- `hash` en X2 está pegado: tiene un único valor (2,44e20) en todo el historial, porque el campo de Yahoo no se actualiza. La historia reconstruida será el hash real, distinto de lo que X2 ha guardado.
- blockchain.com se descarta: respondió 503 en 3 de 4 consultas.

## Fecha de publicación

Ninguna fuente entrega cuándo publicó cada dato. Regla: el valor del día `d` se usa desde `d + 1`, igual que X2 en `X5V5_estado.py`. CoinMetrics puede revisar valores pasados, así que la historia se guarda una vez y no se reescribe.

## Construcción

1. `scripts/X5V5_x2_historia.py`: descarga y guarda `resources/x2/historia_BTCUSD.parquet` (una fila por día, sin los momentum, que `X5V5_estado.py` calcula desde las velas H1).
2. `scripts/X5V5_estado.py`: agrega las 7 columnas, cada una con su antigüedad (`..._dias`). Las columnas `x2_score*` siguen saliendo del X2 real.
3. Pruebas: tolerancias de la tabla y que cambiar un dato posterior a `t` no cambie nada anterior.
