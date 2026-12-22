# X5V5-F2: reloj por sesión para TSLA y las otras acciones

Actualizado el 2026-12-22. Es el documento de entrada para `/egm draft` y `/egm review` del ítem `[X5V5-F2]`.

## Qué quiero

Que las acciones (TSLA, GOOGL, NVDA, AMZN, MSFT) entren al loop con su propio ciclo de hipótesis, igual que BTCUSD y ETHUSD, y que las actualizaciones de niveles caigan solo cuando hay mercado abierto. Cada activo formula sus hipótesis por separado: H000 es la receta de la demo y de H001 en adelante sale de leer los números de ese activo.

## Qué encontré en los datos

Las velas H1 de `Data/` están en UTC, no en hora del bróker. En TSLA el volumen salta a las 13:00 en verano y a las 14:00 en invierno, que es la vela que contiene la apertura de Nueva York (9:30). Eso corrige un supuesto mío: las velas que parten a las 10:00 u 11:00 no son la apertura, son pre-market.

| Vela (UTC, invierno) | Volumen mediano | Spread mediano | Qué es |
|---|---|---|---|
| 11:00 a 13:00 | 900 a 2.200 | 15 | pre-market (desde las 6:00 NY) |
| 14:00 a 20:00 | 8.000 a 16.000 | 7 | sesión regular (9:30 a 16:00 NY) |
| 21:00 a 10:00 | 130 a 340 | 42 | noche, solo desde el 2026-12-07 |

Las nueve compras de TSLA de la demo (2026-12-15 al 2026-12-17) fueron todas dentro de la sesión regular; la más temprana a las 09:51 NY. Los cierres por stop sí ocurrieron fuera (04:44, 05:03 y 21:13 NY). Una OE puesta a las 13:52 NY fue eliminada por el bróker a las 16:00 NY (`session closed`). Eso calza con `market_status.py`: fuera de la sesión regular X1 solo puede cerrar posiciones.

GOOGL es distinto: en el aprendizaje solo trae velas de sesión regular (de las 13:00 o 14:00 UTC), sin pre-market.

## Qué pasaba antes

1. El reloj sumaba `Δ` horas a la hora prevista anterior. Con la apertura corrida una hora por el cambio de hora, el lunes actualizaba dos veces. En el aprendizaje de TSLA hay 1.118 días de mercado y 1.273 actualizaciones: 155 días con dos, 138 de ellos lunes.
2. Casi todas esas actualizaciones caían en pre-market, donde X1 no puede colocar buy limit.
3. El simulador trataba las velas de pre-market como operables: llenaba OE y ponía nuevas con precios en los que el bróker no deja operar. En TSLA son 3.876 velas desde 2022 (unas 3 o 4 por día). Con los datos del aprendizaje esto afectaba a TSLA, NVDA, AMZN y MSFT.

## Lo que se decidió (Mauricio, 2026-12-22)

**Opción A, reloj por sesión.** Para un activo con `opera: 'sesion'`, el reloj solo actualiza en la vela de apertura de cada día, la que contiene las 9:30 de Nueva York. `Δ` se sigue pidiendo en horas en la hipótesis y se cuenta en días calendario, redondeado hacia arriba y con mínimo de un día: 24 horas es cada sesión, 168 horas es una vez por semana, 36 horas es cada 2 días. La hora prevista es un día; la efectiva es la apertura del primer día de mercado desde ahí. Un feriado corre la actualización al día siguiente y la semana siguiente vuelve a su día.

**Opción 2 para las velas de fuera.** En una vela sin sesión regular el simulador no llena OE, no pone OE nuevas y no cancela ninguna. Los stops, los cierres por pérdida máxima y la subida del trailing stop siguen. Al abrir la sesión se ponen las OE que no se pudieron poner antes, y las que quedaron sobre el precio de apertura se llenan en el salto, como ya hacía el simulador.

El horario va en la ficha del activo (`sesion`: zona, apertura y cierre) y se propone en `alta` para los activos por sesión. La ficha de un activo 24/7 no lo trae, y las fichas guardadas antes se leen igual. El código está en `scripts/X5V5_sesion.py`, `Reloj` y `Motor` de `scripts/X5V5_motor.py`, `Simulador` de `scripts/X4_v4_recolector.py` y `sesion_de` de `scripts/X5V5_correr.py`. No se importa `market_status.py` porque necesita MetaTrader5.

## Lo que no es exacto

- La vela que contiene la apertura (13:00 UTC en verano, 14:00 en invierno) mezcla media hora de pre-market con media hora de sesión. Cuenta entera como sesión.
- El salto en la apertura: el simulador llena las OE que quedan sobre la apertura todas al precio de la más baja de ellas. Un buy limit de una acción se llena al precio de apertura, que es mejor. Con las nueve compras de la demo no se puede confirmar: ninguna fue en un salto.
- Los ticks (`X5V5_ticks.py`) no conocen la sesión y solo se usan con BTCUSD. Si algún día se miden ticks de una acción, hay que pasarle `fuera_de_sesion`.

## Cómo se verificó

- Con el reloj por sesión sobre TSLA hasta el 2026-06-18, una actualización por día de mercado (1.118 en 1.118 días) con `Δ` de 24 horas, y una por semana con 168 horas, en lunes salvo 26 feriados (martes). Con el pre-market incluido, ninguna cae fuera de la sesión.
- BTCUSD y ETHUSD dan lo mismo que antes: `fuera_de_sesion` vacío no cambia el simulador (`tests/test_x4_v4_recolector.py`). Toda la suite pasa (714 pruebas, 1 omitida).
- Las pruebas nuevas fallan si no se aplica la sesión (mutante sobre `Simulador._situar`).

## Después del reloj

1. `python scripts/X5V5_activos.py alta TSLA` (hecho: la ficha de TSLA queda como propuesta; el spread se corrigió a 0,07 USD con las compras de la demo) y H000 con la receta de la demo (nivel 0, tope 0,50, pérdida máxima 200).
2. Leer H000 y formular H001 desde sus números, y H002 desde H001. No se parte de las hipótesis de BTCUSD ni de ETHUSD.
3. Después GOOGL, NVDA, AMZN, MSFT y ANT, cada una con su ciclo, en `[X5V5-F3]` (con los precios que ya están en `Data/`, 2026-12-22).
