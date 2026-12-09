# `[X5V4-Q3]` Tope según cómo viene la cuenta contra la fija de la demo (BTCUSD, 2026-12-08)

Script: `caffeinate -i python X5/verificaciones_v4/20_q3_regla_cuenta.py correr|analizar --semilla 0 --n 10000` (rama `x5v4-q2-tope-cuenta`, junto al código de `[X5V4-Q2]`). Tablas en `resources/x5/v4_q3/BTCUSD_s0/` (`q3_configs.csv`, `q3_criterio.csv`).
Regla y criterio: `decisiones.md` (2026-12-07 — X5V4-Q1), aprobados antes de calcular.

**Datos**: las primeras 10.000 iteraciones de `BTCUSD_s0` (mismos `t`, `t2`, `N`, soportes y velas que `[X5V4-P4]`; minutos reales de esa hora solo cuando el orden dentro de la hora cambia el resultado), 4 configuraciones cada una = 40.000 simulaciones a 365 días, capital 3.000. Cambia solo el tope. La fija es la de la demo: `A` 3, `B` 1,5, pérdida máxima 250, tope 0,85. A, B y C usan 0,85 como base. Se usaron 10.000 de las 50.000 iteraciones porque la precisión la limitan los ~46 meses de `t2` (el intervalo se arma remuestreando meses completos), no el número de iteraciones; la corrida de 50.000 habría tomado unas 16 h.

## Por configuración

| | quemadas | casi quema (valor < 1.500) | ganancia media | peor 10 % (CVaR) | OA máximas (prom.) |
|---|---|---|---|---|---|
| fija | 0 | 22,6 % | +970 | −2.090 | 12,4 |
| A (solo protege) | 0 | 18,1 % | +880 | −1.805 | 11,3 |
| B (protege y sube) | 0 | 20,5 % | +946 | −1.919 | 12,6 |
| C (protege más rápido) | 0 | 15,8 % | +840 | −1.709 | 10,6 |

## Cada regla contra la fija (diferencia pareada por iteración; intervalo del 90 % en bloques de mes de `t2`)

| | A | B | C |
|---|---|---|---|
| Ganancia, diferencia media (USD) | −90 [−133; −47] | −24 [−49; −2] | −131 [−191; −71] |
| Casi quema, diferencia (puntos) | −4,5 (sup. −3,0) | −2,1 (sup. −1,4) | −6,7 (sup. −4,8) |
| Peor 10 % (CVaR), diferencia | +285 | +171 | +381 |
| Ganancia por año 2022 / 2023 / 2024 / 2025 | −89 / −96 / −280 / +123 | −51 / +8 / −87 / +33 | −102 / −165 / −407 / +184 |
| (1) ganancia mayor con límite inferior sobre 0 | no | no | no |
| (2) 0 cuentas quemadas | sí | sí | sí |
| (3) casi quema: límite superior a lo más +1 punto | sí | sí | sí |
| (4) ganancia mayor en al menos 3 de 4 años | no (1) | no (2) | no (1) |

## Veredicto

**Ninguna variante cumple las cuatro condiciones, así que la regla se descarta** (criterio de `[X5V4-Q1]`). No se repite con `BTCUSD_s2` (no hay ganadora que confirmar) ni se extiende a las 50.000 iteraciones: en las tres variantes el intervalo de la diferencia de ganancia queda entero bajo 0 y la condición (4) falla por años, así que más iteraciones no cambian el signo.

1. **La regla hace lo que promete, pero cuesta más de lo que protege.** Baja la casi quema entre 2 y 7 puntos y mejora el peor 10 % entre 171 y 381 USD, y a cambio pierde entre 24 y 131 USD de ganancia media (pierde en 2022 a 2024 y gana en 2025, el año con más casi quemas en `P4_resultados.md`).
2. **El costo es el del riesgo (a) anotado en `[X5V4-Q1]`**: recortar el cupo cuando la cuenta cae deja de comprar justo cuando el precio está más bajo. Donde más pierde es 2024 (−87 a −407); no se investigó por qué ese año.
3. **Orden de las variantes**: cuanto más rápido protege, más costo y más seguridad (C, luego A, luego B). B, que además sube el cupo con la ganancia, es la que menos pierde (−24) y la que menos protege (−2,1 puntos).
4. **Lectura aproximada, no probada**: en `P4_resultados.md` bajar el tope fijo de 1,0 a 0,5 quitaba ~16 puntos de casi quema a cambio de ~260 USD (unos 16 USD por punto, con parámetros sorteados y no los de la demo). Aquí B cede ~12 USD por punto y A y C ~20. No se midió la fija con tope menor sobre las mismas iteraciones, así que no se sabe si B le ganaría a simplemente bajar el tope; si interesa, cuesta unas 2 h por tope.

Límite: el examen final (`t` desde 2026-04-01) ya lo habían visto `[X5V4-P1]`, `[X5V4-P3]` y `[X5V4-P4]`, y las iteraciones son las mismas de P4; son ~4 años de mercado y solo BTCUSD.
