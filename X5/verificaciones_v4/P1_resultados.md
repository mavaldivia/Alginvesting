# `[X5V4-P1]` ¿Cambia la mejor configuración rápida según el estado? (BTCUSD, 2026-12-04)

Script: `caffeinate -i python X5/verificaciones_v4/13_politica_tabulada.py` (CSV en `resources/x5/v4_c1/p1_politica_tabulada.csv`). Datos: las 250.000
configuraciones de `resources/x5/v4/BTCUSD_s0/entrenamiento/contexto.parquet`. Criterio J = 0,5·media + 0,5·CVaR 10 % del ΔP&L (cuenta quemada cerrada).

**Política probada**: "tramo del estado → celda (pérdida máxima × tope)", con el estado del inicio del futuro (`s2_*`, una variable a la vez, terciles).
Se prueba fuera de muestra por semestres de `t2`, con purga de H días y a H = 90 y 365 días. A y factor_B no se incluyen: no mueven el resultado (C1).

## Resultado

| | Resultado |
|---|---|
| Mejor celda por tercil, 5 variables × 3 terciles × 2 horizontes (30 casos) | **la misma en los 30: pérdida máxima 233–300 con tope 0,50–0,67** |
| Política contra la mejor fija, fuera de muestra (Δ medio de J, por variable) | −164 a 0 (H = 90) y −262 a −44 (H = 365); solo 5 semestres de 80 con Δ > 0 |
| Placebo (tramos al azar) | Δ −9 ± 11 (H = 365), 0 (H = 90): sin señal, la política no cambia nada |

Ranking global de J (H = 365): mejor es tope 0,50–0,67 con PM 233–300 (−340); luego PM 167–233 (−413), PM 100–167 (−483); el tope 0,67–0,83 queda en −497 a −617,
0,83–1,00 en −639 a −743 y sin tope en −807 a −978. Ordenado casi sin excepción: **menos tope y más pérdida máxima es mejor**.

## Qué significa

1. **El estado del mercado no cambia la mejor configuración** (en BTCUSD, 4 años, estas 5 variables y estas 2 perillas): la misma celda gana en todos los tramos, y cuando la
   política se aparta de ella pierde. El año del futuro pesa más que cualquier configuración (C1: 2025 pierde con todas), y eso no se anticipa con la volatilidad de hoy.
2. **La mejor celda está en el borde del rango sorteado** (tope 0,50 es el mínimo; PM 300 el máximo): el óptimo real puede estar más allá. Es lo que falta explorar.
3. Lo que sí es claro y útil: **pasar de "sin tope, PM 200" (X1 hoy) a "tope 0,50–0,67, PM 233–300"** mejora J en unos 470 USD y quema 0 cuentas en vez de 17,7 %.
