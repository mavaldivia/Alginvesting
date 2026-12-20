# [X5V5-A3] Hasta qué `A` se le puede creer al motor — resultados (2026-12-18)

BTCUSD. Comando: `caffeinate -i python scripts/X5V5_ticks.py medir --activo BTCUSD --salida X5/verificaciones_v5/A3`.
Casos en `a3_casos.csv`; el resumen sale de `python scripts/X5V5_ticks.py resumen X5/verificaciones_v5/A3/a3_casos.csv`.

## Qué se midió

40 hipótesis (8 valores de `A`: 1, 2, 3, 4, 5, 7, 10 y 15; 5 hipótesis por cada uno) en 6 meses (2026-01 a 2026-06-18),
con 3.000 USD al partir cada mes: 240 casos. Cada hipótesis se corrió en el motor de minutos (como lo corre el loop) y en
el motor sobre ticks, con los mismos niveles que cambian, el tope de la demo y la pérdida máxima. Por cada `A` hay una
hipótesis igual a la de la demo (180 niveles en grilla, cada 24 horas, `factor_B` 0,5) y 4 al azar en tipo de niveles,
cantidad, reloj, `factor_B` y pérdida máxima. El tramo reservado (desde el 2026-06-19) no se tocó.

Esto no es comparable directo con `X5/verificaciones_v4/A3_resultados.md`: aquella medición era con niveles fijos y esta
con niveles que cambian y el tope.

## Error del motor contra ticks, por `A`

Positivo = el motor gana de más. USD por caso de un mes.

| `A` | casos | sesgo | error absoluto | resultado en ticks | posiciones cerradas (ticks) | diferencia en cerradas |
|---|---|---|---|---|---|---|
| 1 | 30 | 53,1 | 58,3 | -256 | 9.430 | -207 |
| 2 | 30 | 44,6 | 52,8 | -515 | 9.027 | 46 |
| 3 | 30 | 11,4 | 16,7 | -281 | 2.999 | -14 |
| 4 | 30 | 7,0 | 25,0 | -426 | 3.871 | 14 |
| 5 | 30 | -1,5 | 12,6 | -354 | 2.345 | -6 |
| 7 | 30 | 1,9 | 5,1 | -347 | 1.434 | 2 |
| 10 | 30 | -1,4 | 7,9 | -403 | 1.317 | -1 |
| 15 | 30 | -3,5 | 6,4 | -469 | 1.100 | 2 |

Con `A` de 3 para arriba (180 casos) el sesgo medio es 2,3 USD y el error absoluto medio 12,3. El peor caso es
`grilla_A4_2` en enero: 137,8 USD (minutos -507, ticks -645). Con todos los `A`, el error absoluto por mes va de 10
(junio) a 38 (marzo).

## El orden entre hipótesis

El criterio se fijó antes de correr (`decisiones.md`, 2026-12-18): con las hipótesis de `A >= A0`, (1) Spearman de orden
entre minutos y ticks de al menos 0,95; (2) ningún par con 50 USD por mes o más de diferencia en ticks queda al revés;
(3) elegir la mejor en minutos no cuesta más de 50 USD por mes contra la mejor en ticks.

| `A0` | hipótesis | Spearman | pares con brecha | pares al revés | costo de elegir en minutos (USD/mes) | cumple |
|---|---|---|---|---|---|---|
| 1 | 40 | 0,992 | 651 | 2 | 0 | no |
| 2 | 35 | 0,996 | 505 | 2 | 0 | no |
| 3 | 30 | 0,998 | 367 | 0 | 0 | sí |
| 4 | 25 | 0,999 | 260 | 0 | 0 | sí |
| 5 | 20 | 0,998 | 161 | 0 | 0 | sí |
| 7 | 15 | 0,996 | 90 | 0 | 0 | sí |
| 10 | 10 | 0,988 | 40 | 0 | 0 | sí |
| 15 | 5 | 1,000 | 9 | 0 | 0 | sí |

**`A` mínimo = 3.** Los dos pares al revés con `A0` de 1 y 2 son los mismos y los hace `azar_A2_1` (`A` = 2): contra
`azar_A10_1` en ticks va 305 USD arriba y en minutos queda 156 abajo, y contra `cerca_A4_3` en ticks va 376 abajo y en
minutos queda 127 arriba. `A` = 1 además tiene el mayor sesgo (53 USD por caso) y 207 posiciones cerradas de menos en 9.430.

Con `A` de 3 para arriba el orden de la suma de los 6 meses calza, pero solo se asegura para diferencias de 50 USD por
mes o más. Ejemplo con la hipótesis de la demo (suma de los 6 meses): `A` = 4 es la mejor en ticks (-1.839) y la segunda en
minutos (-1.743); `A` = 5 pasa de segunda a cuarta. Son 61 USD de diferencia en 6 meses, unos 10 por mes: debajo de lo
que el motor distingue.

## Lo que queda

- `a_minimo = 3,0` en la ficha de BTCUSD (`scripts/X5V5_activos.py`). Es el `A` de la demo, así que la H_0 de
  `[X5V5-B4]` no necesita otra versión con un `A` mayor. El revisor de hipótesis (`[X5V5-B1]`) debe rechazar las que
  tengan `A` menor al de la ficha.
- Comando para comparar cualquier hipótesis: `scripts/X5V5_ticks.py comparar` (con `--politica modulo:fabrica` para una
  política propia).
- Velocidad: los 240 casos sumaron 170 s en minutos y 15.042 s en ticks (unas 88 veces más). Por eso los ticks son
  control y no van dentro del loop.
- Ninguna cuenta se quemó (ni en minutos ni en ticks). El tope de OA se activó en 197 de los 240 casos, en los dos
  motores, con un máximo de 35 OA.

## Horas sin ticks

Las 4.056 velas H1 del periodo tienen ticks (mínimo 670 por hora) y su máximo y mínimo coinciden con los de los ticks, así
que esta medición no pasó por ahí. Si una hora no los tiene, el motor sobre ticks sigue el mismo orden que el de
minutos: minutos si hacen falta y existen, y si no, la vela según su dirección (cierre menor que apertura: O-H-L-C; si
no, O-L-H-C). La misma regla vale de minutos a ticks: un minuto sin ticks pero con vela M1 se recorre como esa vela.
`comparar` avisa cuántas horas y minutos fueron así.

Tampoco pasó con los minutos: las velas M1 coinciden con los ticks al centavo (243.288 minutos), así que ningún minuto
tiene vela M1 y le faltan ticks. Sí hay 72 minutos sin ninguno de los dos, repartidos en 7 horas (huecos de 1 a 14
minutos). Ahí no hay nada que recorrer y el primer tick que sigue los une con un salto.

## Una diferencia que no es de `A`

El motor con minutos solo donde hace falta difiere del de minutos siempre en 1 de los 240 casos: `cerca_A15_4` en marzo
(57,1 contra 44,0 USD; ticks 107,0). En X5_V4 con niveles fijos eran 0 de 400. Con niveles que cambian no se había
medido a esta escala. No afecta el `A` mínimo (el criterio se calculó con el motor del loop), pero queda para revisar:
puede ser un umbral que el atajo no ve cuando los niveles cambian.
