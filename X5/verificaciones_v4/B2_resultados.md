# `[X5V4-B2]` Evidencia para las variables del escenario `h_t` (BTCUSD, 2026-12-03)

Script: `caffeinate -i python X5/verificaciones_v4/11_b2_escenario.py` (tablas CSV en `resources/x5/v4_b2/`). Catálogo y fórmulas:
`scripts/X5V4_escenario.py`. Datos: 25.340 iteraciones de `resources/x5/v4/BTCUSD_s0/` (la corrida a 50.000 seguía en curso);
futuros de 365 días sobre todas las velas posibles como `t2` (32.901). Spearman total y, entre paréntesis, en cuántos de los 4 años
de `t2` coincide el signo con el total.

`h_t` depende solo de `t2` y de `T`, y está en proporción al precio inicial: trasladar las velas (`C_t / O_t2`) no lo cambia
(`tests/test_x5v4_escenario.py`).

## Qué mide cada una (futuros de 365 días desde 2022-06-18, 2023-06-01 y 2024-03-14)

| Variable | Mide | 2022-06-18 | 2023-06-01 | 2024-03-14 |
|---|---|---|---|---|
| `ret_T` | retorno de todo el futuro (log) | +0,26 | +0,92 | +0,11 |
| `vol_T` | volatilidad diaria realizada | 3 % | 2 % | 3 % |
| `mayor_caida_T` | lo más abajo que llegó contra el precio inicial | −24 % | −9 % | −33 % |
| `mayor_subida_T` | lo más arriba que llegó | +52 % | +171 % | +50 % |
| `rango_T` | (máx − mín) / precio inicial | 0,76 | 1,80 | 0,83 |
| `dd_max_T` | peor caída desde un máximo, en cualquier momento | −38 % | −23 % | −32 % |
| `frac_bajo_T` | fracción de velas bajo el precio inicial | 39 % | 18 % | 65 % |
| `dia_min_T` | en qué parte del año ocurre el mínimo (0 = al inicio) | 0,43 | 0,04 | 0,40 |
| `eficiencia_T` | tendencia limpia (1) o vaivén sin dirección (≈0) | 0,01 | 0,03 | 0,00 |

## Resultados

- **Redundancia** (|Spearman| > 0,85, sobre las 32.901 velas): `mayor_subida`/`rango` 0,97; `ret`/`mayor_subida` 0,96;
  `mayor_caida`/`frac_bajo` −0,94; `ret`/`rango` 0,91; `mayor_caida`/`mayor_subida` 0,91; `ret`/`mayor_caida` 0,90;
  `ret`/`dia_min` −0,87; `mayor_caida`/`dia_min` −0,86. Seis de las nueve son un solo grupo. Quedan fuera del grupo `vol_T`
  (|ρ| ≤ 0,22 con todas), `dd_max_T` (≤ 0,79) y `eficiencia_T` (≤ 0,81, con `rango_T`).
- **Nivel del resultado** (ΔP&L medio de las 5 configuraciones): `dd_max_T` +0,66 (4/4), `ret_T` +0,64 (4/4), `mayor_caida_T` +0,59 (3/4),
  `mayor_subida_T` +0,59 (3/4), `frac_bajo_T` −0,54 (3/4), `vol_T` +0,31 (2/4), `eficiencia_T` +0,28 (3/4). Sobre la caída máxima de la
  cuenta: `ret_T` −0,55 (4/4), `mayor_caida_T` −0,55 (4/4), `dia_min_T` +0,55 (4/4).
- **Quién gana** (la mejor de las 5 configuraciones de cada iteración): `A` y `factor_B` casi no se mueven con ninguna variable (|ρ| ≤ 0,06);
  `perdida_max` tampoco (≤ 0,05). Lo único que se mueve es si gana una configuración con tope: `dd_max_T` −0,23 (4/4), `ret_T` −0,20 (2/4),
  `dia_min_T` +0,19 (2/4). Con tope ganó el 47 % de las veces (hay tope en 2 de cada 3 configuraciones).
- **Cambia el efecto de los parámetros según el futuro** (tercil bajo/medio/alto de la variable; efecto sobre el ΔP&L de una desviación
  estándar del parámetro, dentro de cada iteración, en USD):

  | Tercil de `ret_T` | ΔP&L medio | `con_tope` | `perdida_max` | `A` | `factor_B` |
  |---|---|---|---|---|---|
  | bajo (futuro malo) | −1.070 | **+170** | −56 | −48 | −4 |
  | medio | +2.188 | **−568** | +188 | +9 | −52 |
  | alto | +1.969 | **−246** | +60 | −25 | −50 |

  En los futuros malos el tope ayuda y subir la pérdida máxima perjudica; en los buenos el tope cuesta y la pérdida máxima ayuda. `A` y
  `factor_B` casi no cambian de signo con el futuro. Con `dd_max_T` el patrón es el mismo (tope +103 en el tercil bajo y −421/−328 en los otros).
  Es un indicio con 5 configuraciones por iteración y un modelo lineal; `[X5V4-C3]` lo mide de forma rigurosa.
- **¿Generaliza a un año no visto?** R² del ΔP&L medio dejando un año de `t2` fuera (árboles): `ret_T` sola +0,55 / −0,02 / +0,01 / +0,23 (2022 a 2025,
  media +0,19); con `dd_max_T`, `vol_T` o `eficiencia_T` agregadas no mejora (media entre −0,09 y 0,00). Fuera de 2022 casi no predice.

## Límites

- Con `T` = 365 los futuros de `t2` vecinos casi se solapan por completo y hay 4 años calendario: el tamaño efectivo de la muestra es de
  unos pocos. Sirve para descartar variables redundantes y ordenar, no para demostrar que una funciona; por eso la lista se justifica por
  redundancia y mecanismo, no por el R² fuera de año.
- La ganadora entre 5 configuraciones al azar es una medida ruidosa de "la mejor": ver `[X5V4-C3]`.
- Solo BTCUSD. Las variables con "días" (`vol_T`, `dia_min_T`) usan días corridos; para acciones habrá que pasarlas a días de mercado (`[X5V4-F4]`).
- Si `T` se acorta (`[X5V4-E1]` pide revisar 3 a 7 días para lo rápido), `calcular_escenarios` se recalcula con otro `T` sin cambiar el código.
