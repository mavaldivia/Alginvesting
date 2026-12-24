# Archivo de X5 v5: validación en un tramo apartado

Scripts y pruebas de cuando el loop aprendía con el primer 90 % de los datos y apartaba el 10 % final para validar
(`[X5V5-D6]`, `[X5V5-G4]` y la curva del tramo del panel, `[X5V5-C2]`). Desde el 2026-12-23 (`[X5V5-R1]`) ese tramo ya no
existe: cada activo se prueba de su primera vela a la última, sin periodo de validación.

Quedan aquí como referencia, por si algún día se vuelve a apartar un tramo. **No funcionan con el código de hoy**: leen
`reservado_desde` de la ficha, la carpeta `reservado/` de cada corrida, `corridas_reservado.parquet` y `met.tramo_final`,
que se quitaron. Las pruebas no están en `tests/`, así que `pytest tests/` no las corre.

- `X5V5_validar.py` y `test_x5v5_validar.py`: validar la mejor en el tramo, una sola vez por candidata.
- `X5V5_brecha.py` y `test_x5v5_brecha.py`: brecha entre el aprendizaje y el tramo final de cada hipótesis.
- `X5V5_panel_reservado.py` y `test_x5v5_panel_reservado.py`: línea del tramo reservado y `validacion.json` del panel.

El protocolo congelado de la única candidata que se validó (BTCUSD H015) sigue en `X5/v5/validacion/`.
