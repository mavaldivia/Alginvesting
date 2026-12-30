# Operar con la mejor hipótesis: qué quedó hecho (`[X5V5-W1]` a `W3`, 2026-12-29)

El paso a paso para Windows está en [`windows_w1_w3.md`](windows_w1_w3.md).

## En corto

1. `X0 --solo-datos` deja los datos.
2. El loop de X5 v5 deja la mejor hipótesis de cada activo en `X5/v5/mejores/{ACTIVO}.json`, que viaja por git.
3. `X1 --hipotesis` lee ese archivo y opera con esa política.

## W1: modo solo datos de X0

`python scripts/X0_data_supports.py --solo-datos`: por cada activo actualiza velas H1 y M1, ticks, horarios y X3; al final X2; espera 60 minutos (`X0_PAUSA_SOLO_DATOS_MIN`) y repite hasta Ctrl+C. No busca soportes ni toca `resources/conjuntos_N/`.

## W2: exportar la mejor

`scripts/X5V5_exportar.py`. El archivo dice qué `H###.py` es, su huella, la combinación ganadora, la semilla de la corrida guardada y el nivel de riesgo. Lo actualiza el cierre de cada iteración del loop, y viaja con las hipótesis en su commit (falta `git push`).

- `python scripts/X5V5_exportar.py`: exporta a mano (por ejemplo tras un cambio de criterio).
- `python scripts/X5V5_exportar.py --verificar`: recorre lo exportado y lo compara con la corrida guardada. Hoy las 8 dan las mismas compras y cierres.

## W3: X1 con la hipótesis

`scripts/X1_hipotesis.py` calcula; X1 pone las órdenes con sus funciones de siempre.

- **Al partir** (y al reiniciar o cambiar de hipótesis) recorre toda la historia con el motor del backtesting. Algunas mejores guardan memoria interna (cuándo regeneraron, desde cuándo parten), y así queda igual que en la corrida.
- **Cada vela H1** arma el estado y llama a la política: niveles, `A`, `factor_B`, pérdida máxima. La última vela se la pide a MT5.
- **Saldo y caída**: los de la cuenta real completa. La caída se mide desde que parte este modo.
- **Pausa por stop**: por activo, como en el backtesting.
- **Acciones**: fuera de la sesión regular no pone ni reemplaza OE.
- **Sin archivo exportado o sin datos al día**: no pone OE nuevas, las que hay quedan, y las OA se siguen cuidando.
- **Cambio de mejor**: tras un `git pull`, la toma sola en menos de un minuto (al abrir la vela siguiente o al cambiar el archivo).
- **Estado**: `resources/x1/hipotesis/{ACTIVO}.json`.

## En qué puede diferir del backtesting

- El bróker tiene spread, rechazos y límites que la simulación no tiene.
- La cuenta es una sola y real: en las hipótesis que miran el valor de la cuenta o las OA, las decisiones se separan de la corrida a medida que la cuenta se separa.
- Con los 8 activos, cada uno cuenta con toda la cuenta: el riesgo conjunto no está probado (`[X5V5-M1]`).
- Si una mejor empieza a usar la historia de X2 (`x2_...`), en Windows no se actualiza (`X5V5_x2_historia.py` se corre en el Mac). Hoy ninguna la usa.

## Cómo se probó en el Mac

MT5 simulado (`tests/test_x1_hipotesis.py`): las 8 mejores deciden en X1 lo mismo que el motor durante 300 velas, con un reinicio a la mitad, y el loop real de X1 pone las OE de BTCUSD y ETHUSD en sus niveles. Contra MT5 de verdad no se ha probado: eso es `[X5V5-W4]`.
