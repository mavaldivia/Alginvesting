# `[X5V4-C2]` Rivales a vencer: mejor configuración fija y modelo simple (BTCUSD, 2026-12-06)

Script: `caffeinate -i python X5/verificaciones_v4/16_c2_rivales.py` (CSV en `resources/x5/v4_c2/`). Datos: `resources/x5/v4/BTCUSD_s0/`, solo la parte de
entrenamiento de `[X5V4-B4]` (42.939 iteraciones, 214.695 configuraciones; el examen final no se abrió), validación cruzada por 3 bloques de `t`.
Modelos: regresión (Ridge con términos de segundo grado) y árboles sumados (HistGradientBoosting, 200 árboles de 15 hojas).

## Tabla A: el modelo simple como evaluador (fuera de muestra)

| Entradas | Modelo | ΔP&L (R²) | mayor caída (R²) | casi quemar (AUC) |
|---|---|---|---|---|
| `y` (A, factor_B, pérdida máxima, tope) | regresión | −0,012 | 0,036 | 0,506 |
| | árboles | −0,013 | 0,035 | 0,505 |
| `s_t` + `y` | regresión | −0,058 | −0,012 | 0,505 |
| | árboles | −0,062 | −0,002 | 0,506 |
| `s_t` + `h_t` + `y` (entradas de la red evaluadora) | regresión | 0,354 | 0,235 | 0,806 |
| | árboles | **0,374** | **0,266** | **0,832** |
| `s_t` + `h_t` + `y` + N y soportes por tramo (referencia) | árboles | 0,670 | 0,732 | 0,950 |

(R² negativo: peor que predecir el promedio. AUC 0,5: no distingue nada.)

## Tabla B: el modelo simple como decisor contra la mejor fija (fuera de muestra, mirando solo `s_t`)

| Colchón (P(casi quemar) máx.) | Política | Filas | ΔP&L medio | P(casi quemar) | P(quemar) | Peor 10 % | Δ media vs fija [p5, p95] | P(Δ > 0) |
|---|---|---|---|---|---|---|---|---|
| 0,15 | **fija** | 9.615 | **+571** | 0,153 | 0 % | −1.747 | | |
| | regresión (s) | 9.788 | +552 | 0,138 | 0,5 % | −1.691 | −19 [−49, +14] | 0,17 |
| | árboles (s) | 9.777 | +550 | 0,143 | 0,3 % | −1.746 | −20 [−55, +12] | 0,16 |
| 0,25 | **fija** | 9.428 | **+623** | 0,228 | 0 % | −2.137 | | |
| | regresión (s) | 11.123 | +620 | 0,220 | 5,3 % | −2.501 | −2 [−43, +39] | 0,45 |
| | árboles (s) | 12.003 | +639 | 0,244 | 8,1 % | −2.698 | +17 [−22, +57] | 0,75 |

La fija es la celda (tope × pérdida máxima) de mayor ganancia del entrenamiento con P(casi quemar) <= colchón; cambia de bloque en bloque
(colchón 0,15: tope 0,5–0,6 con pérdida máxima 233–300, tope 0,6–0,7 con 233–300 y tope 0,7–0,8 con 167–233).

## Qué significa

1. **Con el estado de hoy (`s_t`) no se predice nada**: R² negativo y AUC 0,5 con `y` y con `s_t` + `y`. Coincide con `[X5V4-P1]`. Lo que sí predice es el futuro (`h_t`: R² 0,37) y, más aún,
   los soportes (R² 0,67; AUC 0,95): lo que se sortea al armar `η_t` pesa más que lo que se elige en `y`.
2. **El modelo simple no le gana a la fija como decisor.** En 3 de 4 casos el Δ es negativo o nulo, y todos los intervalos incluyen 0. El único Δ positivo (+17, colchón 0,25, árboles) viene con
   más casi quemar (+1,6 puntos, que a unos +100 USD por cada 5 puntos de `[X5V4-P4]` valen ~+32) y con 8 % de cuentas quemadas contra 0 %: queda bajo la frontera. En el colchón 0,15 gana algo
   de seguridad (−1,6 puntos) y pierde casi lo mismo en ganancia (−19): es moverse a lo largo de la frontera, no mejorarla.
3. **Por qué se equivoca hacia el riesgo**: con AUC 0,5 sus predicciones por estado son ruido alrededor del promedio de cada celda, y al elegir el máximo entre 18 celdas gana el ruido favorable
   (la maldición del ganador). A colchón 0,25 los árboles eligen "sin tope" con pérdida máxima 233–300 en el 10 % de las iteraciones (y ninguna celda "sin tope" quema 0 %).
4. **Por año el patrón lo manda el mercado, no la política**: 2022 +495, 2023 +1.174, 2024 +1.186, 2025 −776 con la fija (colchón 0,15); las tres políticas siguen casi igual esa forma.

**Rivales para las redes**: la decisora (`[X5V4-C5]`) debe superar a la fija (+571 con P(casi quemar) 0,153, o +623 con 0,228) con intervalos que no incluyan 0, sin subir las cuentas quemadas; la evaluadora (`[X5V4-C4]`)
debe superar a los árboles con `s_t` + `h_t` + `y`: R² 0,374 en ΔP&L, 0,266 en mayor caída y AUC 0,832 en casi quemar.

## Límites

- `s2_*` (estado al inicio del futuro) no entró como entrada: los futuros `t2` de validación también están en el entrenamiento con otro `t` y `s2_*` los identificaría. Ese caso lo cubre `[X5V4-P1]`
  (política tabulada con purga por `t2`: tampoco hay señal).
- Los números absolutos son menores que los de `[X5V4-P4]` (+806 para tope 0,6–0,7 con pérdida máxima 233–300) porque aquí no entra el examen final: con `t` desde 2026-04-01 el resultado medio es +2.021
  contra +805 en el entrenamiento (y por bloque de `t`, +1.126, +592 y +698). El resultado depende mucho del `t`, no solo del futuro (`t2` tiene la misma
  mezcla de años en todas las partes); la causa probable son los soportes que salen de cada momento, pero no se midió. Las comparaciones de la Tabla B son pareadas por iteración, así que ese efecto no las sesga.
- **El examen final ya no es virgen**: `[X5V4-P1]`, `[X5V4-P3]` y `[X5V4-P4]` usaron las 50.000 iteraciones (incluido `t` desde 2026-04-01) antes de que `[X5V4-B4]` fijara el examen. La configuración que va a demo
  (tope 0,85, pérdida máxima 250) se eligió con esos datos.
- La restricción de riesgo del modelo es por iteración (P predicha <= colchón); la de la fija es promedio. Por eso se miden los dos resultados y se mira la frontera, no solo la media.
- Solo BTCUSD, un activo y 4 años de mercado: los años son lo único independiente.
