# [X5V5-F5] MSFT: de dónde sale la peor caída de 63,9 % de H000

Comando: `python X5/verificaciones_v5/F5/F5_msft_caida.py` (solo lee lo guardado en `resources/x5/v5/MSFT/` y las velas; no simula nada y no abre el tramo reservado).

## Respuesta corta

La caída es de las dos cosas a la vez, pero lo que explica por qué H000 cae casi el doble que H002 es la cantidad de OA abiertas, que depende de la cuenta y de los niveles.

- **El activo**: entre el 2025-10-28 y el 2026-03-27 MSFT baja de 545,6 a 356,8 USD (-34,6 %). H002 pasa por el mismo tramo y cae lo mismo, -34,3 % (4.282 a 2.815 USD).
- **La cuenta**: H000 llega a esa fecha con 5.560 USD, porque venía ganando, y el tope de OA se calcula contra el valor de la cuenta: 0,85 × 5.560 / 200 = 23,6 OA. En el fondo tiene 20 OA abiertas, contra 11 de H002. Cada OA es 1 acción, así que el mismo -34,6 % del precio pega sobre casi el doble de acciones: flotante de -3.477 USD en H000 y de -1.574 USD en H002.
- **La pérdida máxima no corta**: es de 200 USD por acción y la peor de las 20 OA abiertas va en -198,3 USD, apenas por debajo. Las OA se compraron entre el 2025-07-31 y el 2025-11-13 a un precio medio de 530,6, o sea 12 en octubre y 7 en noviembre, justo bajo el máximo. En todo H000 hay un solo cierre por pérdida máxima (755 por trailing stop).

Un ejemplo con números: 20 OA compradas en promedio a 530,6 y con el precio en 356,8 son 20 × (-173,8) = -3.477 USD. Con la cuenta de 3.000 USD de partida, el tope habría sido 12,8 OA y la misma pérdida por OA daría unos -2.216 USD (orden de magnitud, sin simular: con otro tope el camino de la cuenta cambia).

## Qué días producen la caída

El tramo entero (del pico al fondo) pierde 3.555 USD. Cinco días suman 2.367 USD:

| Día | Cambio de la cuenta | Precio de MSFT ese día |
|---|---|---|
| 2026-01-29 | -1.015 USD | -10,1 % |
| 2026-02-05 | -474 USD | -5,4 % |
| 2026-02-03 | -306 USD | -3,4 % |
| 2026-02-23 | -297 USD | -3,6 % |
| 2025-12-10 | -276 USD | -2,7 % |

Un solo día, el 2026-01-29, explica el 29 % del tramo. Eso lo dicen los datos del precio; qué lo causó no lo sé.

## El salto en la apertura no pesa en la caída

Con la definición de `F3_salto_apertura.py` (el soporte estaba en o sobre la apertura de la vela donde se llenó la OE), 6 de las 20 OA abiertas en el fondo se compraron en un salto. El sobreprecio que el simulador cobra de más en esas 6 es de 66,4 USD, contra los -3.477 USD de flotante: un 2 %.

En todo H000 son 18,6 % de las 776 compras y 226 USD de sobreprecio. El resultado final de H000 en el aprendizaje es -653 USD, así que ahí el salto sí es un tercio del tamaño del resultado. Es el mismo mecanismo del simulador para cualquier hipótesis de MSFT; no medí cuánto pesa en H002.

## Qué significa para comparar hipótesis de MSFT

- La caída de 63,9 % de H000 es real dentro del simulador y no un error: es la receta de la demo con una cuenta que creció, en un activo que bajó un tercio en cinco meses.
- La comparación con H002 es válida, pero H002 gana en parte porque usa 40 niveles en vez de 180 y por eso tiene menos OA a la vez (11 contra 25 como máximo), no porque lea mejor el precio. Conviene tenerlo presente al revisar el nivel de riesgo de MSFT en `[X5V5-F4]`.
- `[Mauricio: decidir en F4 si el nivel de riesgo de MSFT se deja en 10 o se baja.]` Mi recomendación es dejarlo en 10: es el de la demo, que es la línea base del loop. Si lo bajas, H000 de MSFT hay que volver a correrlo con ese nivel para que la referencia sea la misma cuenta.
