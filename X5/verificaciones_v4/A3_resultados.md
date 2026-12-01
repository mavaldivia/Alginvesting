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
| (e) | Cómo recorrer cada vela | **Por ahora, según su dirección** (decidido por Mauricio). Falta compararlo con ticks. |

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

La regla pesa con `A` chico y casi nada desde `A` = 10. **Los minutos reales no sirven para elegir**; se compararán con
ticks (`Data_ticks/`, `[X5V4-A3]`).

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

**Alcance.** Solo BTCUSD; (d) y (e), solo los 4 meses del piloto.
