# `[X5V4-C4]` Red evaluadora: red neuronal contra los árboles de `[X5V4-C2]` (BTCUSD, 2026-12-07)

Script: `caffeinate -i python X5/verificaciones_v4/19_c4_evaluadora.py` (CSV `c4_*.csv` en `resources/x5/v4_c2/`; unos 4 minutos). Mismos datos y pliegues que
`[X5V4-C2]`: solo el entrenamiento de `[X5V4-B4]` (42.939 iteraciones, 214.695 configuraciones; el examen final no se abrió), se entrena con dos bloques de `t` y se predice el tercero.
Entradas `s_t` + `h_t` + `y` (14 variables); salidas ΔP&L, mayor caída y casi quemar. Red: `MLPRegressor` de scikit-learn (propagación hacia adelante, ReLU, Adam, una salida por resultado).
Rival: árboles sumados con las mismas entradas (R² 0,374 en ΔP&L, 0,266 en mayor caída, AUC 0,832).

**Criterio escrito antes de calcular**: la red gana si supera a los árboles en las tres medidas con todas las filas juntas y, en cada medida, en al menos 2 de los 3 bloques.

## Veredicto: la red no gana

| Medida | Árboles | Red (`32x32`, `alpha` 1) | Δ | Bloques que gana (de 3) |
|---|---|---|---|---|
| ΔP&L (R²) | 0,374 | 0,377 | +0,003 | 1 |
| mayor caída (R²) | 0,266 | 0,212 | −0,054 | 1 |
| casi quemar (AUC) | 0,832 | 0,783 | −0,049 | 1 |

Por bloque (red / árboles): ΔP&L 0,322 / 0,346, 0,482 / 0,425, 0,328 / 0,342; mayor caída −0,358 / −0,277, 0,532 / 0,531, 0,224 / 0,315; AUC 0,897 / 0,891, 0,906 / 0,922, 0,801 / 0,862.
El bloque 0 (el más antiguo) es malo para los dos en mayor caída (R² negativo).

El ajuste (tamaño de capas y regularización) se eligió por el error en el tramo final de `t` del propio entrenamiento, nunca por el bloque de validación. Con todas las filas juntas, ΔP&L empata y las otras dos medidas pierden.

## Cómo se llegó (dos rondas, 36 ajustes de red)

- **Ronda 1**: el tramo interno que corta el entrenamiento se separó al azar por `id`. La red perdió en las tres medidas y los tres bloques (mejor `128x64x32`: R² 0,221, 0,153 y AUC 0,798). El error interno (0,35) era mucho mejor que el de afuera:
  las iteraciones vecinas en `t` comparten estado y soportes, así que ese tramo no detectaba el sobreajuste.
- **Ronda 2** (la de arriba): tramo interno por tiempo (15 % más reciente del entrenamiento, con un hueco del 1 % antes) y regularización `alpha` de 1e-4, 1 y 10 (la penalización de scikit-learn se reparte por lote: 1e-4 casi no regulariza). El criterio no cambió.
- **No se eligió con el bloque de validación**, pero se ve que `alpha` = 10 queda mejor allá afuera (ΔP&L 0,40 a 0,41; mayor caída hasta 0,254 con `128x64x32`; AUC 0,80): sigue perdiendo en AUC y en mayor caída, y ganar en ΔP&L exigiría un criterio de elección que no estaba escrito. Una ronda 3 con ese criterio es opción de Mauricio, no se hizo.
- Entre semillas la dispersión es chica (ΔP&L ±0,02, AUC ±0,01), así que el resultado no es suerte de inicialización.

## Diagnóstico para `[X5V4-C5]` (no entra en el criterio): ¿ordena bien las 5 configuraciones de una iteración?

Las 5 configuraciones de una iteración comparten estado, futuro y soportes y difieren solo en `y`: es la señal que usaría una red decisora. Fuera de muestra:

| Modelo | R² dentro de iteración, ΔP&L | R² dentro de iteración, mayor caída | Gana al elegir con el modelo (USD) |
|---|---|---|---|
| árboles | 0,108 | 0,406 | +406 |
| red (`32x32`, `alpha` 1) | 0,083 | 0,389 | +396 |
| red (`128x64x32`, `alpha` 10) | 0,102 | 0,390 | +386 |
| elegir la mejor de las 5 (techo) | | | +777 |

"Gana al elegir" es el ΔP&L medio de la configuración de mayor ΔP&L predicho menos el de una configuración cualquiera. Ojo: con `h_t` como entrada, el modelo ya conoce el futuro (es el techo de `[X5V4-C3]`), no una decisión posible hoy.
La red y los árboles ordenan casi igual; el ordenamiento es flojo (R² de 0,08 a 0,11 en ΔP&L): el efecto de `y` dentro de un mismo futuro es pequeño comparado con el ruido de los soportes.

## Errores por tipo de futuro (red `32x32`, `alpha` 1 = promedio de 3 semillas; error absoluto medio y sesgo en USD)

| Grupo | Real medio ΔP&L | MAE red / árboles | Sesgo red / árboles |
|---|---|---|---|
| futuro de 2022 | +654 | 1.194 / 1.242 | −82 / +60 |
| 2023 | +1.694 | 1.174 / 1.230 | −148 / +40 |
| 2024 | +1.789 | 1.396 / 1.487 | −160 / +94 |
| 2025 | −1.092 | 823 / 815 | +55 / −11 |
| volatilidad calma | −163 | 971 / 1.004 | −57 / +6 |
| media | +1.392 | 1.106 / 1.168 | −98 / +66 |
| volátil | +1.186 | 1.376 / 1.425 | −106 / +67 |
| dirección baja | −1.031 | 861 / 863 | +35 / −23 |
| lateral | +1.769 | 1.332 / 1.399 | −150 / +106 |
| alza | +1.677 | 1.261 / 1.334 | −145 / +56 |

- En ΔP&L la red tiene un error absoluto un poco menor que los árboles en casi todos los grupos (≈ −4 %), con sesgo negativo (subestima las ganancias en futuros buenos) y los árboles con sesgo positivo.
- En mayor caída el error es casi el mismo (por ejemplo futuro de baja: 1.651 contra 1.585 USD, sobre un real medio de 2.935) y la red es peor en AUC de casi quemar, sobre todo en el bloque 2.
- Los dos fallan donde el resultado es más grande: futuros laterales o de alza y años 2023 y 2024 (error de 1.200 a 1.500 USD sobre ganancias de 1.700), y mejor en futuros de baja y en 2025 (año malo, error ≈ 820).

## Límites

- `h_t` es el futuro real de cada iteración: esto mide cuánto aporta una red cuando se conoce el futuro, igual que la Tabla A de `[X5V4-C2]`. Los mismos futuros `t2` aparecen en el entrenamiento y la validación bajo otro `t`.
- Solo BTCUSD, 4 años, 3 bloques de tiempo: los años son lo único independiente. Los intervalos no se calcularon; el criterio es por bloques.
- El examen final sigue sin abrirse en este ítem, pero ya no es virgen por `[X5V4-P1]`, `[X5V4-P3]` y `[X5V4-P4]` (`decisiones.md`).
- Sin los soportes como entrada (`[X5V4-D1]` los agregará); con ellos los árboles de `[X5V4-C2]` llegan a R² 0,67.
