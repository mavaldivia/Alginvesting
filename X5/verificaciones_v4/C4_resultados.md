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
- **No se eligió con el bloque de validación**, pero se ve que `alpha` = 10 queda mejor allá afuera (ΔP&L 0,40 a 0,41; mayor caída hasta 0,254 con `128x64x32`; AUC 0,80): sigue perdiendo en AUC y en mayor caída, y ganar en ΔP&L exigiría un criterio de elección que no estaba escrito. Eso motivó la ronda 3 (abajo).
- Entre semillas la dispersión es chica (ΔP&L ±0,02, AUC ±0,01), así que el resultado no es suerte de inicialización.

## Ronda 3 (2026-12-10): tampoco gana

Script: `caffeinate -i python X5/verificaciones_v4/21_c4_ronda3.py` (CSV `c4_r3_*.csv` en `resources/x5/v4_c2/`). Criterio y límites anotados antes en `decisiones.md` (2026-12-10); mismo criterio de victoria que la ronda 2. Cambios: `alpha` de 10, 30 y 100 (3 tamaños × 3 semillas) y ajuste elegido por validación cruzada anidada por bloques de tiempo dentro del entrenamiento de cada pliegue, sin mirar el bloque de validación.

| Medida | Árboles | Red elegida (anidada) | Δ | Bloques que gana (de 3) |
|---|---|---|---|---|
| ΔP&L (R²) | 0,3741 | 0,3739 | −0,0001 | 1 |
| mayor caída (R²) | 0,2662 | 0,1555 | −0,1108 | 0 |
| casi quemar (AUC) | 0,8323 | 0,7887 | −0,0436 | 1 |

Veredicto por el criterio escrito: **no gana** (empata en ΔP&L, pierde en las otras dos). Por bloque (red / árboles): ΔP&L 0,341 / 0,346, 0,371 / 0,425, 0,380 / 0,342; mayor caída −0,336 / −0,277, 0,357 / 0,531, 0,213 / 0,315; AUC 0,900 / 0,891, 0,905 / 0,922, 0,853 / 0,862.

- **La elección anidada es ruidosa**: eligió 64×64 con `alpha` 10, 100 y 30 según el pliegue; el error anidado casi no distingue entre ajustes (por ejemplo 0,604 a 0,665 en el primer pliegue).
- **No es culpa de la regla de elección**: ningún ajuste de la grilla, ni mirando afuera, cumple el criterio. El mejor fijo (128×64×32, `alpha` 10) da R² 0,407 en ΔP&L (+0,033, solo informativo) pero 0,254 en mayor caída (contra 0,266) y AUC 0,797 (contra 0,832). Los demás están en 0,17 a 0,24 y AUC 0,78 a 0,80.
- **Ordena peor las 5 configuraciones de una iteración** que los árboles: R² dentro de iteración 0,034 en ΔP&L y 0,230 en mayor caída (árboles 0,108 y 0,406); elegir con la red gana +184 USD contra +406 de los árboles (techo +777). Con `alpha` fuerte la red aplana el efecto de `y`.
- Ajustes de red probados en total: 63 (9 + 27 + 27, con 9 repetidos de `alpha` 10).

**Consecuencia (decidida antes de calcular):** la sección de redes se detiene; no hay ronda 4 en BTCUSD. Se vuelve a probar `[X5V4-C4]` cuando haya datos recolectados de un activo nuevo, una acción (por ejemplo TSLA).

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

## TSLA (2026-12-14, `[X5V4-F4f]`): tampoco gana

Una sola ronda, con el criterio anotado antes en `decisiones.md` (2026-12-14). Solo entrenamiento: 105.800 configuraciones de 21.160 iteraciones; el examen final no se abrió. Tardó unos 9 minutos.

    caffeinate -i python X5/verificaciones_v4/16_c2_rivales.py --activo TSLA
    caffeinate -i python X5/verificaciones_v4/21_c4_ronda3.py --activo TSLA

| Medida | Árboles | Red elegida (anidada) | Δ | Bloques que gana (de 3) |
|---|---|---|---|---|
| ΔP&L (R²) | 0,316 | 0,302 | −0,014 | 2 |
| mayor caída (R²) | 0,221 | 0,179 | −0,041 | 2 |
| casi quemar (AUC) | 0,836 | 0,804 | −0,033 | 0 |

- En ΔP&L y mayor caída la red gana 2 bloques y pierde con todas las filas juntas. En el bloque 0 la elección tomó `32x32` con `alpha` 100 y rindió mal (ΔP&L 0,221 contra 0,349; mayor caída 0,109 contra 0,256).
- Mirando afuera (solo informativo), `alpha` 10 fijo supera a los árboles en ΔP&L (0,340) y en mayor caída (0,223 a 0,232), pero no en casi quemar (AUC 0,819 a 0,823). Ningún ajuste de la grilla cumple las tres.
- Ordena peor las 5 configuraciones de una iteración: R² 0,005 contra 0,033 en ΔP&L; elegir con la red gana +93 USD contra +165 de los árboles (techo +684).
- Rivales (`[X5V4-C2]` en TSLA): la mejor fija con colchón 0,15 es tope 0,50 a 0,75 y pérdida máxima 158 a 200 (+399 USD, 11,1 % de casi quemar). Con solo el estado de hoy, los árboles eligen esa misma celda en el 97 % de los casos (+397 USD), y agregar `s_t` a `y` no sube el R² (−0,016).

## ETHUSD (2026-12-16, `[X5V4-F4f]`): tampoco gana

Una sola ronda, con el mismo criterio que en TSLA (anotado antes en `decisiones.md`, 2026-12-14). Solo entrenamiento: el examen final no se abrió.

    caffeinate -i python X5/verificaciones_v4/16_c2_rivales.py --activo ETHUSD
    caffeinate -i python X5/verificaciones_v4/21_c4_ronda3.py --activo ETHUSD

| Medida | Árboles | Red elegida (anidada) | Δ | Bloques que gana (de 3) |
|---|---|---|---|---|
| ΔP&L (R²) | 0,542 | 0,484 | −0,058 | 0 |
| mayor caída (R²) | 0,355 | 0,290 | −0,064 | 0 |
| casi quemar (AUC) | 0,881 | 0,852 | −0,029 | 0 |

- Pierde las tres medidas y en ningún bloque (en TSLA ganaba 2 bloques en dos medidas). Elegidos por la validación anidada: `64x64` con `alpha` 10 en el bloque 0 y `64x64` con `alpha` 30 en los bloques 1 y 2.
- Ningún ajuste de la grilla le gana a los árboles, ni mirando afuera: el mejor (`64x64`, `alpha` 10) da R² 0,509 en ΔP&L, 0,319 en mayor caída y AUC 0,860.
- Ordena peor las 5 configuraciones de una iteración: R² 0,031 contra 0,121 en ΔP&L y 0,286 contra 0,449 en mayor caída; elegir con la red gana +168 USD contra +272 de los árboles (techo +596).
- Rivales (`[X5V4-C2]` en ETHUSD): la mejor fija con colchón 0,15 gana +258 USD con 12,6 % de casi quemar (con colchón 0,25, +313 y 23,6 %). Con solo el estado de hoy, los árboles no le ganan a la fija (Δ −7 y +30 USD, intervalos del 90 % que incluyen el 0). La regresión sí sube la ganancia media (+55 y +70 USD, intervalos sobre 0) pero con cuentas quemadas (1,0 % y 2,3 % contra 0 % de la fija). Agregar `s_t` a `y` no mejora el R² (−0,006 en ΔP&L), igual que en BTCUSD y TSLA; con `h_t` llega a 0,542 y con soportes a 0,782.

**Consecuencia**: la red no gana en TSLA ni en ETHUSD, así que por lo anotado en `[X5V4-F4f]` la sección de redes sigue detenida (`[X5V4-C5]` en adelante no se retoma por este camino).
