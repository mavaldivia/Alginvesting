# `[X5V4-P4]` Función biobjetivo: no quemar la cuenta + ganar lo más posible (BTCUSD, 2026-12-04)

Módulo: `scripts/X5V4_objetivo.py` (`evaluar`, `frontera`, `elegir`; `tests/test_x5v4_objetivo.py`). Análisis: `caffeinate -i python X5/verificaciones_v4/14_biobjetivo.py`
(CSV en `resources/x5/v4_c1/p4_*.csv`). Datos: 250.000 simulaciones a 365 días, capital 3.000.

**Los dos objetivos** (no se mezclan en un número): seguridad = probabilidad de quemar la cuenta (`p_quemar`) y, como colchón, probabilidad de que el valor
baje de la mitad del capital (`p_casi`; necesaria porque con tope casi nunca se quema: 1 de 167.000); ganancia = ΔP&L medio. El riesgo aceptado lo fija Mauricio y
se maximiza la ganancia dentro de él.

## Resultado

| tope | pérdida máx. | quema | casi quema | ganancia media | peor 10 % (CVaR) |
|---|---|---|---|---|---|
| 0,5–0,6 | 233–300 | 0 % | 9 % | +708 | −1.339 |
| 0,6–0,7 | 233–300 | 0 % | 14 % | +806 | −1.594 |
| 0,7–0,8 | 233–300 | 0 % | 19 % | +878 | −1.838 |
| 0,9–1,0 | 233–300 | 0 % | 25 % | +969 | −2.308 |
| 0,9–1,0 | 167–233 | 0 % | 28 % | +992 | −2.416 |
| sin tope | 233–300 | 21 % | 35 % | +1.386 | −3.000 |

1. **Cualquier tope entre 0,5 y 1,0 deja la quema en 0 %**; sin tope sube a 13–21 %. Cada 5 puntos más de "casi quema" compran unos +100 USD de ganancia media.
2. **La frontera real está sin explorar**: entre tope 1,0 (0 % de quema) y sin tope (21 %) hay un punto donde la quema empieza. El mejor equilibrio es el tope más alto
   que aún no quema, y el rango sorteado terminaba en 1,0.
3. Por año el colchón varía mucho: en la celda de tope 0,6–0,7 casi se quema en 24 % de los futuros de 2022, 0 % de 2023, 3 % de 2024 y 34 % de 2025.
4. **El estado no ayuda a mantener el colchón**: el riesgo de casi quemar por tercil de volatilidad es 12 / 4 / 11 % (tope 0,5–0,6), sin orden (no sube con la volatilidad);
   con ~4 años es el efecto de qué años cayeron en cada tercil, no una regla. Confirma `P1_resultados.md`.
