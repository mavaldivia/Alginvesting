# [X5V4-A3] ¿El simulador es correcto? — resultados (2026-12-01, recorrido por dirección y minutos reales)

BTCUSD. (a): `tests/test_x4_v4_contra_x1.py`. (b) a (e): `8_a3_simulador.py`; CSV en `resources/x5/v4_a3_direccion/`. Las
corridas anteriores quedaron en `resources/x5/v4_a3/` (hora parecida) y `resources/x5/v4_a3_reales/` (sin considerar el
orden dentro de la vela).

**Minutos del simulador (decidido por Mauricio):** siempre los reales de esa hora, ajustados al OHLC de la vela H1. De
43.039 velas H1, 42.974 tienen 55 minutos o más; 61 tienen de 2 a 54 y usan los que hay (60 de ellas cubren al menos la
mitad del rango de la hora); 4 no tienen ninguno, porque son posteriores al último minuto descargado: se procesan como
una sola vela y quedan en `velas_sin_m1`. X4 sigue con 60 minutos al azar.

| | Prueba | Resultado |
|---|---|---|
| (a) | Mismas órdenes que X1 | Sin diferencias (40 escenarios de 400 ciclos; las 29 pruebas pasan). |
| (b) | Atajo contra minutos siempre | 400 configuraciones al azar (271 con tope), 50.520 operaciones, 260.103 velas sin minutos: **0 distintas**. Además, contra el recorrido completo de cada minuto sin ningún atajo (`referencia`): 0 diferencias en órdenes, soportes y máximo de OA. |
| (c) | N soportes = suma de cada uno | Piloto: idéntico en los 4 meses. 40 configuraciones al azar (4.331 soportes, 6.331 compras): **0 distintos**; ninguna tuvo saltos sobre 2 o más OE. |
| (d) | 4 meses del piloto | Tabla abajo. |
| (e) | Cómo recorrer cada vela | **Según su dirección** (decidido por Mauricio). Contra ticks (sección siguiente) es la que más se acerca, pero con `A` = 1 y 3 ningún recorrido de 4 precios alcanza. |

(a) se probó con velas de un solo precio y un bróker que llena los saltos como el simulador: compara las decisiones, no
el recorrido dentro de la vela.

## (d) De X4 al simulador (USD, cada fila agrega un cambio a la anterior)

| Cambio | 2022-06 | 2023-10 | 2025-02 | 2025-06 |
|---|---|---|---|---|
| Piloto publicado (soportes nuevos cada semana) | -2.991 | 400 | 931 | 1.335 |
| X4 con los soportes del día 1 fijos | -3.019 | 414 | 657 | 1.220 |
| Sin stop-out ni freno por margen | -3.404 | 414 | 657 | 1.220 |
| Minutos siempre, en vez del atajo de X4 | -3.403 | 524 | 663 | 1.255 |
| 2 decimales y pérdida máxima solo sin stop | -3.403 | 524 | 663 | 1.255 |
| Sin OE mientras es OA | -2.405 | 419 | 963 | 919 |
| Una OA por cada OE de un salto | -2.380 | 420 | 1.001 | 923 |
| O0→OE al instante (con el máximo, no el cierre) | -3.095 | 541 | 884 | 1.301 |
| Minutos reales | -2.828 | 272 | -1.449 | 508 |
| **Recorrido por dirección = `X4_v4`** | **-2.572** | **314** | **-1.375** | **536** |

Controles: una copia de X4 hecha sobre el simulador da lo mismo que X4 (menos de 0,005 USD, mismas operaciones
cerradas); la última fila coincide exacto con `X4_v4`, con y sin atajo. El orden de las filas cambia cuánto se atribuye a
cada una. La primera fila se lee de `resources/x5/piloto/resultados.csv`: X4 ahora sortea sus minutos de 5 años y no la
reproduce, así que entre las dos primeras filas cambian los soportes y también los minutos. Todas las filas desde la
segunda parten en la segunda vela del mes, como X4.

**Minutos al azar contra reales** (filas "O0→OE al instante" y "Minutos reales"): +884 contra -1.449 USD en febrero de
2025 y 1.301 contra 508 en junio de 2025. El piloto y cualquier resultado de X4 siguen con minutos al azar.

## (e) Cómo recorrer cada vela

De un minuto solo se conocen apertura, máximo, mínimo y cierre, no el orden. Ejemplo (activo ficticio: un soporte en 100,
`A` = 3, `B` = 1; minuto que abre 104, máximo 105, mínimo 98, cierra 99):

- **Regla anterior** (compras, stop y cierres sin considerar el orden): equivale a 104 → 98 → 105 → 99. Termina con +4
  cerrado y una OA en 100 (total +3).
- **Por dirección** (vigente): 104 → 105 → 98 → 99. Termina sin nada cerrado y con una OA en 100 (total -1).

Los dos recorridos son posibles; por dirección supone el más corto. En un minuto que sube, la regla anterior suponía
además que tras el máximo el precio volvía hasta el stop.

Suma de los 4 meses del piloto, todas las velas (USD y operaciones cerradas):

| `A` / `factor_B` | Regla anterior | Por dirección | Mínimo primero | Máximo primero |
|---|---|---|---|---|
| 1 / 0,2 | -2.537 (3.707) | -3.183 (2.646) | -2.146 (3.292) | -1.909 (3.299) |
| 3 / 0,5 | -3.493 (1.061) | -3.093 (888) | -2.047 (965) | -2.922 (965) |
| 10 / 0,5 | -3.987 (254) | -3.994 (250) | -3.943 (254) | -4.038 (254) |
| 20 / 0,7 | -2.731 (94) | -2.731 (94) | -2.731 (94) | -2.731 (94) |

La regla pesa con `A` chico y casi nada desde `A` = 10. **Los minutos reales no sirven para elegir**: se compararon con ticks (sección siguiente).

## (e) Contra ticks (2026-12-01)

`9_a3_ticks.py`; CSV en `resources/x5/v4_a3_ticks/`. Ticks de BTCUSD (Bid, como las velas) de 2026-01-01 a 2026-11-30 20:00:
35 millones. Calzan con `Data_minuto`: los minutos armados con los ticks tienen el mismo OHLC que los descargados.

**Referencia.** Operar sobre los ticks: cada tick es un punto del camino, y entre dos ticks, si el precio baja, cada OE se
compra en su precio y cada stop se toca en el suyo (igual que `Simulador._bajar`). Con un atajo que se salta los ticks
que no cruzan ningún nivel (queda en 30 a 70 s por mes, contra 0,1 a 1 s del simulador con atajo); con y sin atajo da exactamente
lo mismo en 10 ventanas de 2 a 12 días (hasta 1.699 compras cada una). Spread 0 y precio Bid, como el simulador.

**1. ¿Qué extremo fue primero en cada minuto?** 478.400 minutos con dos extremos distintos: el máximo fue primero en 49,9 %.
Ejemplo: un minuto que abre 100, sube a 105, baja a 98 y cierra 99. La regla por dirección (cierra bajo la apertura →
máximo primero) acierta si el 105 ocurrió antes que el 98.

| Regla | Acierto | Ponderado por rango | Rango ≤ 10 | 10 a 30 | 30 a 100 | 100 a 300 | > 300 USD |
|---|---|---|---|---|---|---|---|
| **Por dirección** | **88,6 %** | **91,3 %** | 82,0 % | 85,6 % | 89,7 % | 94,9 % | 97,1 % |
| Primero el extremo más cercano a la apertura | 79,7 % | 83,5 % | 71,0 % | 75,5 % | 81,2 % | 88,5 % | 92,3 % |
| Máximo primero | 49,9 % | 50,0 % | | | | | |
| Mínimo primero | 50,1 % | 50,0 % | | | | | |

**2. Resultado de cada regla contra operar sobre los ticks.** 33 casos por fila (11 meses × 3 juegos de soportes al azar,
180 soportes, pérdida máxima 200, sin tope). Suma de los 33 casos, USD:

| `A` / `factor_B` | Ticks | Regla anterior | **Por dirección** | Mínimo primero | Máximo primero | Orden real del minuto |
|---|---|---|---|---|---|---|
| 1 / 0,2 | -44.125 | 3.590 | **-16.914** | 14.164 | 18.355 | -16.767 |
| 3 / 0,5 | -40.759 | -52.043 | **-37.554** | -36.024 | -47.596 | -38.131 |
| 10 / 0,5 | -43.368 | -47.904 | **-43.464** | -43.473 | -47.606 | -43.490 |
| 20 / 0,7 | -42.257 | -42.742 | **-42.337** | -42.378 | -42.768 | -42.337 |

(Los totales son negativos porque los soportes son al azar; lo que importa es la diferencia con los ticks.)
Error de cada regla contra los ticks, por caso (USD; sesgo = promedio con signo, positivo = el simulador gana de más):

| `A` / `factor_B` | Regla anterior | **Por dirección** | Mínimo primero | Máximo primero | Orden real del minuto |
|---|---|---|---|---|---|
| 1 / 0,2 | +1.446 (error abs. 1.504) | **+825 (825)** | +1.766 (1.766) | +1.893 (1.893) | +829 (829) |
| 3 / 0,5 | -342 (361) | **+97 (107)** | +144 (207) | -207 (245) | +80 (90) |
| 10 / 0,5 | -138 (143) | **-3 (13)** | -3 (28) | -128 (167) | -4 (12) |
| 20 / 0,7 | -15 (15) | **-2 (2,4)** | -4 (3,7) | -16 (16) | -2 (2,4) |

Operaciones cerradas, suma de los 33 casos (ticks / por dirección): A=1, 98.453 / 92.449; A=3, 30.436 / 30.098; A=10,
8.024 / 8.013; A=20, 3.129 / 3.129.

**Lectura.**
- **Por dirección es la regla más cercana a los ticks** en los cuatro pares de `A`; la regla anterior es la peor con `A` = 1
  y 3 (+1.446 y -342 por caso), y máximo primero la peor con `A` = 10 y 20.
- **Con `A` = 10 y 20 los minutos bastan** (error de 13 y 2,4 USD por caso, con resultados de cientos o miles).
- **Con `A` = 1 y 3 ningún recorrido de 4 precios alcanza.** Recorrer cada minuto en su orden real (columna "Orden real",
  que es lo mejor que puede hacer cualquier regla) casi no mejora a la regla por dirección (829 contra 825). El resto lo
  pone lo que pasa dentro del minuto: con `A` = 1 el soporte entra a 100 USD del precio y el stop va a 20 USD del máximo,
  y un minuto típico tiene 30 a 100 USD de rango, así que dentro de él puede haber varias compras y cierres; los 4 precios
  muestran a lo más una ida y vuelta. Por eso el simulador con minutos cierra 6 % menos operaciones y gana de más en los
  33 de 33 casos con `A` = 1 (29 de 33 con `A` = 3).
- **Cambia el ranking.** Con ticks, de mejor a peor: `A` = 3, 20, 10, 1. Con minutos por dirección: `A` = 1 (por mucho),
  3, 20, 10. Elegir `A` con minutos favorecería a `A` = 1 sin que la ventaja exista.

## Cuántas horas necesitan minutos (`proporcion`, medido con la regla anterior)

Pares `A` / `factor_B` de la tabla anterior, pérdida máxima 200, sin tope, 180 soportes. Principal: 56 meses (2022-03 a
2026-10) con soportes al azar sobre la historia previa; entre paréntesis, los 4 meses del piloto con soportes de X0.

| `A` | Horas que necesitan minutos | De esas, cambian algo | OC con un stop subido en ese mismo minuto | Diferencia media entre la regla anterior y por dirección (USD por mes) |
|---|---|---|---|---|
| 1 | 40 % (48 %) | 95 % (95 %) | 99 % (99 %) | 312 (284) |
| 3 | 24 % (30 %) | 86 % (85 %) | 59 % (65 %) | 83 (100) |
| 10 | 7 % (9 %) | 84 % (85 %) | 14 % (8 %) | 34 (5) |
| 20 | 1 % (2 %) | 87 % (87 %) | 4 % (0 %) | 5 (0) |

Con `A` = 1 y 3, la mayoría de las OC de la regla anterior dependía del orden supuesto dentro del minuto.

**Alcance.** Solo BTCUSD; (d) y (e) por regla, solo los 4 meses del piloto; (e) contra ticks, 11 meses de 2026 con soportes al
azar (no de X0), sin tope, pérdida máxima 200 y spread 0. Los ticks son la referencia más fina que hay, no el mercado real: X1
revisa el precio cada cierto tiempo, no en cada tick.

## (f) Mínimo de `A`: `A` = 2, 5 y 7 contra ticks (`[X5V4-A3b]`, 2026-12-02)

Mismo montaje que (e) (11 meses × 3 juegos de soportes al azar, 33 casos por fila, 180 soportes, pérdida máxima 200, sin
tope), con `python 9_a3_ticks.py simulacion resources/x5/v4_a3b_ticks 2/0.35,5/0.5,7/0.5`; CSV en `resources/x5/v4_a3b_ticks/`.
Regla vigente (por dirección), error por caso contra los ticks (USD; sesgo positivo = el simulador gana de más), con `A` = 1,
3, 10 y 20 de (e) para completar:

| `A` / `factor_B` | Ticks (suma de 33) | Por dirección (suma de 33) | Sesgo | Error absoluto medio | ¿< 25 USD? |
|---|---|---|---|---|---|
| 1 / 0,2 | -44.125 | -16.914 | +825 | 825 | no |
| 2 / 0,35 | -41.897 | -33.911 | +242 | 242 | no |
| 3 / 0,5 | -40.759 | -37.554 | +97 | 107 | no |
| 5 / 0,5 | -45.240 | -45.141 | +3,0 | 31,4 | no (por 6 USD) |
| 7 / 0,5 | -46.561 | -45.821 | +22,4 | 32,2 | no (por 7 USD) |
| 10 / 0,5 | -43.368 | -43.464 | -3 | 13 | sí |
| 20 / 0,7 | -42.257 | -42.337 | -2 | 2,4 | sí |

- **Orden contra ticks.** De `A` = 5 en adelante el orden del simulador coincide con el de los ticks (20, 10, 5, 7). Con
  `A` ≤ 3 se invierte: el simulador pone `A` = 1 primero (los ticks lo ponen quinto) y `A` = 2 sobre `A` = 3 (los ticks, al revés).
- **El error de `A` = 5 y 7 es residual.** La regla "orden real del minuto" (`oraculo`, lo mejor que puede hacer cualquier
  regla de 4 precios) da 27,5 y 24,7 USD: casi todo lo que queda ocurre dentro del minuto, no por la regla elegida.
- **`factor_B` cambia entre filas** (0,2 / 0,35 / 0,5 / 0,7), así que las comparaciones entre `A` mezclan los dos parámetros.
