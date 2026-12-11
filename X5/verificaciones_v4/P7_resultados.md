# `[X5V4-P7]` Zonas de riesgo con 160 a 180 soportes (BTCUSD, 2026-12-10)

Análisis: `caffeinate -i python X5/verificaciones_v4/22_p7_zonas.py` (22 s; CSV en `resources/x5/v4_c1/p7_*.csv`). Criterio anotado antes de calcular en `docs/context/decisiones.md` (2026-12-10, aprobado por Mauricio).
Datos: `BTCUSD_s1` + `BTCUSD_s2` (pérdida máxima 150 a 400; topes hasta 3,0 y 4,0), solo iteraciones con N de 160 a 180: 60.385 simulaciones a 365 días, capital 3.000, spread 0. `s2` pasó el control de calidad (48 OK, 3 avisos, 0 fallas). `s0` (37.105 simulaciones con N ≥ 160) solo como segunda mirada.
Zonas: verde = quema ≤ 0,5 %; amarilla = 0,5 % a 10 %; roja = más de 10 % (tramos de tope de 0,125 hasta 2,0 y de 0,25 sobre eso, todas las pérdidas máximas juntas, entre 2.040 y 7.120 simulaciones cada uno).

## Resultado por tramo de tope

| `NIVEL_RIESGO` | Tope | Quema | Casi quema | Ganancia media | Zona |
|---|---|---|---|---|---|
| 0 a 3,6 | 0,500–0,625 | 0 % | 13,3 % | +777 | verde |
| 3,6 a 7,1 | 0,625–0,750 | 0 % | 20,4 % | +873 | verde |
| 7,1 a 10,7 | 0,750–0,875 | 0 % | 26,5 % | +1.112 | verde |
| 10,7 a 14,3 | 0,875–1,000 | 0 % | 31,0 % | +1.111 | verde |
| 14,3 a 17,9 | 1,000–1,125 | 1,0 % | 31,7 % | +1.353 | amarilla |
| 17,9 a 21,4 | 1,125–1,250 | 6,7 % | 34,8 % | +1.327 | amarilla |
| 21,4 a 25,0 | 1,250–1,375 | 12,0 % | 37,0 % | +1.377 | roja |
| 25,0 a 28,6 | 1,375–1,500 | 16,4 % | 38,3 % | +1.490 | roja |
| 28,6 a 32,1 | 1,500–1,625 | 19,0 % | 40,5 % | +1.594 | roja |
| 32,1 a 42,9 | 1,625–2,000 | 19,9 a 23,3 % | 40 a 42 % | +1.650 a +1.718 | roja |
| 42,9 a 71,4 | 2,000–3,000 | 24,5 a 28,5 % | 44 a 47 % | +1.631 a +1.795 | roja |
| 71,4 a 100 | 3,000–4,000 | 28,8 a 29,5 % | 45 a 47 % | +1.775 a +1.914 | roja |

## Zonas, nuevas contra las de `[X5V4-P3]`

| Zona | Antes (N de 40 a 180) | Ahora (N de 160 a 180) |
|---|---|---|
| Verde | nivel 0 a 14 (tope 0,50 a 0,99): quema 0 %, casi quema 18 % (13 a 24), ganancia +783 | **nivel 0 a 14 (tope 0,50 a 1,00)**: quema 0 %, casi quema 23 % (13 a 31), ganancia +968 |
| Amarilla | nivel 15 a 28 (tope 1,03 a 1,48): quema 5 % (2 a 9), casi quema 28 % | **nivel 15 a 21 (tope 1,00 a 1,25)**: quema 3,8 % (1 a 7), casi quema 33 % (32 a 35), ganancia +1.340 |
| Roja | nivel 29 a 100: quema 17 % (12 a 19), casi quema 34 % | **nivel 22 a 100 (tope 1,25 a 4,00)**: quema 25 % (12 a 30), casi quema 44 % (37 a 47), ganancia +1.720 |

## Robustez

1. **Por año de `t2`**: ningún tramo es frágil (ninguno concentra más del 70 % de sus quemadas en un año). Pero todas las quemadas salen de dos años: 2022 y 2025 (en el tramo 1,125–1,25: 53 y 89 de 144; 2023 no tiene ninguna y 2024 casi ninguna). Son dos mercados malos, no cuatro: el 0 % del verde y el 1 % a 7 % de la amarilla se apoyan en pocos episodios.
2. **Mitades de N** (160 a 170 y 171 a 180): la zona de ningún tramo cambia. En el borde, 1,000–1,125 da 0,7 % y 1,2 %; 1,25–1,375 da 10,4 % y 13,8 % (queda roja en las dos).
3. **`s0` contra `s1 + s2`** (pérdida máxima 150 a 300, topes hasta 1,0): 0 % de quema en los cuatro tramos verdes en las dos; la casi quema coincide dentro de 1 a 4 puntos.

## Qué decide cada resultado (criterio anotado antes)

- **(a) Nivel 10 (tope 0,85): sigue en verde** (0 de 2.095 en su tramo; 0 de 8.441 en toda la zona verde). Lo que cambia es la casi quema: en 0,75–0,875 es 26,5 % (la cuenta baja de 1.500 en algún momento del año en 1 de cada 4), contra 13 a 24 % en la tabla antigua.
- **(b) Plan de subir hasta ~26 (tope 1,41): cambia.** Los tramos 1,25–1,375 y 1,375–1,5 pasan de 10 % de quema (12,0 % y 16,4 %), así que el nivel 26 ya es roja. La amarilla termina en tope 1,25 (nivel 21).
- **(c) Techo para cuenta real: sigue en nivel 14 (tope 1,0).** Es el tope más alto con quema ≤ 0,5 %; el tramo siguiente ya quema 1,0 %.
- **(d) Cambios propuestos, sin aplicar:**
  1. `scripts/config.py`, comentario de zonas (líneas 273 a 284): reemplazar la tabla por la de arriba (verde 0 a 14, amarilla 15 a 21, roja 22 a 100). `NIVEL_RIESGO` queda en 10.
  2. `scripts/X1_demo.py:51`: `PASOS_NIVEL = (10, 14, 18, 21)`, techo de demo 21 (tope 1,235, cupo 14 con equity 3.000 y pérdida máxima 250; quema ~7 % del tramo), en vez de `(10, 14, 18, 22, 26)`. Lo corre Windows: solo aplica cuando Mauricio reinicie X1 con `correr`; no rompe el conteo de las 4 semanas.
  3. `docs/plans/x5v4_p5_demo.md`: tabla de pasos (quitar 22 y 26, agregar 21 como techo de demo; la quema del paso 3, nivel 18, pasa de "~2 %" a "~1 a 7 %"), techo de demo 21 y techo de real 14 (sin cambio), y una nota: con N de 160 a 180 la casi quema del verde es 13 a 31 %, no 13 a 24 %.
