# `[X5V4-P3]` Dónde empieza la quema: tope de 0,5 a 3,0 y pérdida máxima de 150 a 400 (BTCUSD, 2026-12-04)

Análisis: `caffeinate -i python X5/verificaciones_v4/15_p3_quema.py` (CSV en `resources/x5/v4_c1/p3_*.csv`). Datos: `resources/x5/v4/BTCUSD_s1/`, 10.000 iteraciones × 5 configuraciones = 50.000 simulaciones a 365 días, capital 3.000.
Rangos de esta corrida en `scripts/X5_sampleo_config.py` (tope 0,5 a 3,0; pérdida máxima 150 a 400; 5 % sin tope como control). Control de calidad: 49 OK, 2 avisos, 0 fallas.

## Resultado por tramo de tope (todas las pérdidas máximas juntas)

| tope | quema | casi quema (valor < mitad del capital) | ganancia media | peor 10 % (CVaR) |
|---|---|---|---|---|
| 0,50–0,75 | 0 % | 13 % | +718 | −1.575 |
| 0,75–1,00 | 0 % | 24 % | +851 | −2.188 |
| 1,00–1,25 | 1,9 % | 26 % | +1.074 | −2.666 |
| 1,25–1,50 | 8,5 % | 30 % | +1.141 | −2.959 |
| 1,50–1,75 | 12,3 % | 32 % | +1.176 | −2.989 |
| 2,00–2,25 | 16,6 % | 33 % | +1.234 | −3.000 |
| 2,75–3,00 | 19,3 % | 36 % | +1.275 | −3.000 |
| sin tope | 20,1 % | 34 % | +1.393 | −3.000 |

1. **La quema empieza justo sobre tope 1,0.** Hasta 1,0 es 0 % (en esta corrida y en `BTCUSD_s0`); en 1,0–1,25 ya es 1,6 a 2,4 % con las tres pérdidas máximas, y sube hasta clavarse en ~19 % desde tope 2,5. Pasado 2,0 no se gana más seguridad ni mucha más ganancia: el tope deja de actuar.
2. **El tope más alto que aún no quema es 1,0** (tramo 0,75–1,00: 0 de 4.582 simulaciones). Su ganancia media es +851 (+969 en el tramo 0,9–1,0 de `s0`) con 24 % de casi quema.
3. **Pasar de 1,0 cuesta más de lo que da**: 1,0–1,25 suma ~+220 de ganancia media a cambio de empezar a quemar (1,9 %) y subir la cola (CVaR −2.188 a −2.666).
4. **La pérdida máxima no mueve el punto de quiebre**: en los tres tramos (150–233, 233–317, 317–400) la quema empieza en 1,0–1,25. Sí mueve el colchón: a igual tope, pérdida máxima mayor baja la casi quema (tope 0,5–0,75: 18 % con 150–233, 13 % con 233–317, 8,5 % con 317–400) y la ganancia (+828, +705, +618), porque caben menos Órdenes Abiertas.
5. **Por año el colchón varía mucho** (son ~4 años de mercado): en tope 0,5–0,75 con pérdida máxima 150–233, casi quema 30 % en los futuros de 2022, 0 % en 2023, 6 % en 2024 y 41 % en 2025 (ganancia media −898 ese año).

## Zonas de `NIVEL_RIESGO` (`scripts/config.py`)

`tope = 0,5 + 3,5 × NIVEL_RIESGO / 100` (0 → 0,5 y 100 → 4,0). Quema = % de cuentas quemadas en el año; casi quema = % cuyo valor bajó de la mitad del capital (bajo 1.500) en algún momento; ganancia = ΔP&L medio a 365 días (USD, capital 3.000, spread 0). Cada celda es el promedio de la zona y, entre paréntesis, el rango entre sus tramos.

| Zona | `NIVEL_RIESGO` | Tope | Quema | Casi quema | Ganancia media |
|---|---|---|---|---|---|
| Verde | 0 a 14 | 0,50 a 0,99 | 0 % | 18 % (13 a 24) | +783 |
| Amarilla | 15 a 28 | 1,03 a 1,48 | 5 % (2 a 9) | 28 % (26 a 30) | +1.108 |
| Roja | 29 a 100 | 1,52 a 4,00 | 17 % (12 a 19) | 34 % (32 a 36) | +1.242 |

La roja resume solo hasta tope 3,0 (nivel 71): sobre eso no se simuló, y desde tope 2,5 (nivel 57) ya equivale a no tener tope.

Detalle por tramo (todas las pérdidas máximas juntas; entre 4.582 y 4.851 simulaciones cada uno):

| `NIVEL_RIESGO` | Tope | Quema | Casi quema | Ganancia media | Peor 10 % (CVaR) |
|---|---|---|---|---|---|
| 0 a 7 | 0,50–0,75 | 0 % | 13,4 % | +718 | −1.575 |
| 7 a 14 | 0,75–1,00 | 0 % | 23,7 % | +851 | −2.188 |
| 14 a 21 | 1,00–1,25 | 1,9 % | 26,2 % | +1.074 | −2.666 |
| 21 a 29 | 1,25–1,50 | 8,5 % | 29,6 % | +1.141 | −2.959 |
| 29 a 36 | 1,50–1,75 | 12,3 % | 31,6 % | +1.176 | −2.989 |
| 36 a 43 | 1,75–2,00 | 15,7 % | 33,0 % | +1.204 | −3.000 |
| 43 a 50 | 2,00–2,25 | 16,6 % | 33,4 % | +1.234 | −3.000 |
| 50 a 57 | 2,25–2,50 | 16,6 % | 33,7 % | +1.291 | −3.000 |
| 57 a 64 | 2,50–2,75 | 18,8 % | 34,2 % | +1.273 | −3.000 |
| 64 a 71 | 2,75–3,00 | 19,3 % | 35,5 % | +1.275 | −3.000 |
| sin tope | — | 20,1 % | 33,7 % | +1.393 | −3.000 |

## Para demo

- Mauricio elige siempre `NIVEL_RIESGO`; el valor por defecto es 10 (tope 0,85, verde) y piensa subir por pasos hasta ~26 (tope 1,4, amarilla).
- Propuesta de Claude, sin confirmar: techo 1,4 en demo (no hay costo real de quemar, pero 4 semanas por paso no detectan una quema de 2 a 9 % anual) y techo **14 (tope 1,0)** para cuenta real: lo único sin quema en la simulación.
- Con pérdida máxima 250: dentro del verde, cada +0,25 de tope suma unos +130 de ganancia media y ~+10 puntos de casi quema.
