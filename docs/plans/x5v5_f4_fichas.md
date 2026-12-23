# Revisión de las fichas propuestas (`[X5V5-F4]`)

> **Estado (2026-12-22): revisado y aplicado.** Mauricio aceptó las recomendaciones: ETHUSD con spread 0,70 y `ticks_desde` 2026-06-01; pesos del criterio con la opción B (los de BTCUSD hasta que cada activo junte cerca de 100 candidatas); NVDA con tope de `A` en 6 y MSFT con tope de pérdida máxima en 350; nivel de riesgo igual al de la demo (0 en ETHUSD y TSLA, 10 en el resto), y el loop sigue corriendo mientras. Las siete fichas quedaron con `propuesta: false` y una nota `revision`. Lo que sigue provisorio: los pesos y `a_minimo` (`[X5V5-F6]`). **Después, ese mismo día, Mauricio fue más lejos en 3.3 y 3.5:** ya no hay máximos ni mínimos fijos (si la mejor cae en un borde, el loop lo desafía) y el nivel de riesgo también lo elige cada hipótesis; lo que decide es siempre el puntaje del criterio (valor final, peor caída y error estándar). Los rangos de las fichas quedaron como dónde mirar primero y las subidas de NVDA y MSFT pasaron a ser un punto de partida más amplio. El texto de abajo es el documento que se revisó.

Las siete fichas de `X5/v5/fichas/` (ETHUSD, TSLA, GOOGL, NVDA, AMZN, MSFT y ANT) siguen con `propuesta: true`, y `congelar` se niega a sellar con una ficha así. Aquí está cada número de cada ficha, de dónde sale y cuáles me parecen dudosos. Los datos son de hoy, 2026-12-22. No toqué ninguna ficha: lo que cambia queda como propuesta, con `[Mauricio: ...]` donde falta tu decisión.

Origen de cada número, en una palabra:

- **medido**: sale de datos del propio activo (ticks, velas).
- **demo**: copiado de la configuración de la demo (`config.py`).
- **escalado**: el valor de BTCUSD multiplicado por una razón medida en el activo (valor del lote, rango por minuto, volatilidad por hora).
- **provisorio**: el de BTCUSD, puesto mientras no hay datos propios.

## 1. Los números por activo

| Activo | Aprende | Reservado desde | Nivel de riesgo (tope de OA) | Spread de compra (USD) | `a_minimo` (USD) | `A_RANGO` (USD) | `PERDIDA_MAX_RANGO` (USD) |
|---|---|---|---|---|---|---|---|
| ETHUSD | 2022-01-01 a 2026-06-23 | 2026-06-24 | 0 (0,50) | 2,02 | 1,35 (3 × 0,45) | 0,45 a 9 | 70 a 200 |
| TSLA | 2022-01-03 a 2026-06-23 | 2026-06-24 | 0 (0,50) | 0,07 | 2,17 (3 × 0,72) | 0,7 a 14,5 | 75 a 200 |
| GOOGL | 2022-01-03 a 2026-06-23 | 2026-06-24 | 10 (0,85) | 0,22 | 0,83 (3 × 0,28) | 0,3 a 5,5 | 55 a 200 |
| NVDA | 2022-01-03 a 2026-06-23 | 2026-06-24 | 10 (0,85) | 0,11 | 0,60 (3 × 0,20) | 0,2 a 4 | 40 a 200 |
| AMZN | 2022-01-03 a 2026-06-23 | 2026-06-24 | 10 (0,85) | 0,11 | 0,98 (3 × 0,33) | 0,3 a 6,5 | 60 a 200 |
| MSFT | 2022-01-03 a 2026-06-23 | 2026-06-24 | 10 (0,85) | 0,22 | 1,58 (3 × 0,53) | 0,55 a 10,5 | 100 a 270 |
| ANT | 2026-11-17 a 2026-12-18 | 2026-12-19 | 10 (0,85) | 0,04 | 1,50 (3 × 0,50) | 0,5 a 10 | 95 a 250 |

Iguales en las siete fichas (copiados de BTCUSD): `umbral_aviso_usd` 300, `resumen_cada` 5, `tol_confiabilidad` 0,1 y los tres pesos del criterio (0,65, 1,50 y 20,2).

## 2. De dónde sale cada número

| Número | Origen | Estado |
|---|---|---|
| Nivel de riesgo | demo: `NIVEL_RIESGO_ACTIVO` pone 0 en ETHUSD y TSLA y el resto usa `NIVEL_RIESGO` = 10 | Sin dudas. El tope de OA es `0,5 + 3,5 × nivel / 100` |
| Aprende y reservado | medido: el 10 % de los días entre la primera y la última vela, contado desde el final; fecha fija (comprobado hoy: `periodo` da las mismas fechas que las siete fichas) | Sin dudas. ANT es corto, ver 3.6 |
| Spread de compra, acciones | medido: mediana de Ask − Bid de los ticks dentro de la sesión regular, 2026-06-01 a 2026-12-22 (ANT desde 11-17) | Sin dudas |
| Spread de compra, TSLA | demo: 9 compras del 2026-12-15 al 12-17 (`mt5/deals.csv`); con ticks da 0,08 | Sin dudas |
| Spread de compra, ETHUSD | escalado: 4,48 de BTCUSD × 0,45 | **Dudoso**, ver 3.1: con ticks da 0,70 |
| `a_minimo` | escalado: 3 de BTCUSD (medido contra ticks) × la escala de `A` | **Dudoso** en los siete, sin medir (`[X5V5-F6]`) |
| `A_RANGO` y `PERDIDA_MAX_RANGO` | escalado: valor de BTCUSD × valor del lote × rango por minuto (A) o volatilidad por hora (pérdida máxima). ETHUSD y TSLA traen los de `X5_sampleo_config.POR_ACTIVO`. En ETHUSD, TSLA, GOOGL, NVDA y AMZN el tope de pérdida máxima se subió a 200 para que quepa la receta de la demo | **Dudoso** donde la mejor cae en el borde, ver 3.3 |
| Pesos del criterio | provisorio: los de BTCUSD en todas | **Dudoso**, ver 3.2 |
| `umbral_aviso_usd`, `resumen_cada`, `tol_confiabilidad` | copiados de BTCUSD | Sin dudas: la cuenta es de 3.000 USD en todos, así que 300 USD pesa lo mismo |

## 3. Lo dudoso, de más a menos importante

### 3.1 Spread de compra de ETHUSD: 2,02 contra 0,70 medido

La ficha trae 2,02 USD (4,48 de BTCUSD × 0,45) porque al dar el alta no había ticks de ETHUSD. Ahora hay: 13,2 millones de ticks desde 2026-06-01 y la mediana de Ask − Bid es 0,70 USD, igual en cada uno de los siete meses. El spread solo entra en el costo de spread que se informa, no en el puntaje, así que corregirlo no mueve la mejor de ningún activo.

`[Mauricio: aprobar 0,70.]` Recomiendo 0,70: es el número medido y el mismo método que en las acciones.

Con eso, `ticks_desde` de ETHUSD, que hoy está vacío, pasa a `2026-06-01` (el primer tick). Lo necesita `X5V5_ticks.py medir` (`[X5V5-F6]`).

### 3.2 Pesos del criterio: los de BTCUSD en las siete fichas

Cada peso es `1 / promedio` de su componente sobre las candidatas (BTCUSD: 105 candidatas, H000 a H019). En los otros activos solo hay entre 6 y 22 candidatas, de una o dos hipótesis. Con lo que hay hoy, el promedio de cada componente es:

| Activo | Candidatas | Valor final / capital (BTCUSD: 1,54) | Peor caída (BTCUSD: 0,67) |
|---|---|---|---|
| ETHUSD | 16 | 0,27 | 0,76 |
| TSLA | 21 | 0,45 | 0,78 |
| GOOGL | 22 | 2,00 | 0,46 |
| NVDA | 14 | 2,09 | 0,22 |
| AMZN | 13 | 1,38 | 0,50 |
| MSFT | 13 | 0,86 | 0,55 |
| ANT | 6 | 1,17 | 0,12 |

Las diferencias son grandes: en NVDA la caída pesa 1,50 × 0,22 = 0,33 contra 0,65 × 2,09 = 1,36 del valor final, o sea que casi no cuenta. Con los pesos propios (1 / promedio) valdría 4,5. Pero estos promedios dependen de lo que el loop alcanzó a probar (en AMZN, por ejemplo, 2 de las 13 corridas son cuentas quemadas), y cambiarlos después mueve el puntaje de todas las hipótesis (es otra versión del criterio).

- Opción A, pesos propios ahora, con lo que hay: sale del propio activo, pero con 6 a 22 corridas y habrá que cambiarlos otra vez.
- Opción B (recomendada), dejar los de BTCUSD hasta que cada activo junte cerca de 100 candidatas, y ahí fijar los suyos como una versión nueva del criterio, igual que se hizo en BTCUSD (`[X5V5-D5]`). Mientras tanto la comparación entre hipótesis de un mismo activo sigue siendo válida, porque todas usan los mismos pesos.

`[Mauricio: elegir A o B.]`

### 3.3 Rangos pegados al borde

Si la mejor hipótesis de un activo queda justo en el borde de su rango, el rango le está poniendo el tope al loop.

| Activo | Mejor (corrida) | `A` | Pérdida máxima | Lectura |
|---|---|---|---|---|
| NVDA | H002 | 4,0 (tope del rango: 4) | 60 | El rango de `A` frena: en H001 ya ganaba 4 y H002 lo dejó fijo. |
| MSFT | H002 | 3 | 270 (tope: 270) | El rango de pérdida máxima frena: en H001 ganó el tope. |
| ANT | H001 | 1,5 (piso por `a_minimo`) | 200 | La mejor es el piso, y `a_minimo` no está medido: depende de `[X5V5-F6]`. |
| TSLA | H002 | 12 (rango hasta 14,5) | 200 | Cerca del tope de `A`, pero adentro. |
| ETHUSD | H003 | 6 (rango hasta 9) | 200 | Adentro. Los 5 valores de pérdida máxima de H002 dieron lo mismo (nunca corta). |
| GOOGL | H001 | 3 | 130 | Adentro. |
| AMZN | H000 | 3 | 200 | Ninguna hipótesis superó a la demo. |

Propuesta: NVDA, tope de `A` de 4 a 6 (1,5 veces el borde); MSFT, tope de pérdida máxima de 270 a 350 (más de 1,3 veces). Si el borde estaba bien puesto, la mejor vuelve a salir adentro y no pasa nada; si no, el loop encuentra algo mejor. ANT no se toca hasta `[X5V5-F6]`.

`[Mauricio: aprobar los dos cambios de rango.]` Recomiendo aprobarlos: ampliar un rango no invalida nada de lo guardado.

### 3.4 `a_minimo` sin medir en los siete

Es 3 (el de BTCUSD, medido contra ticks) multiplicado por la escala de `A`. Si es muy bajo, el orden entre hipótesis en minutos puede no sostenerse en ticks. Se mide en `[X5V5-F6]` y se pone en la ficha con su origen. Aquí no cambia.

### 3.5 Nivel de riesgo: se deja el de la demo

Todas las corridas salieron en zona verde y ninguna cuenta se quemó en H000. Subir o bajar el nivel cambiaría la línea base contra la que se compara el loop, que es la demo. Con nivel 0 (tope 0,50), ETHUSD y TSLA igual tienen caídas de 59 % a 79 %, así que el tope de OA no es lo que las explica.

`[Mauricio: confirmar 0 en ETHUSD y TSLA y 10 en el resto.]` Recomiendo dejarlos como están. La caída de MSFT (63,9 % en H000) se mira en `[X5V5-F5]`.

### 3.6 ANT: 32 días y un solo régimen

Aprende 32 días, de un solo régimen de precios, y reserva 4 días de calendario (36 velas, una sola sesión completa). Es poco para distinguir una hipótesis buena de una con suerte, y está en `decisiones.md` desde el alta. No es un número de la ficha para corregir, pero afecta cuánto confiar en su mejor.

## 4. Si apruebas las recomendaciones

Cambios en las fichas:

1. `ETHUSD.json`: `spread_compra_usd` 2,02 a 0,70 y `ticks_desde` a `2026-06-01`, con sus notas.
2. `NVDA.json`: `A_RANGO` a `[0.2, 6.0]`.
3. `MSFT.json`: `PERDIDA_MAX_RANGO` a `[100, 350]`.
4. Quitar `propuesta` de las siete, con una nota en cada una de que se revisó el 2026-12-22 y qué quedó provisorio (pesos, `a_minimo`).

Lo que queda abierto después, cada uno con su ítem: `a_minimo` (`[X5V5-F6]`) y los pesos propios (opción B de 3.2, cuando cada activo junte cerca de 100 candidatas).

Aplicar 2 y 3 cambia los rangos de los que revisa `X5V5_hipotesis.py revisar`, no lo ya corrido. Las hipótesis guardadas siguen válidas.

Para la revisión con lectores sin contexto, con el documento escrito, el comando es: `/egm review docs/plans/x5v5_f4_fichas.md`
