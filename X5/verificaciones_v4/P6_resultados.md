# `[X5V4-P6]` Demo contra simulador, en los mismos días (BTCUSD, 2026-12-12)

Análisis: `caffeinate -i python X5/verificaciones_v4/21_p6_demo_vs_simulador.py` (menos de 2 minutos; detalle por compra en `resources/x5/p6/demo_p2_20261208_1519_BTCUSD.csv`).
Datos: zip `demo_p2_20261208_1519.zip` (BTCUSD, de 2026-12-05 01:00 a 2026-12-08 18:00 UTC, capital inicial 3.010,38), con `Data/` y `Data_minuto/` al día en el Mac. Al simulador (`X4_v4_recolector`) se le dieron los soportes de cada reemplazo (`cambios_BTCUSD.jsonl`), `A` 3, `factor_B` 1,5, pérdida máxima 250, lote 0,01 y el tope que tenía X1 en cada tramo (0,85, y 0,20 entre las 16:42 y las 18:49 del 2026-12-07). Spread 0.

## Lo que se quería saber

En menos de 4 días de demo hubo 68 ventas (42 el primer día) y el simulador promedia unas 3 al día. Había que ver si eso era el mercado o una diferencia entre el simulador y el robot.

## Resultado

| | Demo | Simulador |
|---|---|---|
| Compras | 69 | 71 |
| Ventas | 67 | 69 |
| USD cerrados | +193,22 | +220,52 |
| Órdenes Abiertas (OA) máximas | 7 | 6 |

Por día (UTC):

| Día | Ventas demo | Ventas simulador | USD demo | USD simulador |
|---|---|---|---|---|
| 2026-12-05 | 42 | 41 | 107,04 | 122,68 |
| 2026-12-06 | 10 | 11 | 33,00 | 33,55 |
| 2026-12-07 | 10 | 11 | 40,31 | 47,17 |
| 2026-12-08 | 5 | 6 | 12,87 | 17,12 |

El simulador también hace 41 ventas el primer día. Las 42 de la demo no eran un defecto del robot ni del simulador: ese día el mercado se movió así y las dos cuentas lo operaron igual.

## Qué pasa con las compras

- 61 compras se emparejan (mismo soporte, con ±100 USD y ±2 h). Solo en la demo quedan 8; solo en el simulador, 10.
- Las 10 del simulador sin pareja abren justo en una hora en punto (01:00, 04:00, 10:00, 12:00...). El simulador cambia de soportes al inicio de cada hora y la demo cada unos 15 minutos; es la diferencia de cadencia que ya se sabía.
- Las 8 de la demo sin pareja abren a minutos sueltos (01:54, 02:30, 05:52...) y casi todas el 2026-12-05. No las revisé una por una; con soportes que cambian cada 15 minutos en la demo y cada hora en el simulador, es lo esperable.
- Precio de compra de la demo menos el soporte (`P0` del comentario de la orden), en 70 compras: +4,48 USD en 51 (un spread de 448 puntos), +13,44 en 9 (tres spreads, 1344 puntos) y el resto con saltos (el mayor, -123,27). El simulador compra en el soporte, con spread 0. Con lote 0,01 son unos 3,5 USD en las 70 compras, cerca del 13 % de la diferencia de ganancia.
- Swap y comisión en `deals.csv`: 0 en las 67 ventas, igual que en el simulador.

## Dónde sí hay diferencia

En las 59 ventas que cierran los dos, la demo gana menos: 2,89 USD por venta contra 3,29 del simulador (en 44 de las 59, el 75 %). Casi todo sale del cierre, no de la compra: el precio de apertura difiere +2 USD en promedio y el de cierre -38 USD (mediana -12). La suma de esa diferencia es -23,6 USD en 4 días, 12 % de lo cerrado.

Mi lectura, sin probarla: el simulador mueve el trailing stop con el máximo de la vela y el robot lo mueve en cada vuelta de su loop, así que el SL de la demo va un poco más abajo y cierra antes. Para comprobarlo habría que comparar, con ticks, hasta dónde subió el precio en cada venta.

Equity (solo hay 16 h, del 2026-12-08 02:00 al 18:00): la demo cambia +8,50 USD y el simulador +17,92. Diferencia final +9,42 y peor diferencia 9,90, un 0,3 % del capital.

## Causas de la diferencia de ganancia (primera mirada, 2026-12-12)

Dos fuentes, medidas con el M1 (`Data_minuto/`) y `deals.csv`:

1. **Spread al comprar** (arriba): unos 3,5 USD de los 23,6.
2. **Trailing stop**: en cada venta con ganancia se calculó el stop ideal, máximo M1 mientras la OA estuvo abierta menos `B/L` (150 USD de precio), y se comparó con el precio al que cerró la demo. En 64 de 68 el cierre de la demo quedó bajo ese stop (94 %): media 65 USD de precio, mediana 19 (0,65 y 0,19 USD con lote 0,01). Es mayor en las OA de menos de 5 minutos (media 132, mediana 33), las de subida más rápida. Hay que leerlo con cuidado: el máximo del minuto de la compra puede ser anterior a la compra, y eso agranda ese tramo.

Lo que dice el código: `trailing_stop` de X1 sube el stop a `bid del momento - B/L`, así que va tan atrás como el tiempo que pasa entre dos vueltas del loop (más lo que tarda MT5 en confirmar el cambio) multiplicado por la velocidad del precio. El simulador pone el stop con el máximo de la hora o del minuto, como si el robot lo viera siempre. El loop no duerme mientras hay un trailing activo (`TS` = 0,01 s), así que el atraso viene del tiempo de cada vuelta, que no medí. El `chequeo.txt` del zip anota 3.852 avisos de MT5 sin responder, que apuntan a lo mismo.

Sin probar. Para probarlo hacen falta los ticks de esos días: `Data_ticks/BTCUSD.parquet` en el Mac llega hasta 2026-12-01 09:49 y la demo corrió del 2026-12-05 al 2026-12-08. Con ticks se repite cada venta con un atraso fijo (0,1; 0,5; 1; 2 s) y se ve cuál reproduce el cierre de la demo.

## Veredicto

El simulador opera como la demo en estos días: mismo número de ventas por día (dentro de 1), OA parecidas (7 contra 6) y una ganancia 14 % mayor, que baja a 12 % en las ventas emparejadas. No hay una diferencia de lógica que cambie las conclusiones del control de riesgo (tope de OA y zonas de `[X5V4-P3]` y `[X5V4-P7]`): el riesgo depende de cuántas OA se acumulan, y eso coincide.

Lo que sí hay que tener presente: el simulador sobreestima la ganancia de la demo en torno a un 12 a 14 %, al parecer por el trailing stop. No se corrige ahora (el objetivo es no quemar la cuenta, no el nivel exacto de ganancia).

## Límites

- Son 3,7 días, con un primer día muy movido. Con más semanas de demo (zip nuevo en `resources/x1/entrega/`) se repite el script sin cambios.
- No se probó con ticks la explicación del trailing stop.
- X1 estuvo apagado del 2026-12-07 15:49 al 22:09 (hora del PC) y el bróker siguió con sus OE y stops; el simulador no lo distingue. Dos de las compras solo del simulador (21:00 y 23:00 UTC del 2026-12-07) caen dentro de esa ventana; no lo comprobé como causa.
