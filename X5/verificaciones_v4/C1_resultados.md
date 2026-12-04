# `[X5V4-C1]` Qué cambia al fijar objetivo y riesgo (BTCUSD, 2026-12-04)

Script: `caffeinate -i python X5/verificaciones_v4/12_c1_riesgo.py` (tablas CSV en `resources/x5/v4_c1/`). Datos: las 50.000 iteraciones
(250.000 configuraciones) de `resources/x5/v4/BTCUSD_s0/`, corrida terminada. Capital 3.000 USD, `T` = 365 días, spread 0.

**Cómo se mide.** El objetivo es el ΔP&L a 365 días. **Una cuenta quemada se cierra al quemarse** (decidido por Mauricio, 2026-12-03): su ΔP&L es
lo que valía la cuenta al cierre del día en que se quemó (mínimo 0) menos el capital; lo que el simulador siga operando después con saldo negativo
se descarta. Promedia −2.747 en las quemadas (con −3.000 fijo daría casi lo mismo). El valor exacto en el instante de la quema no se guarda, solo
cierres diarios, de ahí la aproximación. CVaR_α = promedio del α peor de los resultados. "Peor mes" = peor cambio del valor de la cuenta entre dos
cierres diarios separados 30 días, en % del capital (en las quemadas, con la curva congelada desde la quema). "Celda" = A (4 tramos) × pérdida máxima
(PM, 3 tramos) × tope (sin tope + 3 tramos), mínimo 500 configuraciones por celda.

Cada G_fast se enfrenta a muchos años de mercado sorteados; su media, desviación y CVaR salen de esa distribución. Los futuros de `t2` cercanos se
solapan casi por completo (solo ~4 años distintos): la cola en dólares es la de unos pocos mercados, y sirve para comparar G_fast entre sí. Las celdas
que difieren solo en A son indistinguibles (A no mueve nada): no leer una diferencia entre "A 1-5" y "A 5-10" como una elección.

## Panorama

| | media | desviación | CVaR 10 % | % pierde | % quemada | peor mes (mediana) | peor mes (1 de cada 10) |
|---|---|---|---|---|---|---|---|
| todas | +977 | 2.240 | −2.567 | 30 % | 5,9 % | −31 % | −87 % |

Por año de `t2`, media: 2022 +801 · 2023 +1.949 · 2024 +2.073 · **2025 −1.116** (88 % pierde). El año del futuro manda más que la configuración.

## Efecto de cada parámetro (cada uno promediando sobre los demás)

| Parámetro | Efecto |
|---|---|
| A (1 a 20) | casi ninguno: media 938 a 1.051, CVaR 10 % −2.533 a −2.590, quemadas 5,5 a 6,1 % |
| factor_B (0,2 a 0,7) | casi ninguno: media 953 a 1.012 |
| pérdida máxima (100 a 300) | sube media (891 → 1.031), desviación (2.028 → 2.391) y quemadas (4,3 % → 7,0 %); sección siguiente |
| **tope** | **la palanca de riesgo** |

## ¿X1 sigue sin tope?

| | media | desviación | CVaR 10 % | % quemada | peor mes (mediana) | peor mes (1 de cada 10) |
|---|---|---|---|---|---|---|
| sin tope | +1.208 | 2.817 | −2.997 | **17,7 %** | −37 % | −113 % |
| tope 0,83–1,00 | +935 | 2.109 | −2.312 | 0 % | −32 % | −81 % |
| tope 0,67–0,83 | +878 | 1.890 | −1.977 | 0 % | −29 % | −72 % |
| tope 0,50–0,67 | +774 | 1.602 | −1.607 | 0 % | −25 % | −61 % |

Por año de `t2`, media sin tope contra tope 0,50–0,67: 2022 +959 / +669 · 2023 +2.343 / +1.568 · 2024 +2.711 / +1.478 · 2025 −1.432 / −784. Sin tope
gana en media en tres de cuatro años y pierde casi el doble en el año malo (2025: 44 % de las cuentas sin tope se quema; con tope, 0 %).

## Pérdida máxima: el trade-off (`c1_perdida_max.csv`, tramos de 25 USD dentro de cada grupo de tope)

**Sin tope, la PM es una perilla de escala del riesgo, y el CVaR deja de verla.**

| PM | media | desviación | CVaR 10 % | % quemada | media / desv |
|---|---|---|---|---|---|
| 100–125 | +910 | 2.119 | −2.865 | 10,2 | 0,43 |
| 175–200 | +1.207 | 2.803 | −3.000 | 18,5 | 0,43 |
| 275–300 | +1.398 | 3.224 | −3.000 | 21,6 | 0,43 |

- De PM 112 a 287: la media sube 54 % (+488) y la desviación 52 %; media / desviación no cambia (0,43). Las quemadas pasan de 10,2 a 21,6 %: cada punto
  porcentual más de cuentas quemadas "compra" ≈ 43 USD de media.
- Desde PM ≈ 175 el CVaR 10 % ya vale −3.000 (más del 10 % de las cuentas termina casi en cero): con tantas quemadas, **el CVaR 10 % no distingue** entre
  PM 175 y PM 300; lo que sí cambia es el % de quemadas. Por eso sin tope hay que mirar también las quemadas.

**Con tope, la PM casi no mueve la ganancia y subirla baja la cola.**

| Grupo | PM | media | desviación | CVaR 10 % | peor mes (1 de cada 10) |
|---|---|---|---|---|---|
| tope 0,50–0,75 | 100–125 | +783 | 1.683 | −1.889 | −67 % |
| | 150–175 | +852 | 1.741 | −1.795 | −68 % |
| | 225–250 | +823 | 1.676 | −1.597 | −62 % |
| | 275–300 | +722 | 1.579 | −1.523 | −56 % |
| tope 0,75–1,00 | 100–125 | +821 | 1.873 | −2.256 | −75 % |
| | 225–250 | +978 | 2.143 | −2.202 | −80 % |
| | 275–300 | +924 | 2.059 | −2.124 | −75 % |

- Con tope, 0 % de quemadas con cualquier PM, y la media varía ±10 %. La PM alta deja más abajo la cola porque el tope limita cuántas OA caben
  (`tope · valor / PM`): con PM alta caben menos OA a la vez para el mismo máximo teórico de pérdida.
- Mejor media / desviación con tope 0,50–0,75: PM 150–250 (0,48 a 0,49). Mejor media / |CVaR|: PM 225–250 (0,52).

**Por año de `t2` (media por tercio de PM; `c1_perdida_max_anio_*.csv`).**

| | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|
| sin tope, PM 100–167 | +790 | +2.066 | +2.134 | −1.205 |
| sin tope, PM 233–300 | +1.098 | +2.534 | +3.155 | −1.597 |
| sin tope, % quemadas PM 100–167 → 233–300 | 20 → 31 | 0 → 0 | 4 → 4 | 32 → 54 |
| tope 0,50–0,75, PM 100–167 → 233–300 | +599 → +766 | +1.669 → +1.523 | +1.640 → +1.424 | −852 → −791 |

Sin tope, la PM alta gana en los años buenos (2024: +1.021) y pierde en el malo (2025: −392, y 22 puntos más de quemadas): el mejor valor depende del
año. Con tope el efecto por año es chico.

## Caída mensual: qué se está decidiendo

Ejemplo, celda "A 5-10, PM 233-300, tope 0,50–0,67" con 3.000 USD: el peor mes típico cuesta 589 USD (−20 %); **en 1 de cada 10 futuros, el peor mes
cuesta 1.657 USD (−55 %)**, y la cuenta baja de 3.000 a 1.343 en 30 días. Por año de `t2` ese −55 % es: 2022 −52 %, 2023 −32 %, 2024 −60 %, 2025 −64 %.

"Tolerar una caída mensual" es fijar un límite L: "en 9 de cada 10 futuros, el peor mes no debe pasar de L". La mejor celda que lo cumple:

| L | Mejor celda | media | desviación | CVaR 10 % |
|---|---|---|---|---|
| 30, 40 o 50 % | **ninguna** | | | |
| 60 % | A 1-5 · PM 233-300 · tope 0,50–0,67 | +823 | 1.614 | −1.430 |
| 80 % | A 1-5 · PM 100-167 · tope 0,83–1,00 | +1.020 | 2.021 | −2.262 |
| 100 % | A 1-5 · PM 100-167 · sin tope | +1.084 | 2.362 | −2.913 (11,4 % quemada) |

El límite más bajo alcanzable con los rangos de hoy es ≈ 55 %. Con los tramos de tope, el peor mes de 1 de cada 10 futuros sube ≈ 6 puntos por cada 0,1:
−82 % (0,9–1,0), −78, −72, −66, −58 % (0,5–0,6). Extrapolando (no hay datos), tope 0,2 daría ≈ −40 % y la media bajaría a ≈ 600: ni así llegaría a 30 %.

## Criterio de riesgo: media y desviación, o media y CVaR

**Frontera** (celdas que ninguna supera en ganancia y riesgo a la vez; `c1_frontera_*.csv`), resumida:

| G_fast | media | desviación | CVaR 10 % | % quemada | media / desv | media / \|CVaR\| |
|---|---|---|---|---|---|---|
| A 10-15, PM 233-300, sin tope | +1.421 | 3.176 | −3.000 | 20,9 | 0,45 | 0,47 |
| A 1-5, PM 100-167, sin tope | +1.084 | 2.362 | −2.913 | 11,4 | 0,46 | 0,37 |
| A 1-5, PM 100-167, tope 0,83–1,00 | +1.020 | 2.021 | −2.262 | 0 | 0,50 | 0,45 |
| A 1-5, PM 167-233, tope 0,50–0,67 | +926 | 1.750 | −1.579 | 0 | **0,53** | **0,59** |
| A 1-5, PM 233-300, tope 0,50–0,67 | +823 | 1.614 | −1.430 | 0 | 0,51 | 0,58 |

Con la quemada cerrada, el tope bajo no solo recorta riesgo: rinde algo más por unidad de riesgo (0,49 a 0,53 contra 0,44 a 0,46 sin tope).

**Celda elegida por cada criterio** (`c1_criterios.csv`):

| Criterio | Celda elegida | media | desviación | CVaR 10 % |
|---|---|---|---|---|
| media − k·desviación, k ≤ 0,25 | A 10-15 · PM 233-300 · sin tope | +1.421 | 3.176 | −3.000 |
| media − 0,5·desviación | A 1-5 · PM 167-233 · tope 0,50–0,67 | +926 | 1.750 | −1.579 |
| media − k·desviación, k ≥ 0,75 | A 5-10 · PM 233-300 · tope 0,50–0,67 | +730 | 1.479 | −1.395 |
| (1 − λ)·media + λ·CVaR 10 %, λ = 0,25 | A 10-15 · PM 233-300 · sin tope | +1.421 | 3.176 | −3.000 |
| (1 − λ)·media + λ·CVaR 10 %, λ = 0,5 | A 1-5 · PM 233-300 · tope 0,50–0,67 | +823 | 1.614 | −1.430 |
| (1 − λ)·media + λ·CVaR 10 %, λ = 0,75 | A 5-10 · PM 233-300 · tope 0,50–0,67 | +730 | 1.479 | −1.395 |

- La primera celda con tope gana desde k = 0,35 (desviación) y desde λ = 0,30 (CVaR 10 %), en ambos casos "A 1-5, PM 167-233, tope 0,50–0,67".
- Con k ≥ 0,5 y λ ≥ 0,3 la ganadora es siempre una celda de tope 0,50–0,67 con PM 167-300; qué tramo de A sale es ruido.
- CVaR 5 % da lo mismo que 10 %; CVaR 20 % elige antes la celda de +926.

## Qué decidir

1. **Criterio y peso**: CVaR 10 % con λ = 0,5, o media − k·desviación con k entre 0,5 y 1. Propuesta: CVaR 10 % λ = 0,5 (castiga solo la cola), más el % de quemadas como
   dato (el CVaR 10 % se satura en −3.000 sin tope), y la desviación de apoyo.
2. **Caída mensual**: propuesta no fijarla como límite duro (ninguna celda baja de ≈ 55 %), medirla como dato informativo en `[C6]`; el CVaR ya controla la cola.
3. **X1 sin tope**: la evidencia dice que no conviene fijo sin tope; en `[C5]` lo elegiría la red decisora según el estado.
4. **PM**: con tope es una decisión de segundo orden (PM 175–250); sin tope es la perilla de riesgo y su mejor valor cambia con el año, lo que la hace candidata a la red decisora.
